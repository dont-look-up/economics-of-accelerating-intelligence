"""Optional rebuild from verifiable, public source files. Default mode is offline."""
from __future__ import annotations
import argparse
from collections import defaultdict
from math import fsum
from pathlib import Path
from statistics import fmean
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from inputs import (ROOT, FILES, M_REPO, M_REF, ILO_REPO, ILO_REF, BOOK,
                    world_folder, check, indexed, read, write, verify, digest)


def get_sources(raw: Path, download=False):
    raw.mkdir(parents=True, exist_ok=True)
    for path, signature in FILES.items():
        name = Path(path).name
        repo, rev = (ILO_REPO, ILO_REF) if name == BOOK else (M_REPO, M_REF)
        url = f"https://raw.githubusercontent.com/{repo}/{rev}/{path}"
        if download and not (raw / name).exists():
            with urlopen(url, timeout=90) as r:
                data = r.read()
            import hashlib
            check(hashlib.sha256(data).hexdigest() == signature, f"download mismatch {url}")
            (raw / name).write_bytes(data)
        verify(raw / name, signature)
    manifest = indexed(read(raw / "manifest.csv"), "path")
    for path in FILES:
        if path.startswith("data/"):
            check(manifest[path]["sha256"] == FILES[path], f"source manifest differs {path}")


