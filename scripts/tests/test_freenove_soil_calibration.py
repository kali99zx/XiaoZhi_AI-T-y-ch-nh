import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
INCLUDE = ROOT / "main/boards/freenove-esp32s3-display-2.8-lcd/soil_relay"


class SoilCalibrationTests(unittest.TestCase):
    def test_actual_cpp_calibration_math(self):
        compiler = os.environ.get("CXX") or shutil.which("c++")
        if not compiler:
            candidates = sorted(Path("/nix/store").glob("*-gcc-wrapper-*/bin/c++"))
            compiler = str(candidates[0]) if candidates else None
        if not compiler:
            self.skipTest("A native C++17 compiler is needed for the calibration test")

        source = r'''
#include <cassert>
#include "moisture_calibration.h"

int main() {
    MoistureCalibration missing;
    assert(!missing.GetPercent(2000));
    assert(missing.CanSetPoint(true, 3000));
    assert(!missing.CanSetPoint(true, -1));
    assert(!missing.CanSetPoint(false, 4096));
    missing.dry = 3000;
    assert(!missing.GetPercent(2000));
    assert(!missing.CanSetPoint(false, 2950));
    assert(missing.CanSetPoint(false, 2900));

    MoistureCalibration falling{3000, 1000};
    assert(falling.GetPercent(3000) == 0);
    assert(falling.GetPercent(2000) == 50);
    assert(falling.GetPercent(1000) == 100);
    assert(falling.GetPercent(4095) == 0);
    assert(falling.GetPercent(0) == 100);

    MoistureCalibration rising{1000, 3000};
    assert(rising.GetPercent(1000) == 0);
    assert(rising.GetPercent(2000) == 50);
    assert(rising.GetPercent(3000) == 100);
    assert(rising.GetPercent(0) == 0);
    assert(rising.GetPercent(4095) == 100);
    assert(!rising.GetPercent(-1));
    assert(!rising.GetPercent(4096));

    MoistureCalibration equal{1500, 1500};
    MoistureCalibration close{1500, 1550};
    assert(!equal.IsValid());
    assert(!close.GetPercent(1525));
    assert(!rising.CanSetPoint(true, 3001));
}
'''
        with tempfile.TemporaryDirectory(prefix="xiaozhi-soil-test-") as temp:
            path = Path(temp)
            cpp = path / "calibration.cc"
            executable = path / "calibration"
            cpp.write_text(source)
            subprocess.run(
                [compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror", "-I", str(INCLUDE),
                 str(cpp), "-o", str(executable)],
                check=True, capture_output=True, text=True,
            )
            subprocess.run([str(executable)], check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
