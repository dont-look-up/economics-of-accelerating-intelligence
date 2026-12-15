"""Shared arithmetic for the WP01-A measurement exercise. Python 3.11+."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import unicodedata as ud

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
REDUCED = HERE / "reduced"
LANG = ("ara", "nld", "ita", "tur", "ukr", "vie")
ENGINES = ("pe1", "pe2")
MODES = ("ht",) + ENGINES
GROUPS = ("wikibooks", "wikinews", "wikivoyage")
MS = 3600000
TIMER = 2700000


def data(path, **kwargs):
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, **kwargs))


def form(x):
    if isinstance(x, float):
        return format(x, ".11f").rstrip("0").rstrip(".") or "0"
    if isinstance(x, bool):
        return int(x)
    return x


def write(path, records):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = iter(records)
    first = next(rows)
    fields = tuple(first)
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(fields)
        out.writerow(map(form, first.values()))
        for d in rows:
            assert tuple(d) == fields
            out.writerow(map(form, d.values()))


def grouped(rows, *keys):
    g = defaultdict(list)
    for r in rows:
        g[tuple(r[k] for k in keys)].append(r)
    return dict(g)


def share(n, d):
    return 100 * n / d if d else None


def fold(doc):
    """Never split an article across people, engines or languages."""
    b = hashlib.sha256(f"WP01A/{int(doc)}".encode("ascii")).digest()
    return "train" if b[0] < 128 else "test"


def canonical(x):
    return " ".join(ud.normalize("NFC", x).split())


def letters(x):
    return "".join(c for c in canonical(x).casefold() if c.isalnum())


def grams(x):
    return Counter(x[i:i + 3] for i in range(len(x) - 2))


def dice_ratio(x, y):
    """Exact numerator and denominator. Arguments already normalized."""
    if x == y:
        return 1, 1
    den = max(0, len(x) - 2) + max(0, len(y) - 2)
    if den == 0:
        return 0, 1
    return 2 * sum((grams(x) & grams(y)).values()), den


def dice(x, y):
    num, den = dice_ratio(x, y)
    return num / den


def agreement(x, y):
    if x == y:
        return 100
    num, den = dice_ratio(x, y)
    return min(99, (100 * num) // den)


def checked_source(folder):
    """Check bytes before loading a public source. Never evaluate archive code."""
    folder = Path(folder)
    rows = data(DATA / "archives.csv")
    assert len(rows) == len({r["local"] for r in rows}) == 11
    for r in rows:
        raw = (folder / r["local"]).read_bytes()
        assert len(raw) == int(r["bytes"]), r["local"]
        assert hashlib.sha256(raw).hexdigest() == r["sha256"], r["local"]
        pre = f"blob {len(raw)}\0".encode()
        assert hashlib.sha1(pre + raw).hexdigest() == r["git_blob"], r["local"]
    return folder


def masks():
    r = data(DATA / "filters.csv")
    return {k: {int(f["item_id"]) for f in r if f[k] == "1"}
            for k in ("appendix_d", "notebook")}


def item(r):
    return int(r["item_id"].split("-")[-1])


def select(hist):
    """Most permissive cut within five percent on positive training mass."""
    total = changed = 0
    opt = 101
    solution = (0, 0)
    for k in range(100, -1, -1):
        total += hist[k][0]
        changed += hist[k][1]
        if total > 0 and changed * 20 <= total:
            opt = k
            solution = (total, changed)
    return opt, *solution
