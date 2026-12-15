"""Reduce the published DivEMT and FLORES releases to numeric accounting cells.

No external packages. Read the input archive names in data/archives.csv.
Neither translations nor individual identifiers are written to disk.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import math
import re
import statistics
import unicodedata as ud

from core import (DATA, ENGINES, GROUPS, LANG, MODES, TIMER, agreement, canonical, checked_source,
                  data, dice, dice_ratio, fold, grouped, item, letters, masks, write)


LOSSES = ("same", "plain", "ten", "twenty", "external", "paired", "dual")


def years(text):
    return Counter(y for t in re.findall(r"\d+", text) if len(t) == 4
                   and 1000 <= (y := int("".join(str(ud.decimal(c)) for c in t))) <= 2099)


def lower(x, y):
    """Is the first overlap more than five points below the second?"""
    a, b = x
    c, d = y
    return 20 * (c*b - a*d) > b*d


def scored(row, baseline, ref, number, check_years):
    f = row["tgt_text"]
    m = row["mt_text"]
    assert f and m
    t, x, y, z = map(canonical, (baseline, m, f, ref))
    a, b, c, d = map(letters, (baseline, m, f, ref))
    num, den = dice_ratio(b, c)
    mr = dice_ratio(x, z)
    er = dice_ratio(y, z)
    mh = dice_ratio(x, t)
    eh = dice_ratio(y, t)
    worse = lower(mr, er)
    adverse = lower(mh, eh)
    losses = dict(same=x != y, plain=b != c, ten=10*num < 9*den, twenty=10*num < 8*den,
                  external=worse, paired=worse or adverse, dual=worse and adverse)
    assert tuple(losses) == LOSSES
    metrics = dict(ht_ref=dice(t, z), mt_ref=mr[0]/mr[1], pe_ref=er[0]/er[1],
                   mt_ht=mh[0]/mh[1], pe_ht=eh[0]/eh[1], ht_ref_z=dice(a, d),
                   mt_ref_z=dice(b, d), pe_ref_z=dice(c, d), mt_ht_z=dice(b, a),
                   pe_ht_z=dice(c, a))
    stats = dict(raw=int(f == m), token=int(float(row["tot_edits"]) == 0),
                 positive=int(int(row["event_time"]) > 0),
                 revisit=int(int(row["num_annotations"]) > 1),
                 keys=int(int(row["k_total"]) > 0))
    yr = dict(number=int(bool(number)), supported=check_years,
              mt_error=int(bool(number) and years(m) != number),
              pe_error=int(bool(number) and years(f) != number))
    return dict(loss=losses, metrics=metrics, stats=stats, year=yr)


def base_rows(raw, references, metadata):
    main = data(raw / "main14.tsv", delimiter="\t")
    assert len(main) == 7740
    groups = grouped(main, "lang_id", "item_id")
    assert len(groups) == 2580
    ids = set()
    articles = defaultdict(set)
    slots = defaultdict(set)
    for (lang, _), each in groups.items():
        assert lang in LANG
        t = {q["task_type"]: q for q in each}
        assert len(each) == 3 and set(t) == set(MODES)
        assert len({q["subject_id"] for q in each}) == 3
        b = t["ht"]
        doc, index, it = int(b["doc_id"]), int(b["flores_id"])-1, item(b)
        assert 0 <= index < 1012 and doc == it // 10
        src = references["eng"][index]
        target = references[lang][index]
        meta = metadata[index]
        assert src and target and meta["domain"] in GROUPS
        articles[doc].add(meta["URL"])
        ids.add(index)
        for r in each:
            assert src == r["src_text"] and index + 1 == int(r["flores_id"])
            assert doc == int(r["doc_id"]) and it == item(r)
            assert len(src) == int(r["src_len_chr"])
            assert len(src.split()) == int(r["src_len_wrd"]) > 0
            assert abs(int(r["event_time"])/1000 - float(r["time_s"])) <= 1e-8
            assert float(r["edit_time"]) > 0 and int(r["event_time"]) > 0
            slots[lang, r["subject_id"], doc].add(r["task_type"])
        num = years(src)
        confirmed = int(bool(num) and years(b["tgt_text"]) == years(target) == num)
        x1, x2 = (canonical(t[k]["mt_text"]) for k in ENGINES)
        addition = {k: scored(t[k], b["tgt_text"], target, num, confirmed) for k in ENGINES}
        machines = [years(t[k]["mt_text"]) for k in ENGINES]
        yield dict(doc=doc, item=it, lang=lang, genre=meta["domain"], split=fold(doc),
                   words=len(src.split()), chars=len(src), score=agreement(x1, x2),
                   src_year=int(bool(num)), ht_error=int(bool(num) and years(b["tgt_text"]) != num),
                   ref_error=int(bool(num) and years(target) != num),
                   supported=confirmed, shared_error=int(machines[0] == machines[1] != num and bool(num)),
                   time={k: int(t[k]["event_time"]) for k in MODES},
                   timer={k: float(t[k]["edit_time"]) * 1000 for k in MODES},
                   editor={k: t[k]["subject_id"] for k in MODES}, **addition)
    assert len(articles) == 107 and set(articles) == set(range(1, 108))
    assert len({next(iter(v)) for v in articles.values()}) == 107
    assert all(len(v) == 1 for v in articles.values())
    assert len(ids) == 430
    assert len(slots) == 18 * 107 and all(len(v) == 1 for v in slots.values())


def warm_rows(folder):
    warm = data(folder / "warmup14.tsv", delimiter="\t")
    assert len(warm) == 360
    groups = grouped(warm, "lang_id", "task_type", "item_id")
    assert len(groups) == 120
    counts = defaultdict(Counter)
    for (lang, mode, _), views in groups.items():
        assert len(views) == len({r["subject_id"] for r in views}) == 3
        if mode == "ht":
            continue
        drafts = {canonical(r["mt_text"]) for r in views}
        if len(drafts) != 1:
            raise ValueError("Warm-up draft mismatch")
        accepts = sum(canonical(r["tgt_text"]) in drafts for r in views)
        counts[lang, mode][accepts] += 1
    for lang, mode in product(LANG, ENGINES):
        yield dict(lang=lang, engine=mode, **{f"n{i}": counts[lang, mode][i] for i in range(4)})


def flags(rows):
    listed = masks()
    omit = listed["notebook"]
    printed = listed["appendix_d"]
    timed = {r["item"] for r in rows if max(r["time"].values()) >= TIMER}
    incomplete = {r["doc"] for r in rows if r["item"] in omit}
    assert len(printed) == 16 and len(omit) == 17
    assert omit <= {r["item"] for r in rows}
    for r in rows:
        r.update(B=r["item"] not in omit, P=r["item"] not in printed,
                 D=r["doc"] not in incomplete, T=r["item"] not in timed)
    for z in sorted(omit | printed | timed):
        yield dict(code=z, printed=z in printed, notebook=z in omit, timed=z in timed)


def times(rows):
    """Document totals in ms and immutable source sizes. A document can be incomplete."""
    for (l, d, g), z in sorted(grouped(rows, "lang", "doc", "genre").items()):
        assert len(z) in (3, 4, 5)
        saved = dict(lang=l, doc=d, genre=g, complete=int(z[0]["D"]))
        for k in ("B", "P", "T", "all", "cap", "timer"):
            flag = {"cap": None, "all": None, "timer": "B"}.get(k, k)
            q = [r for r in z if flag is None or r[flag]]
            if k not in ("cap", "timer"):
                for x in ("words", "chars"):
                    saved[k + "_" + x] = sum(r[x] for r in q)
                saved[k + "_n"] = len(q)
            for m in MODES:
                if k == "cap":
                    v = sum(min(r["time"][m], TIMER) for r in q)
                elif k == "timer":
                    v = math.fsum(r["timer"][m] for r in q)
                else:
                    v = sum(r["time"][m] for r in q)
                saved[k + "_" + m] = v
        yield saved


def people(rows):
    for lang in LANG:
        x = [q for q in rows if q["lang"] == lang]
        t = {q["editor"]["ht"] for q in x}
        assert len(t) == 3
        rates = {}
        zeros = {}
        for mode in MODES:
            for person in sorted(t):
                y = [q for q in x if q["editor"][mode] == person]
                assert y
                rates[person, mode] = Fraction(sum(r["time"][mode] for r in y),
                                               1000 * sum(r["words"] for r in y))
                if mode != "ht":
                    zeros[person, mode] = Fraction(sum(r[mode]["stats"]["token"] for r in y), len(y))
        for mode in ENGINES:
            h = sum(rates[v, "ht"] for v in t)
            e = sum(rates[v, mode] for v in t)
            loo = [1 - (e - rates[v, mode]) / (h - rates[v, "ht"]) for v in t]
            yield dict(lang=lang, engine=mode,
                       ht_s_per_word=float(h / 3), pe_s_per_word=float(e / 3),
                       min_loo=float(min(loo)), max_loo=float(max(loo)),
                       mean_token=float(statistics.mean(zeros[v, mode] for v in t)))


def summaries(rows, mode):
    groups = defaultdict(list)
    for r in rows:
        groups[r["lang"], r["genre"], r["split"], int(not r[mode]["loss"]["same"])].append(r)
    for (l, g, f, u), q in sorted(groups.items()):
        val = dict(lang=l, genre=g, fold=f, same=u, n=len(q), words=sum(r["words"] for r in q),
                   h=sum(r["time"]["ht"] for r in q), e=sum(r["time"][mode] for r in q))
        for k in q[0][mode]["stats"]:
            val[k] = sum(r[mode]["stats"][k] for r in q)
        for k in q[0][mode]["metrics"]:
            val[k] = math.fsum(r["time"]["ht"] * r[mode]["metrics"][k] for r in q)
        yield val


def volume(q, mode, losses):
    a = dict(n=len(q), h=sum(r["time"]["ht"] for r in q), e=sum(r["time"][mode] for r in q))
    for k in losses:
        bad = [r for r in q if r[mode]["loss"][k]]
        a[k + "_n"] = len(bad)
        a[k + "_h"] = sum(r["time"]["ht"] for r in bad)
        a[k + "_e"] = sum(r["time"][mode] for r in bad)
    return a


def grouped_signals(rows, mode):
    for (f, l, g, k), z in sorted(grouped(rows, "split", "lang", "genre", "score").items()):
        yield dict(fold=f, lang=l, genre=g, bucket=k, **volume(z, mode, LOSSES))


def pooled_article(rows, mode):
    for (d, k), z in sorted(grouped(rows, "doc", "score").items()):
        yield dict(doc=d, bucket=k, **volume(z, mode, ["same"]))


def whole(rows, mode):
    for (d, l, g), z in sorted(grouped(rows, "doc", "lang", "genre").items()):
        if z[0]["D"]:
            assert all(r["D"] for r in z)
            yield dict(doc=d, lang=l, genre=g, bucket=min(r["score"] for r in z),
                       n=len(z), words=sum(r["words"] for r in z),
                       h=sum(r["time"]["ht"] for r in z), e=sum(r["time"][mode] for r in z),
                       same=int(not any(r[mode]["loss"]["same"] for r in z)))


def numerals(rows, mode):
    for (l, f), z in sorted(grouped(rows, "lang", "split").items()):
        for scope in ("src_year", "supported"):
            q = [r for r in z if r[scope]]
            err = [r for r in q if r[mode]["year"]["mt_error"]]
            fixed = [r for r in q if r[mode]["year"]["pe_error"]]
            yield dict(lang=l, fold=f, scope=scope, n=len(q),
                       ht=sum(r["ht_error"] for r in q),
                       reference=sum(r["ref_error"] for r in q),
                       draft=len(err), final=len(fixed),
                       both_inputs=sum(r["shared_error"] for r in q),
                       retained=sum(not r[mode]["loss"]["same"] for r in err),
                       retained_shared=sum(r["shared_error"] and not r[mode]["loss"]["same"]
                                           for r in err),
                       new_after_edit=sum(not r[mode]["year"]["mt_error"] for r in fixed),
                       reviewed_correction=sum(not r[mode]["year"]["pe_error"] for r in err))


def reduce(raw, dst):
    assert not dst.exists(), "use a fresh directory"
    raw = checked_source(raw)
    language = {k: (raw / f"{k}.101").read_text(encoding="utf-8").splitlines()
                for k in LANG + ("eng",)}
    assert all(len(v) == 1012 for v in language.values())
    assert (raw / "eng.101").read_bytes() == (raw / "eng.200").read_bytes()
    meta = data(raw / "meta.200", delimiter="\t")
    assert len(meta) == 1012
    all_rows = list(base_rows(raw, language, meta))
    write(dst / "excluded.csv", flags(all_rows))
    selected = [r for r in all_rows if r["B"]]
    assert len(selected) == 413 * 6
    for fn, vals in (("clocks", times(all_rows)), ("editors", people(selected)),
                     ("warmup", warm_rows(raw))):
        write(dst / (fn + ".csv"), vals)
    for m in ENGINES:
        for fn, rule in (("quality", summaries), ("signals", grouped_signals),
                         ("articles", pooled_article), ("complete", whole), ("years", numerals)):
            write(dst / f"{fn}_{m}.csv", rule(selected, m))


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    reduce(args.raw, args.destination)
