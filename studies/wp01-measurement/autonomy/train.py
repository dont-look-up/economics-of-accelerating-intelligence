"""Train only on the article subset specified in design.md."""
from collections import defaultdict
from pathlib import Path

from core import (ENGINES, MODES, agreement, canonical, checked_source, data,
                  fold, grouped, item, masks, select, write)


def train(folder, dest):
    folder = checked_source(folder)
    excluded = masks()["notebook"]
    raw = (r for r in data(folder / "main14.tsv", delimiter="\t")
           if fold(r["doc_id"]) == "train" and item(r) not in excluded)
    groups = grouped(raw, "lang_id", "item_id")
    history = {mode: defaultdict(lambda: [0, 0]) for mode in ENGINES}
    docs = set()
    base = 0
    for triplet in groups.values():
        assert len(triplet) == 3
        r = {v["task_type"]: v for v in triplet}
        assert set(r) == set(MODES)
        docs.add(int(r["ht"]["doc_id"]))
        h = int(r["ht"]["event_time"])
        assert h > 0
        base += h
        x = {m: canonical(r[m]["mt_text"]) for m in ENGINES}
        s = agreement(x["pe1"], x["pe2"])
        for m in ENGINES:
            history[m][s][0] += h
            history[m][s][1] += h * (x[m] != canonical(r[m]["tgt_text"]))
    rows = []
    for m in ENGINES:
        k, total, changed = select(history[m])
        rows.append(dict(release=m, documents=len(docs), items=len(groups),
                         reference_ms=base, threshold=k, bypass_ms=total,
                         changed_ms=changed))
    write(dest, rows)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("training_csv", type=Path)
    args = parser.parse_args()
    train(args.raw, args.training_csv)
