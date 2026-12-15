"""Time accounting, full-order comparison and independent reference diagnostics."""
from __future__ import annotations

from math import fsum
from statistics import median, mean
from itertools import product
from core import DATA, REDUCED, MS, LANG, ENGINES, GROUPS, fold, share, data, grouped, write


CLOCKS = ("B", "D", "P", "T", "all", "cap", "timer")
LABELS = set("lang engine genre fold scope".split())


def rows(name):
    source = data(REDUCED / f"{name}.csv")
    return [{k: (v if k in LABELS else int(v) if v.isdigit() else float(v)) for k, v in r.items()}
            for r in source]


def scope(records):
    yield "all", records
    for lang in LANG:
        yield lang, [r for r in records if r["lang"] == lang]
    for g in GROUPS:
        yield g, [r for r in records if r["genre"] == g]


def norm_clock(records, sample, m):
    counts = {"cap": "all", "timer": "B", "D": "B"}.get(sample, sample)
    tag = "B" if sample == "D" else sample
    for r in records:
        if (sample == "D" and not r["complete"]) or r[counts + "_n"] == 0:
            continue
        yield dict(doc=r["doc"], lang=r["lang"], genre=r["genre"],
                   n=r[counts + "_n"], words=r[counts + "_words"], chars=r[counts + "_chars"],
                   h=r[tag + "_ht"], e=r[tag + "_" + m])


def totals(z):
    return {k: sum(r[k] for r in z) for k in ("n", "words", "chars", "h", "e")}


def volume(z):
    totals_ = totals(z)
    h, e = totals_["h"], totals_["e"]
    assert min(h, e) > 0
    d = dict(documents=len(z), **totals_, ht_hours=h/MS, pe_hours=e/MS, saved_hours=(h-e)/MS,
             release=share(h-e, h), productivity=share(h-e, e),
             slower=sum(x["h"] < x["e"] for x in z),
             overtime_hours=sum(max(0, x["e"]-x["h"]) for x in z)/MS,
             early_hours=sum(max(0, x["h"]-x["e"]) for x in z)/MS)
    assert abs(d["early_hours"] - d["overtime_hours"] - d["saved_hours"]) < 1e-8
    return d


def overview(cl, m):
    for sample in CLOCKS:
        q = list(norm_clock(cl, sample, m))
        for code, z in scope(q):
            yield dict(sample=sample, engine=m, group=code, **volume(z))


def remove(z, m):
    h, e = sum(q["h"] for q in z), sum(q["e"] for q in z)
    for key in ("doc", "lang"):
        for (label,), group in sorted(grouped(z, key).items()):
            exclude = totals(group)
            hh, ee = h-exclude["h"], e-exclude["e"]
            yield dict(engine=m, omit=key, name=label, h=hh, e=ee,
                       release=share(hh-ee, hh), productivity=share(hh-ee, ee))


def replicate(cl, m, pub, editors):
    for sample in CLOCKS:
        v = list(norm_clock(cl, sample, m))
        for lang in LANG:
            z = [r for r in v if r["lang"] == lang]
            h = median(r["words"]*60000/r["h"] for r in z)
            e = median(r["words"]*60000/r["e"] for r in z)
            g = median(share(r["h"]-r["e"], r["e"]) for r in z)
            y = pub[lang]
            rh = float(y["ht_wpm"])
            re = float(y[m + "_wpm"])
            rg = int(y[m + "_gain_pct"])
            ref = volume(z)["release"]
            printed = share(rg, 100 + rg)
            matched = int(abs(h-rh) <= .05+1e-8 and abs(e-re) <= .05+1e-8
                          and abs(g-rg) <= .5+1e-8)
            s = editors[lang, m]
            ratio = 100 * (1 - s["pe_s_per_word"]/s["ht_s_per_word"])
            yield dict(sample=sample, engine=m, lang=lang, med_h=h, med_e=e, median_growth=g,
                       paper_h=rh, paper_e=re, paper_growth=rg, reproduced=matched,
                       growth_ratio_medians=share(e-h, h), printed_release=printed,
                       fixed_release=ref, difference=ref-printed, large=int(abs(ref-printed) >= 5),
                       equal_editors_B=ratio, omit_editor_min_B=s["min_loo"]*100,
                       omit_editor_max_B=s["max_loo"]*100)


