"""Recompute T2 without network access or modifications to distributed files."""
from pathlib import Path
import hashlib
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def verify():
    manifest = ROOT / "SHA256SUMS"
    files = {}
    for line in manifest.read_text().splitlines():
        h, name = line.split(maxsplit=1)
        if name in files or not (ROOT/name).resolve().is_relative_to(ROOT):
            raise ValueError(f"Invalid manifest entry for {name}")
        files[name] = h
    changed = [name for name,h in files.items()
               if not (ROOT/name).is_file() or hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h]
    if changed:
        raise ValueError(f"File hash mismatch {changed}")
    print(f"Verified {len(files)} files against SHA256SUMS.",flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    verify()
    for script in ("reproduce.py","audit.py"):
        subprocess.run([sys.executable,"-B",script],check=True,cwd=ROOT)
    review = subprocess.run([sys.executable,"-B","review/check_trade.py"],cwd=ROOT,check=True,
                            text=True,capture_output=True)
    if review.stdout.splitlines()!=(ROOT/"review/checks.txt").read_text().splitlines()[-10:]:
        raise ValueError("The T2 referee calculations differ from their first transcript.")
    print("Matched all ten T2 referee lines.",flush=True)
    tests = unittest.defaultTestLoader.discover(str(ROOT),pattern="test_*.py")
    if not unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful():
        raise SystemExit(1)
    verify()


if __name__ == "__main__":
    main()
