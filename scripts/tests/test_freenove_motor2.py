"""Exercise real Motor 2 MCP callbacks with a host GPIO stub."""
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / "main/boards/freenove-esp32s3-display-2.8-lcd"


class Motor2Tests(unittest.TestCase):
    def test_independent_motor2_and_safe_initial_level(self):
        compiler = shlex.split(os.environ.get("CXX", "c++"))
        if not compiler or not shutil.which(compiler[0]):
            self.skipTest("Requires a host C++23 compiler")
        flags = shlex.split(os.environ.get("MCP_CJSON_CFLAGS", "-I/usr/include/cjson"))
        libs = shlex.split(os.environ.get("MCP_CJSON_LIBS", "-lcjson"))
        with tempfile.TemporaryDirectory(prefix="xiaozhi-freenove-motor2-") as temp:
            work = Path(temp)
            probe = subprocess.run(
                compiler + ["-std=c++23", *flags, "-x", "c++", "-", *libs, "-o", str(work / "probe")],
                input="#include <expected>\n#include <cJSON.h>\n#include <mbedtls/base64.h>\n"
                      "int main() { std::expected<int, int> v; cJSON_Delete(cJSON_CreateObject()); }",
                capture_output=True, text=True,
            )
            if probe.returncode:
                self.skipTest("Requires C++23, cJSON and mbedTLS development files")
            (work / "driver").mkdir()
            (work / "driver/gpio.h").write_text(r'''
#pragma once
#include <cstdint>
#include <esp_err.h>
#include <cassert>
using gpio_num_t = int;
enum { GPIO_NUM_14 = 14, GPIO_NUM_15 = 15, GPIO_NUM_16 = 16,
       GPIO_NUM_21 = 21, GPIO_NUM_44 = 44, GPIO_MODE_OUTPUT };
struct gpio_config_t { uint64_t pin_bit_mask; int mode; };
inline bool initialized = false, fail_write = false, fail_config = false;
inline int writes = 0, level = -1;
#ifdef CONFIG_FREENOVE_MOTOR2_ACTIVE_LOW
constexpr int off = 1;
#else
constexpr int off = 0;
#endif
inline esp_err_t gpio_set_level(int pin, int value) {
    assert(pin == GPIO_NUM_44);
    if (!initialized) assert(value == off);
    if (fail_write) return ESP_FAIL;
    level = value;
    ++writes;
    return ESP_OK;
}
inline esp_err_t gpio_config(const gpio_config_t* config) {
    assert(level == off && writes > 0);
    assert(config->mode == GPIO_MODE_OUTPUT && config->pin_bit_mask == (1ULL << 44));
    if (fail_config) return ESP_FAIL;
    initialized = true;
    return ESP_OK;
}
''')
            (work / "esp_err.h").write_text(r'''
#pragma once
using esp_err_t = int;
enum { ESP_OK, ESP_FAIL, ESP_ERR_INVALID_STATE };
inline const char* esp_err_to_name(esp_err_t) { return "GPIO_FAIL"; }
''')
            (work / "esp_log.h").write_text("#define ESP_LOGE(tag, ...) ((void)tag)\n")
            (work / "esp_system.h").write_text(
                "#include <cstdlib>\n[[noreturn]] inline void esp_system_abort(const char*) "
                "{ std::abort(); }\n"
            )
            (work / "test.cc").write_text(r'''
#include <cassert>
#include <map>
#include <driver/gpio.h>
#include "motor2_controller.h"
std::map<std::string, ToolCallback> tools;
McpServer::McpServer() = default;
McpServer::~McpServer() = default;
void McpServer::AddTool(const std::string& name, const std::string&,
                        const PropertyList&, ToolCallback callback) {
    tools.insert_or_assign(name, callback);
}
CJsonUniquePtr Json(ToolResult result) {
    assert(result);
    return CJsonUniquePtr(std::get<cJSON*>(*result));
}
int main() {
    Motor2Controller control;
    control.Initialize();
    assert(initialized && level == off);
    control.RegisterTools();
    assert(tools.size() == 2);
    const auto& power = tools.at("self.motor2.set_power");
    const auto& state = tools.at("self.motor2.get_state");
    auto get = [&]() { return Json(state(PropertyList())); };
    auto set = [&](bool on) { return power(PropertyList({Property("on", kPropertyTypeBoolean, on)})); };
    assert(cJSON_IsFalse(cJSON_GetObjectItem(get().get(), "on")));
    assert(cJSON_IsTrue(cJSON_GetObjectItem(Json(set(true)).get(), "on")));
    assert(level == 1 - off);
    fail_write = true;
    assert(!set(false));
    assert(cJSON_IsTrue(cJSON_GetObjectItem(get().get(), "on")));
    fail_write = false;
    assert(cJSON_IsFalse(cJSON_GetObjectItem(Json(set(false)).get(), "on")));
    assert(level == off);
    const auto count = writes;
    const auto json = control.AppendDeviceStatus("{\"relay\":{\"on\":true}}");
    CJsonUniquePtr status(cJSON_Parse(json.c_str()));
    assert(cJSON_IsTrue(cJSON_GetObjectItem(cJSON_GetObjectItem(status.get(), "relay"), "on")));
    const auto* motor2 = cJSON_GetObjectItem(status.get(), "motor2");
    assert(cJSON_IsFalse(cJSON_GetObjectItem(motor2, "on")));
    assert(cJSON_GetObjectItem(motor2, "gpio")->valueint == 44 && writes == count);
    assert(control.AppendDeviceStatus("bad json") == "bad json");
    fail_config = true;
    initialized = false;
    Motor2Controller failed;
    failed.Initialize();
    failed.RegisterTools();
    assert(cJSON_IsFalse(cJSON_GetObjectItem(get().get(), "available")));
    assert(!set(true));
}
''')
            for active_low in (False, True):
                definitions = ["-DCONFIG_FREENOVE_SOIL_RELAY", "-DCONFIG_FREENOVE_MOTOR2"]
                if active_low:
                    definitions.append("-DCONFIG_FREENOVE_MOTOR2_ACTIVE_LOW")
                subprocess.run(
                    compiler + [
                        "-std=c++23", "-pthread", *definitions, *flags, f"-I{work}",
                        f"-I{ROOT / 'main'}", f"-I{BOARD / 'motor2'}",
                        str(work / "test.cc"), str(BOARD / "motor2/motor2_controller.cc"),
                        *libs, "-o", str(work / "test"),
                    ],
                    check=True,
                )
                subprocess.run([str(work / "test")], check=True)


if __name__ == "__main__":
    unittest.main()