def visible(cells, editor, m):
    for g, z in scope(cells):
        yes = [r for r in z if r["same"]]
        n, w, h, e = [sum(r[k] for r in z) for k in ("n", "words", "h", "e")]
        ny, wy, hy, ey = [sum(r[k] for r in yes) for k in ("n", "words", "h", "e")]
        a, b = hy-ey, h-hy-e+ey
        zero = sum(r["token"] for r in z)
        count = sum(r["raw"] for r in z)
        conditional = editor[g, m]["mean_token"] * 100 if g in LANG else None
        yield dict(engine=m, group=g, n=n, untouched=ny, raw=count, no_edits=zero,
                   raw_pct=share(count, n), token_pct=share(zero, n),
                   token_equal_editor=conditional, item_pct=share(ny, n), word_pct=share(wy, w),
                   hour_pct=share(hy, h), editor_pct=share(ey, e), shift=share(ey, e)-share(hy, h),
                   unchanged_ht_hours=hy/MS, unchanged_pe_hours=ey/MS,
                   review_pct=share(ey, h), release_same=share(a, h), release_changed=share(b, h),
                   contribution_same=share(a, h-e), any_keys=sum(r["keys"] for r in yes),
                   revisits=sum(r["revisit"] for r in yes), positive=sum(r["positive"] for r in yes))


def quality(cells, m):
    fields = tuple(cells[0])[tuple(cells[0]).index('ht_ref'):]
    assert fields[0] == "ht_ref" and fields[-1] == "pe_ht_z"
    for g, z in scope(cells):
        for state in ("all", "unchanged", "edited"):
            q = [r for r in z if state == "all" or (r["same"] == int(state == "unchanged"))]
            if not q:
                continue
            h = sum(r["h"] for r in q)
            metric = {k: share(fsum(r[k] for r in q), h) for k in fields}
            changes = {"gain" + s: metric["pe_ref" + s]-metric["mt_ref" + s] for s in ("", "_z")}
            changes["gain_alt"] = metric["pe_ht"]-metric["mt_ht"]
            yield dict(engine=m, group=g, state=state, n=sum(r["n"] for r in q),
                       h=h, **metric, **changes)


def documents(cells, m):
    for g, z in scope(cells):
        u = [r for r in z if r["same"]]
        v = {k: sum(r[k] for r in z) for k in ("h", "e", "words")}
        a = {k: sum(r[k] for r in u) for k in v}
        yield dict(engine=m, group=g, n=len(z), unchanged=len(u), count_pct=share(len(u), len(z)),
                   h=v["h"], e=v["e"], unchanged_h=a["h"], unchanged_e=a["e"],
                   word_pct=share(a["words"], v["words"]), hour_pct=share(a["h"], v["h"]),
                   editor_pct=share(a["e"], v["e"]), unchanged_share=share(a["h"]-a["e"], v["h"]))


def practice(records):
    for m in ("pooled",) + ENGINES:
        for code in ("all", "without_ita") + LANG:
            z = [r for r in records if (m == "pooled" or m == r["engine"]) and
                 (code in ("all", r["lang"]) or code == "without_ita" and r["lang"] != "ita")]
            a = [sum(r["n"+str(k)] for r in z) for k in range(4)]
            seen = sum(j*k for k, j in enumerate(a))
            change = sum(j*k*(3-k) for k, j in enumerate(a))
            yield dict(engine=m, group=code, drafts=sum(a), n0=a[0], n1=a[1], n2=a[2], n3=a[3],
                       unchanged=seen, all_pairs=2*seen, disagreement=change,
                       disagree_pct=share(change, 2*seen), marginal_changed=100-share(seen, 3*sum(a)))


def year_check(records, m):
    for group in ("all",) + LANG:
        for split in ("all", "train", "test"):
            for label in ("src_year", "supported"):
                z = [r for r in records if group in ("all", r["lang"])
                     and split in ("all", r["fold"]) and label == r["scope"]]
                fields = {k: sum(q[k] for q in z) for k in tuple(z[0])[3:]}
                assert fields["draft"] + fields["new_after_edit"] == fields["final"] + fields["reviewed_correction"]
                yield dict(engine=m, group=group, fold=split, support=label, **fields)


