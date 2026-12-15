"""Optional network audit of the four dataset revisions seen at the freeze.

No dependency on the authors' software. Fetch code only as bytes for hashing.
No historical file is persisted by this script.
"""
from csv import DictReader
from hashlib import sha1, sha256
from io import StringIO
from urllib.request import urlopen

from verify_source import HERE, pin


def comparisons(download):
    with (HERE/"source.csv").open(encoding="utf-8") as f:
        source = list(DictReader(f))
    with (HERE/"history.csv").open(encoding="utf-8") as f:
        history = list(DictReader(f))
    base = pin()["url"].split(pin()["revision"])[0]
    cache = {}

    def locked(url, digest, blob, size):
        if url not in cache:
            cache[url] = download(url)
        raw = cache[url]
        assert len(raw) == int(size) and sha256(raw).hexdigest() == digest
        assert sha1(b"blob "+size.encode()+b"\0"+raw).hexdigest() == blob
        return raw

    for s in source:
        locked(s["url"], s["sha256"], s["git_blob_sha1"], s["bytes_utf8"])
    ref = None
    for h in history:
        raw = locked(base+h["sha"]+"/"+h["file"], h["sha256"], h["git_blob"], h["bytes"])
        rows = {x["issue_id"]: x for x in DictReader(StringIO(raw.decode("utf-8")))}
        if ref is None:
            ref = rows
        assert ref.keys() == rows.keys() and len(rows) == 246
        assert sum(r["post_review_implementation_time"] == "" for r in rows.values()) == int(h["review_blanks"])
        for k, names in {
            "initial": ["initial_implementation_time"],
            "review": ["post_review_implementation_time"],
            "assignment": ["ai_treatment"],
            "forecast": ["predicted_time_no_ai", "predicted_time_ai_allowed"]
        }.items():
            changes = sum(any(rows[i][c] != ref[i][c] for c in names) for i in rows)
            assert int(h[k+"_differences"]) == changes
    return len(history)


def read(url):
    with urlopen(url, timeout=45) as response:
        return response.read(20_000)


if __name__ == "__main__":
    print(comparisons(read), "provider revisions verified")
