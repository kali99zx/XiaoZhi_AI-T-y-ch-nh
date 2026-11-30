"""Host checks for the DHT11 pulse decoder, including corrupt/truncated replies."""

import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
INCLUDE = ROOT / "main/boards/freenove-esp32s3-display-2.8-lcd/dht11"


class Dht11Tests(unittest.TestCase):
    def test_sensor_worker_snapshot_and_mcp(self):
        compiler = shlex.split(os.environ.get("CXX", "c++"))
        if not compiler or not shutil.which(compiler[0]):
            self.skipTest("Requires a host C++23 compiler, cJSON and mbedTLS headers")
        flags = shlex.split(os.environ.get("MCP_CJSON_CFLAGS", "-I/usr/include/cjson"))
        libs = shlex.split(os.environ.get("MCP_CJSON_LIBS", "-lcjson"))
        with tempfile.TemporaryDirectory(prefix="xiaozhi-dht11-worker-") as temp:
            build = Path(temp)
            probe = subprocess.run(
                compiler + ["-std=c++23", *flags, "-x", "c++", "-", *libs,
                            "-o", str(build / "probe")],
                input="#include <expected>\n#include <cJSON.h>\n#include <mbedtls/base64.h>\n"
                      "int main() { std::expected<int, int> v; cJSON_Delete(cJSON_CreateObject()); }",
                capture_output=True, text=True,
            )
            if probe.returncode:
                self.skipTest("Requires C++23, cJSON and mbedTLS development files")
            # Only GPIO/RMT/RTOS are replaced; compile the actual DHT11 controller,
            # decoder, MCP result types and cJSON status serialization unchanged.
            platform = r'''
#pragma once
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <vector>
using esp_err_t = int;
enum { ESP_OK, ESP_ERR_NO_MEM, ESP_ERR_INVALID_STATE, ESP_ERR_NOT_FINISHED,
       ESP_ERR_TIMEOUT, ESP_ERR_INVALID_SIZE, ESP_ERR_INVALID_RESPONSE };
inline const char* esp_err_to_name(int e) {
    return e == ESP_ERR_NOT_FINISHED ? "WARMUP" : e == ESP_ERR_TIMEOUT ? "TIMEOUT" : "ERROR";
}
inline void esp_system_abort(const char*) { std::abort(); }
#define ESP_LOGE(...) ((void)0)
using gpio_num_t = int;
enum { GPIO_NUM_NC = -1, GPIO_MODE_INPUT_OUTPUT_OD, GPIO_PULLUP_ONLY };
inline std::function<void()> released;
inline int gpio_writes = 0;
inline int gpio_set_level(int gpio, int level) {
    assert(gpio == 14); ++gpio_writes;
    if (level && released) released();
    return ESP_OK;
}
inline int gpio_set_direction(int gpio, int) { assert(gpio == 14); return ESP_OK; }
inline int gpio_set_pull_mode(int gpio, int) { assert(gpio == 14); return ESP_OK; }
using BaseType_t = int;
constexpr int pdTRUE = 1, pdFALSE = 0, pdPASS = 1;
#define pdMS_TO_TICKS(ms) ((ms) / 10)
inline int64_t clock_us = 0;
inline int64_t esp_timer_get_time() { return clock_us; }
struct Queue { size_t count = 0; bool ready = false; };
using QueueHandle_t = Queue*;
inline int live_queues = 0;
inline Queue* xQueueCreate(int, size_t) { ++live_queues; return new Queue; }
inline void vQueueDelete(Queue* q) { --live_queues; delete q; }
inline void xQueueReset(Queue* q) { q->ready = false; }
inline int xQueueSendFromISR(Queue* q, const size_t* count, int*) {
    q->count = *count; q->ready = true; return pdTRUE;
}
inline int xQueueReceive(Queue* q, size_t* count, int) {
    if (!q->ready) return pdFALSE;
    *count = q->count; q->ready = false; return pdTRUE;
}
inline void (*worker)(void*) = nullptr;
inline void* worker_context = nullptr;
inline bool task_failure = false;
inline int xTaskCreate(void (*fn)(void*), const char*, int, void* arg, int, void*) {
    worker = fn; worker_context = arg; return task_failure ? pdFALSE : pdPASS;
}
struct StopWorker {};
inline int delays = 0;
inline void vTaskDelay(int ticks) {
    clock_us += ticks * 10000;
    if (++delays == 3) throw StopWorker{};
}
struct rmt_symbol_word_t { uint32_t duration0, level0, duration1, level1; };
using rmt_channel_handle_t = void*;
struct rmt_rx_done_event_data_t { rmt_symbol_word_t* received_symbols; size_t num_symbols; };
using Callback = bool (*)(rmt_channel_handle_t, const rmt_rx_done_event_data_t*, void*);
struct rmt_rx_event_callbacks_t { Callback on_recv_done; };
constexpr int RMT_CLK_SRC_DEFAULT = 0;
struct rmt_rx_channel_config_t {
    int gpio_num, clk_src; uint32_t resolution_hz; size_t mem_block_symbols;
};
struct rmt_receive_config_t { uint32_t signal_range_min_ns, signal_range_max_ns; };
inline Callback callback = nullptr;
inline void* callback_context = nullptr;
inline int live_channels = 0, receives = 0;
inline bool bad_checksum = false, no_reply = false;
inline int rmt_new_rx_channel(const rmt_rx_channel_config_t* c, void** out) {
    assert(c->gpio_num == 14 && c->resolution_hz == 1000000);
    ++live_channels; *out = reinterpret_cast<void*>(1); return ESP_OK;
}
inline int rmt_rx_register_event_callbacks(void*, const rmt_rx_event_callbacks_t* c, void* ctx) {
    callback = c->on_recv_done; callback_context = ctx; return ESP_OK;
}
inline int rmt_enable(void*) { return ESP_OK; }
inline int rmt_disable(void*) { released = nullptr; return ESP_OK; }
inline int rmt_del_channel(void*) { --live_channels; return ESP_OK; }
inline int rmt_receive(void*, void* buffer, size_t bytes, const rmt_receive_config_t* config) {
    ++receives;
    assert(config->signal_range_max_ns >= 1000000);
    auto* symbols = static_cast<rmt_symbol_word_t*>(buffer);
    std::vector<rmt_symbol_word_t> frame{{2, 0, 30, 1}, {80, 0, 80, 1}};
    for (uint8_t byte : {65, 0, 26, 0, bad_checksum ? 90 : 91})
        for (int bit = 7; bit >= 0; --bit)
            frame.push_back({50, 0, (byte & (1 << bit)) ? 70u : 28u, 1});
    frame.push_back({50, 0, 30000, 1});
    assert(frame.size() * sizeof(frame[0]) <= bytes);
    std::memcpy(symbols, frame.data(), frame.size() * sizeof(frame[0]));
    const size_t count = frame.size();
    released = [symbols, count]() {
        if (!no_reply) {
            rmt_rx_done_event_data_t event{symbols, count};
            callback(nullptr, &event, callback_context);
        }
    };
    return ESP_OK;
}
'''
            (build / "platform.h").write_text(platform)
            for header in ("driver/gpio.h", "driver/rmt_rx.h", "freertos/FreeRTOS.h",
                           "freertos/queue.h", "freertos/task.h", "esp_system.h",
                           "esp_log.h", "esp_timer.h"):
                path = build / header
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('#include "platform.h"\n')
            driver = r'''
#include "dht11_sensor.h"
inline ToolCallback tool;
McpServer::McpServer() = default;
McpServer::~McpServer() = default;
void McpServer::AddTool(const std::string& name, const std::string&,
                        const PropertyList&, ToolCallback callback) {
    assert(name == "self.air_humidity.read"); tool = callback;
}
void RunOneSample() {
    delays = 0;
    try { worker(worker_context); } catch (StopWorker&) {}
}
int main() {
    Dht11Sensor sensor;
    sensor.Initialize(14);
    sensor.RegisterTools();
    auto warmup = tool(PropertyList());
    assert(!warmup && warmup.error().find("WARMUP") != std::string::npos);
    RunOneSample();
    const int before = receives;
    auto reading = tool(PropertyList());
    assert(reading);
    CJsonUniquePtr json(std::get<cJSON*>(*reading));
    assert(cJSON_GetObjectItem(json.get(), "humidity_percent")->valuedouble == 65);
    assert(cJSON_GetObjectItem(json.get(), "temperature_c")->valuedouble == 26);
    assert(cJSON_IsTrue(cJSON_GetObjectItem(json.get(), "cached")));
    assert(receives == before); // MCP reads never start or wait for a hardware transaction.
    auto status = sensor.AppendDeviceStatus("{\"relay\":{\"on\":false}}");
    CJsonUniquePtr root(cJSON_Parse(status.c_str()));
    assert(cJSON_GetObjectItem(root.get(), "relay"));
    assert(cJSON_IsTrue(cJSON_GetObjectItem(
        cJSON_GetObjectItem(root.get(), "air_humidity"), "available")));
    assert(sensor.AppendDeviceStatus("invalid") == "invalid");
    clock_us += 7000000;
    auto stale = tool(PropertyList());
    assert(!stale && stale.error().find("TIMEOUT") != std::string::npos);
    bad_checksum = true;
    RunOneSample();
    assert(!tool(PropertyList()));
    bad_checksum = false;
    no_reply = true;
    RunOneSample();
    assert(!tool(PropertyList()));
    no_reply = false;
    RunOneSample();
    reading = tool(PropertyList());
    assert(reading); // A disconnected sensor can recover on the next sample.
    cJSON_Delete(std::get<cJSON*>(*reading));
    task_failure = true;
    const int queues_before = live_queues, channels_before = live_channels;
    Dht11Sensor failed;
    failed.Initialize(14);
    failed.RegisterTools();
    assert(!tool(PropertyList()));
    assert(live_queues == queues_before && live_channels == channels_before);
}
'''
            (build / "driver.cc").write_text(driver)
            subprocess.run(
                compiler + ["-std=c++23", *flags, f"-I{build}", f"-I{ROOT / 'main'}",
                            f"-I{INCLUDE}", str(build / "driver.cc"),
                            str(INCLUDE / "dht11_sensor.cc"), *libs,
                            "-o", str(build / "worker")],
                check=True, capture_output=True, text=True,
            )
            subprocess.run([str(build / "worker")], check=True, capture_output=True, text=True)

    def test_actual_cpp_pulse_decoder(self):
        compiler = os.environ.get("CXX") or shutil.which("c++")
        if not compiler:
            candidates = sorted(Path("/nix/store").glob("*-gcc-wrapper-*/bin/c++"))
            compiler = str(candidates[0]) if candidates else None
        if not compiler:
            self.skipTest("A native C++17 compiler is needed for the DHT11 test")

        source = r'''
#include <array>
#include <cassert>
#include <cmath>
#include <vector>
#include "dht11_decoder.h"

std::vector<Dht11Pulse> Frame(std::array<uint8_t, 5> bytes) {
    std::vector<Dht11Pulse> pulses{{80, false}, {80, true}};
    for (auto byte : bytes) {
        for (int bit = 7; bit >= 0; --bit) {
            pulses.push_back({50, false});
            pulses.push_back({(byte & (1 << bit)) ? 70u : 28u, true});
        }
    }
    pulses.push_back({50, false});
    pulses.push_back({30000, true});
    return pulses;
}

int main() {
    auto frame = Frame({65, 0, 26, 0, 91});
    auto result = DecodeDht11(frame.data(), frame.size());
    assert(result && result->humidity_percent == 65 && result->temperature_c == 26);
    // Start pulse/release captured before the sensor response.
    frame.insert(frame.begin(), {{20000, false}, {30, true}});
    result = DecodeDht11(frame.data(), frame.size());
    assert(result && result->humidity_percent == 65);
    for (size_t size = 0; size < 84; ++size)
        assert(!DecodeDht11(frame.data(), size));
    assert(!DecodeDht11(nullptr, 100));

    auto fractional = Frame({65, 5, 26, 3, 99});
    result = DecodeDht11(fractional.data(), fractional.size());
    assert(result && std::abs(result->humidity_percent - 65.5f) < 0.01f);
    assert(std::abs(result->temperature_c - 26.3f) < 0.01f);

    auto saturated = Frame({100, 0, 30, 0, 130});
    assert(DecodeDht11(saturated.data(), saturated.size())->humidity_percent == 100);
    for (auto bytes : {std::array<uint8_t, 5>{65, 0, 26, 0, 90}, // bad checksum
                       std::array<uint8_t, 5>{101, 0, 26, 0, 127}, // humidity >100
                       std::array<uint8_t, 5>{100, 1, 26, 0, 127}, // humidity >100
                       std::array<uint8_t, 5>{65, 10, 26, 0, 101}, // invalid decimal
                       std::array<uint8_t, 5>{65, 0, 26, 10, 101}}) {
        auto invalid = Frame(bytes);
        assert(!DecodeDht11(invalid.data(), invalid.size()));
    }
    auto bad_timing = Frame({65, 0, 26, 0, 91});
    bad_timing[5].duration_us = 200;
    assert(!DecodeDht11(bad_timing.data(), bad_timing.size()));
    auto bad_level = Frame({65, 0, 26, 0, 91});
    bad_level[4].high = true;
    assert(!DecodeDht11(bad_level.data(), bad_level.size()));
    auto no_sensor = std::vector<Dht11Pulse>{{5, false}, {30000, true}};
    assert(!DecodeDht11(no_sensor.data(), no_sensor.size()));
}
'''
        with tempfile.TemporaryDirectory(prefix="xiaozhi-dht11-test-") as temp:
            path = Path(temp)
            cpp = path / "dht11.cc"
            executable = path / "dht11"
            cpp.write_text(source)
            subprocess.run(
                [compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror", "-I", str(INCLUDE),
                 str(cpp), "-o", str(executable)],
                check=True, capture_output=True, text=True,
            )
            subprocess.run([str(executable)], check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