def xlsx(book):
    # Only the six required columns of the pinned Sheet1. No execution of workbook formulas.
    with ZipFile(book) as z:
        strings = ["".join(s.itertext()) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")
    cols = dict(C="ISCO_08", E="taskID", N="score_2025", Q="mean_score_2025",
                S="SD_2025", T="potential25")
    for i, r in enumerate(rows):
        out = {}
        for cell in r:
            col = cell.get("r").rstrip("0123456789")
            if col in cols:
                v = cell.findtext("{*}v")
                out[col] = strings[int(v)] if cell.get("t") == "s" else v
        check(set(out) == set(cols), f"missing column in row {i+1}")
        if i == 0:
            check(out == cols, "unexpected column names")
        else:
            yield out


def occupation_extract(raw):
    means, tasks = {}, defaultdict(dict)
    for row in xlsx(raw / BOOK):
        code, t = row["C"], row["E"]
        check(len(code) == 4 and code.isdigit() and t not in tasks[code], "occupation task collision")
        val = (float(row["Q"]), float(row["S"]), row["T"])
        check(means.setdefault(code, val) == val, f"within-occupation discrepancy {code}")
        tasks[code][t] = float(row["N"])
    check(len(means) == 427 and sum(map(len, tasks.values())) == 3265, "task count")
    records = []
    for k, (m, sd, gradient) in sorted(means.items()):
        values = list(tasks[k].values())
        check(gradient in ("Not Exposed", "Minimal Exposure") or
              gradient in [f"Exposed: Gradient {i}" for i in range(1, 5)], gradient)
        records.append(dict(isco4=k, tasks=len(values), task_sum=round(fsum(values), 10),
                            published_mean=m, published_sd=sd, gradient4=int(gradient.endswith(" 4"))))
    sub = indexed(read(raw / "isco2_exposure_scores.csv"), "isco08_2d")
    check(len(sub) == 40, "two-digit groups")
    for k, r in sub.items():
        group = [m for o, (m, _, _) in means.items() if o.startswith(k)]
        check(len(group) == int(r["n_4digit_occs"]) and
              abs(fmean(group)-float(r["exposure_score"])) < 1e-12, f"ISCO score {k}")
    return records, sub


def exposure_extract(raw, sub):
    def country(name):
        return indexed(read(raw / (name + ".csv")), "country_code")
    core = country("nation_exposure_enriched")
    wage = country("wage_weighted_exposure")
    totals = indexed((r for r in read(raw / "nation_exposure_by_sex.csv")
                      if r["sex"] == "Total"), "country_code")
    check(len(core) == 141 and len(wage) == 113 and len(totals) == 147, "panel sizes")
    check(wage.keys() <= core.keys() <= totals.keys(), "unexpected set difference")
    shares = defaultdict(dict)
    for r in read(raw / "occupation_contributions.csv"):
        c, k = r["country_code"], r["isco08_2d"]
        p, x = float(r["employment_share"]), float(r["exposure_score"])
        check(k not in shares[c] and 0 <= p <= 1, f"invalid share {c} {k}")
        check(abs(x-float(sub[k]["exposure_score"])) < 1e-12 and
              abs(p*x-float(r["contribution"])) < 1e-12, f"contribution {c} {k}")
        shares[c][k] = p
    check(shares.keys() == core.keys(), "contribution matrix coverage")
    records, weights = [], []
    for c, t in sorted(totals.items()):
        r, w = core.get(c, {}), wage.get(c, {})
        check(t["isco_version"] == "ISCO-08", f"unexpected classification {c}")
        check(bool(r) == (t["reliability"] != "low"), f"extended sample mismatch {c}")
        check(all(t[k] == r[k] for k in t.keys() & r.keys()), f"total mismatch {c}")
        def year(record):
            return int(float(record["wage_data_year"])) if record.get("wage_data_year") else None
        records.append(dict(code=c, year=t["year"], cells=t["n_occupations"], quality=t["reliability"],
                            coverage=t["employment_coverage"], nec=t["nec_share"],
                            x=t["weighted_exposure"], wc=r.get("wc_share"),
                            enriched=r.get("wage_weighted_exposure"), e_year=year(r),
                            mechanism=w.get("wage_weighted_exposure"), m_year=year(w),
                            m_coverage=w.get("wage_coverage"), m_x=w.get("weighted_exposure")))
        if r:
            check(len(shares[c]) == int(t["n_occupations"]), f"count {c}")
            check(abs(fsum(shares[c].values())-1) < 1e-12, f"denominator {c}")
            wc = fsum(p for k,p in shares[c].items() if int(k) < 50)
            check(abs(wc-float(r["wc_share"])) < 1e-12, f"white-collar share {c}")
            # Empty cells mean no observed group. Explicit zero means a published zero.
            weights.append(dict(code=c, **{k:shares[c].get(k) for k in sorted(sub)}))
    return records, weights


def check_previous(raw, frame):
    f = indexed(r for r in read(frame) if r["q2_26"])
    m = indexed(read(raw / "microsoft_ai_diffusion_country_adoption.csv"), "country_code")
    check(f.keys() == m.keys() and len(m) == 147, "earlier release codes")
    for c, row in f.items():
        check(float(row["prior_q1_26"]) == float(m[c]["adoption_rate_q1_2026"])
              == float(m[c]["adoption_rate"]), f"earlier MS release {c}")
    v = indexed(read(raw / "observed_outcomes_vs_exposure_stats.csv"), "source_key")["microsoft"]
    check(v["n_countries"] == "107" and float(v["spearman_rho"]) == .8035469551902152,
          "prior published statistic")
    print("Q1 release alignment verified on 147 codes. Published n=107, rho=0.8035469551902152.")


def run(raw, out, global_dir=None, download=False):
    g = world_folder(global_dir)
    get_sources(raw, download)
    occupations, sub = occupation_extract(raw)
    national, weights = exposure_extract(raw, sub)
    check_previous(raw, g / "data/frame.csv")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("occupation.csv", occupations), ("exposure.csv", national),
                       ("weights.csv", weights)]:
        write(out / name, rows)
        print(name, len(rows), digest(out / name))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", type=Path, required=True, help="folder with source basenames")
    p.add_argument("--global-dir", type=Path)
    p.add_argument("--out", type=Path, default=ROOT/"data")
    p.add_argument("--download", action="store_true", help="fetch missing pinned files from GitHub")
    a = p.parse_args()
    run(a.raw, a.out, a.global_dir, a.download)
