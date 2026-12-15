"""Run deterministic offline tests. Set ROBOT_INPUTS for two raw-file checks."""
from pathlib import Path
import os
import unittest

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled.")
    if os.getenv("ROBOT_INPUTS"):
        os.environ["ROBOT_INPUTS"] = str(Path(os.environ["ROBOT_INPUTS"]).resolve())
    os.chdir(Path(__file__).resolve().parent)
    tests = unittest.defaultTestLoader.loadTestsFromNames(["test_robots", "test_study"])
    status = unittest.TextTestRunner(verbosity=2).run(tests)
    if status.wasSuccessful():
        print("All release outputs checked. To replay the PDF run sh build-paper.sh.")
    raise SystemExit(int(not status.wasSuccessful()))