def price_bounds(d, bins):
    assert bins
    return (
        sum(n for low, high, n in bins if high <= d), sum(n for low, high, n in bins if low <= d))


def financial(annual):
    wages = {r["parameter"]: float(r["value"]) for r in data(DATA / "prices.csv")}
    services = data(DATA / "services.csv")
    bins = [(int(r["bottom_percent"]), int(r["top_percent"] or 100), int(r["companies"]))
            for r in data(DATA / "discounts.csv")]
    assert sum(n for _, _, n in bins) == 34
    amounts, tariffs, blend = [], [], []
    mix = {}
    for z in annual:
        for percentile in ("p10", "p25", "p50", "p75", "p90"):
            w = wages[percentile]
            value = w*z["saved_hours"]
            charged = wages["nmt"] * z["chars"]/10**6 if z["engine"] == "pe1" else None
            net = value-charged if charged is not None else None
            gross = value - wages["nmt"] * max(z["chars"]-wages["credit"], 0)/10**6 if charged is not None else None
            amounts.append(dict(sample=z["sample"], group=z["group"], engine=z["engine"],
                                percentile=percentile, wage=w, labour=value, metered=charged,
                                budget=net, with_credit=gross,
                                per_thousand=(value if net is None else net)*1000/z["words"],
                                max_word_discount=z["release"]))
            if charged is None:
                continue
            for r in services:
                if r["target"] != z["group"]:
                    continue
                for p in ("median", "mean", "min", "max"):
                    rate = float(r[p + "_usd"])
                    sale = rate * z["words"]
                    cut = share(net, sale)
                    low, high = price_bounds(cut, bins)
                    tariffs.append(dict(sample=z["sample"], group=z["group"], service=r["service"],
                                        percentile=percentile, wage=w, statistic=p, unit_price=rate,
                                        sale=sale, cost_fraction=share(z["ht_hours"]*w, sale),
                                        maximum_pct=cut, guaranteed=low, possible=high,
                                        guaranteed_full=low, possible_full=high+10,
                                        balance_20=net-.20*sale, balance_35=net-.35*sale,
                                        hourly_20=(charged+.20*sale)/z["saved_hours"] if z["saved_hours"] > 0 else None,
                                        hourly_35=(charged+.35*sale)/z["saved_hours"] if z["saved_hours"] > 0 else None))
                    if (r["service"], p, z["sample"], percentile) == ("TP", "median", "B", "p50"):
                        mix[z["group"]] = cut
    a, b = mix["ara"], mix["vie"]
    knots = {0., 1.}
    if a != b:
        knots.update((x-b)/(a-b) for x in set(v for low, high, _ in bins for v in (low, high))
                     if min(a, b) < x < max(a, b))
    ks = sorted(knots)
    for i, x in enumerate(ks):
        for which in ("point", "open"):
            if which == "open" and i == len(ks)-1:
                continue
            y = x if which == "point" else ks[i+1]
            mid = (x+y)/2
            price = b + (a-b)*mid
            low, high = price_bounds(round(price, 10), bins)
            blend.append(dict(region=which, start_ara=x, end_ara=y, witness_ara=mid,
                              maximum_pct=price, guaranteed=low, possible=high))
    return amounts, tariffs, blend


def run(dst):
    cl = rows("clocks")
    editors = {(r["lang"], r["engine"]): r for r in rows("editors")}
    pub = {r["target"]: r for r in data(DATA / "report.csv")}
    annual = [v for m in ENGINES for v in overview(cl, m)]
    write(dst / "baskets.csv", annual)
    write(dst / "timing.csv", (q for m in ENGINES for q in replicate(cl, m, pub, editors)))
    write(dst / "omit.csv", (q for m in ENGINES for q in remove(list(norm_clock(cl, "B", m)), m)))
    for filename, fn, source in (("acceptance", lambda z, m: visible(z, editors, m), "quality"),
                                 ("quality", quality, "quality"), ("documents", documents, "complete"),
                                 ("years", year_check, "years")):
        write(dst / (filename + ".csv"), (q for m in ENGINES for q in fn(rows(source + "_" + m), m)))
    write(dst / "reviewers.csv", practice(rows("warmup")))
    for name, table in zip(("budget", "tariff", "mix"), financial(annual)):
        write(dst / (name + ".csv"), table)
