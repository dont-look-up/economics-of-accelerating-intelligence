"""Read-only verification of the public METR input. No source redistribution."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import urllib.request


HERE = Path(__file__).resolve().parent
LOCAL = HERE/"build"/"source"/"data_complete.csv"
PIN = "1493fc46dc379b15d2c39273fa7a7ee98767ff0d90dea113f300d7338f165746"


def validate_design():
    with (HERE/"DESIGN.sha256").open(encoding="utf-8") as stream:
        for line in stream:
            digest, filename = line.strip().split()
            if hashlib.sha256((HERE/filename).read_bytes()).hexdigest() != digest:
                raise ValueError("Protocol file changed: "+filename)


def pin():
    validate_design()
    with (HERE/"source.csv").open(encoding="utf-8") as f:
        row = next(csv.DictReader(f))
    if row["sha256"] != PIN or row["file"] != LOCAL.name:
        raise ValueError("Unexpected source identifier")
    return row


def check(raw):
    row = pin()
    if (len(raw) != int(row["bytes_utf8"]) or
            hashlib.sha256(raw).hexdigest() != PIN or
            hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
            != row["git_blob_sha1"]):
        raise ValueError("Source changed. Stop and resolve the version.")


def fetch():
    """Only on explicit request. Lock both version and bytes. No overwrite."""
    if not LOCAL.exists():
        with urllib.request.urlopen(pin()["url"], timeout=45) as response:
            raw = response.read(9000)
        check(raw)
        LOCAL.parent.mkdir(parents=True, exist_ok=True)
        with LOCAL.open("xb") as f:
            f.write(raw)
    check(LOCAL.read_bytes())


def records():
    if not LOCAL.exists():
        raise FileNotFoundError(
            "Fetch the pinned external data with python3 -B verify_source.py --fetch "
            "or use the manual path in README.md.")
    raw = LOCAL.read_bytes()
    check(raw)
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="obtain input if missing")
    args = parser.parse_args()
    if args.fetch:
        fetch()
    print(PIN, "OK", len(records()), "released records")
