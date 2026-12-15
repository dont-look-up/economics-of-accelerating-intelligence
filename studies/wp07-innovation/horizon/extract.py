"""Independent first stage for WP07-H. Only releases and aggregate fits leave this stage."""
from collections import Counter, defaultdict
from csv import DictReader, DictWriter
from datetime import date
from hashlib import sha1, sha256
from math import exp, fsum, isfinite, log, log1p, log2, sqrt
from pathlib import Path
from typing import NamedTuple
import argparse
import json

HERE = Path(__file__).resolve().parent
BASE = "https://raw.githubusercontent.com/METR/eval-analysis-public/"
VINTAGES = ("M", "L0", "L1")
ANCHORS = ("Claude 3.5 Sonnet (Old)", "GPT-5")
SPECS = ("archive", "early", "late", "equal")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check_bytes(meta, data):
    """Git's blob id includes a binary zero after the byte count."""
    require(len(data) == int(meta["bytes"]), "byte count")
    require(len(data.splitlines()) == int(meta["lines"]), "line count")
    require(sha256(data).hexdigest() == meta["sha256"], "SHA-256")
    header = ("blob %d" % len(data)).encode() + b"\0"
    require(sha1(header + data).hexdigest() == meta["git_blob"], "Git blob")


def verify_inputs(folder, fetch=False):
    with (HERE / "inputs.csv").open(encoding="utf8", newline="") as stream:
        manifest = list(DictReader(stream))
    require(len(manifest) == len(set(m["file"] for m in manifest)) == 11, "manifest")
    for row in manifest:
        path = folder / row["file"]
        if fetch and not path.exists():
            from urllib.request import urlopen
            url = BASE + row["commit"] + "/" + row["path"]
            with urlopen(url, timeout=90) as response:
                data = response.read(int(row["bytes"]) + 1)
            check_bytes(row, data)
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as f:
                f.write(data)
        check_bytes(row, path.read_bytes())


def dates(folder, vintage):
    lines = (folder / (vintage[0] + "_release_dates.yaml")).read_text().splitlines()
    require(lines[0] == "date:", "date key")
    result = {}
    for line in lines[1:]:
        if line.strip():
            name, day = line.strip().rsplit(": ", 1)
            require(name not in result, "non-unique date key")
            result[name] = date.fromisoformat(day)
    return result


def settings(folder, v):
    # Strict readers for the two pinned YAML layouts. Never interpret YAML tags.
    lines = (folder / (v + "_figs.yaml")).read_text().splitlines()
    penalty = 0.1 if v in ("M","J") else 1e-5
    start = lines.index("    headline: &wrangle_headline")
    headline = [l.strip() for l in lines[start:lines.index("", start)]]
    reg = [float(l.split()[-1]) for l in headline if l.startswith("regularization:")]
    require(reg == [penalty] and "weighting: invsqrt_task_weight" in headline and
            "exclude: []" in headline and "success_percents: [50, 80]" in headline,
            "unexpected specification")
    keys = ["non_frontier_agents"] if v == "M" else [
        "exclude_agents", "exclude_agents_from_all_fits"]
    excludes = set()
    for key in keys:
        start, = (i for i, l in enumerate(lines) if l.startswith(key + ":"))
        if lines[start].endswith("[]"):
            continue
        for line in lines[start+1:]:
            if not line.startswith("  - "):
                break
            excludes.add(line[4:])
    return penalty, excludes


class Trial(NamedTuple):
    run: str
    task: str
    family: str
    minutes: float
    y: int
    inv: float
    eq: float
    cloned: int
    version: object

    @property
    def cell(self):
        return self.task, self.family, self.minutes


def read(folder, v):
    by_name, seen, human, cells = defaultdict(list), set(), 0, {}
    with (folder / (v + ".jsonl")).open(encoding="utf8") as rows:
        for line in rows:
            r = json.loads(line)
            if r["alias"] == "human":
                human += 1
                continue
            u = Trial(r["run_id"], r["task_id"], r["task_family"],
                      r["human_minutes"], r["score_binarized"], r["invsqrt_task_weight"],
                      r["equal_task_weight"], int(r.get("cloned") or 0), r["task_version"])
            require(u.run not in seen, "repeat machine row")
            seen.add(u.run)
            require(u.y in (0, 1) and isfinite(u.minutes) and u.minutes > 0, "invalid y or time")
            require(all(isfinite(w) and w > 0 for w in (u.inv, u.eq)), "invalid weights")
            require(cells.setdefault(u.task, u.cell) == u.cell, "ambiguous task metadata")
            by_name[r["alias"]].append(u)
    require((len(seen), human, len(by_name)) ==
            {"M": (18171, 793, 14), "J": (40836, 793, 33), "L0": (40836, 793, 33), "L1": (23235, 773, 20)}[v],
            "unexpected records")
    return by_name


def count_weights(rows, equal=False):
    sizes = Counter(r.task for r in rows)
    counts = Counter(f for _, f in {(r.task, r.family) for r in rows})
    w = [1 / (sizes[r.task] * (1 if equal else sqrt(counts[r.family]))) for r in rows]
    total = fsum(w)
    return [x / total for x in w]


def compress(rows, weights):
    # Equal durations have a sufficient total mass and successful mass.
    cells = defaultdict(lambda: [[], []])
    for r, w in zip(rows, weights, strict=True):
        cells[r.minutes][0].append(w)
        if r.y:
            cells[r.minutes][1].append(w)
    return [(log2(t), fsum(w), fsum(y)) for t, (w, y) in sorted(cells.items())]


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + exp(-z))
    e = exp(z)
    return e / (1.0 + e)


def loss(points, a, b, lam):
    return 0.5 * lam * b*b + fsum(
        w * (max(z, 0) + log1p(exp(-abs(z)))) - y*z
        for x, w, y in points for z in [a + b*x])


def newton(points, lam):
    """Strictly convex when mass is positive, both outcomes occur and lambda > 0."""
    mass = fsum(w for x, w, y in points)
    p = fsum(y for x, w, y in points) / mass
    require(0 < p < 1 and len(points) >= 2 and lam > 0, "unidentified")
    a, b = log(p / (1-p)), 0.
    for _ in range(80):
        ga = iaa = iab = 0.
        gb, ibb = lam*b, lam
        for x, w, y in points:
            q = sigmoid(a+b*x)
            g = w*q - y
            h = w*q*(1-q)
            ga += g
            gb += g*x
            iaa += h
            iab += h*x
            ibb += h*x*x
        d = iaa*ibb - iab*iab
        require(d > 0 and isfinite(d), "nonpositive information determinant")
        da, db = (ibb*ga - iab*gb)/d, (iaa*gb - iab*ga)/d
        if max(abs(ga), abs(gb)) < 1e-12 and max(abs(da), abs(db)) < 1e-11:
            require(b < 0 and isfinite(a) and isfinite(b), "nondecreasing or invalid")
            return a, b
        tau = 1.
        old = loss(points, a, b, lam)
        while loss(points, a-tau*da, b-tau*db, lam) > old + 1e-14:
            tau *= .5
            require(tau > 1e-10, "line search")
        a -= tau*da
        b -= tau*db
    raise ValueError("Newton did not converge")


def profile_check(points, a, b, lam):
    # At fixed slope the intercept root is unique and the profiled derivative
    # is increasing. Independently bracket the root, without Newton or Hessians.
    def profile(slope):
        lo, hi = -100., 100.
        for _ in range(53):
            mid = (lo+hi)/2
            g = fsum(w/(1 + exp(-mid-slope*x)) - y for x, w, y in points)
            if g > 0:
                hi = mid
            else:
                lo = mid
        gp = fsum(x * (w/(1 + exp(-mid-slope*x)) - y) for x, w, y in points)
        return mid, gp + lam*slope
    require(abs(profile(b)[0]-a) < 1e-9 and
            profile(b-1e-8)[1] < 0 < profile(b+1e-8)[1], "profile mismatch")


def estimate(rows, weights, lam):
    points = compress(rows, weights)
    a, b = newton(points, lam)
    profile_check(points, a, b, lam)
    return a, b


def write(folder, name, rows):
    folder.mkdir(exist_ok=True, parents=True)
    with (folder / name).open("w", encoding="utf8", newline="") as stream:
        out = DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        for row in rows:
            out.writerow({k: format(v, ".12g") if isinstance(v, float) else v
                          for k, v in row.items()})


def audit(before, after):
    old, new = ({r.run: r for r in g} for g in (before, after))
    common = old.keys() & new.keys()
    a, b = ({r.task: r for r in g} for g in (before, after))
    tasks = a.keys() & b.keys()
    cells = {r.cell for r in before} & {r.cell for r in after}
    ver = [{(r.cell, r.version) for r in g} for g in (before, after)]
    return dict(rows_a=len(old), rows_b=len(new), same_id=len(common),
                different_scores=sum(old[k].y != new[k].y for k in common),
                different_cell=sum(old[k].cell != new[k].cell for k in common),
                tasks_a=len(a), tasks_b=len(b), same_task_id=len(tasks),
                recoded_minutes=sum(a[k].minutes != b[k].minutes for k in tasks),
                same_cell=len(cells), same_cell_known_version=len({
                    c for c, z in ver[0] & ver[1] if z is not None}),
                families=len({f for t, f, h in cells}))


def common_groups(groups):
    cells = set.intersection(*({r.cell for r in rows} for rows in groups))
    require(len({c[1] for c in cells}) >= 10 and len({c[2] for c in cells}) >= 2,
            "insufficient intersection")
    return [[r for r in rows if r.cell in cells] for rows in groups]


def january(folder, out):
    # The January snapshot is solely a provenance check. The row position
    # comparison has no claim on identity when the run ID has changed.
    old, new = (read(folder,v) for v in ("J","L0"))
    dj, dl = (dates(folder,v) for v in ("J","L0"))
    (pj,ej), (pl,el) = (settings(folder,v) for v in ("J","L0"))
    require(old.keys()==new.keys() and pj==.1 and pl==1e-5, "January roster")
    results = []
    for alias, earlier in sorted(old.items()):
        later = new[alias]
        require(dj[alias]==dl[alias] and (alias in ej)==(alias in el), "January metadata")
        paired=list(zip(earlier,later,strict=True))
        require(all(x.cell==y.cell and x.eq==y.eq and x.inv==y.inv for x,y in paired),
                "January task or weight")
        require(all((x.run!=y.run)==bool(y.cloned) for x,y in paired),
                "January clone flags")
        require(all(x.y==y.y and x.version==y.version for x,y in paired if x.run==y.run),
                "changed January run")
        require(len({x.run for x in earlier} & {y.run for y in later})==
                sum(x.run==y.run for x,y in paired), "January crosswalk")
        changes = [x for x,y in paired if x.y!=y.y]
        total=fsum(x.inv for x in earlier)
        def success(g):
            return fsum(x.y*x.inv for x in g)/total
        a,b=estimate(earlier,[x.inv for x in earlier],pl)
        results.append(dict(key=alias, runs=len(paired), same_id=sum(x.run==y.run for x,y in paired),
                            flagged=sum(y.cloned for x,y in paired),
                            changed_scores=sum(x.y!=y.y for x,y in paired),
                            from_zero=sum(x.y<y.y for x,y in paired),
                            changed_tasks=len({x.task for x in changes}),
                            max_minutes=max((x.minutes for x in changes), default=""),
                            old_success=success(earlier), new_success=success(later),
                            early_penalty=pj, compared_penalty=pl,
                            intercept=a, slope=b))
    write(out,"january.csv",results)


def run(folder, out, fetch=False):
    verify_inputs(folder, fetch)
    profiles, audits, deletions, entries = [], [], [], {}

    def add(v, key, g, scope, spec, w, lam):
        meta, _ = entries[v, key]
        a, b = estimate(g, w, lam)
        profiles.append(dict(**meta, scope=scope, spec=spec,
            runs=len(g), cloned_flags=sum(r.cloned for r in g),
            tasks=len({r.task for r in g}), families=len({r.family for r in g}),
            minimum=min(r.minutes for r in g), maximum=max(r.minutes for r in g),
            mass=fsum(w), penalty=lam, intercept=a, slope=b))

    for v in VINTAGES:
        cal, (reg, omitted) = dates(folder, v), settings(folder, v)
        for raw, g in sorted(read(folder, v).items()):
            key = raw.removesuffix(" (Inspect)")
            require((v, key) not in entries, "ambiguous alias")
            entries[v, key] = (dict(vintage=v, alias=raw, key=key,
                released=cal[raw].isoformat(), listed_exclusion=int(raw in omitted)), g)
            for spec in SPECS:
                weights = [r.eq if spec == "equal" else r.inv for r in g]
                total = fsum(weights)
                require(abs(total-1) < 1e-6, "weights not near unit sum")
                if spec == "archive":
                    cost = reg
                else:
                    weights = [w/total for w in weights]
                    cost = .1 if spec == "early" else .00001
                if spec in ("archive", "equal"):
                    counts = count_weights(g, spec == "equal")
                    require(max(abs(w-u) for w, u in zip(weights, counts)) < 1e-8,
                            "inconsistent published weights")
                add(v, key, g, "all", spec, weights, cost)
            if any(u.cloned for u in g):
                # Post hoc data quality stress. Removing flags changes task composition.
                kept = [u for u in g if not u.cloned]
                add(v, key, kept, "unflagged", "late", count_weights(kept), 1e-5)

    for v, w in (("M", "L0"), ("L0", "L1")):
        keys = sorted({k for x, k in entries if x == v} & {k for x, k in entries if x == w})
        for key in keys:
            a, b = entries[v, key], entries[w, key]
            require(a[0]["released"] == b[0]["released"], "unmatched date")
            audits.append(dict(a=v, b=w, key=key, **audit(a[1], b[1])))
            if w == "L1":
                for x, g in zip((v, w), common_groups([a[1], b[1]])):
                    add(x, key, g, "pair", "late", count_weights(g), 1e-5)

    anchors = [(v, k) for v in ("L0", "L1") for k in ANCHORS]
    same = common_groups([entries[anchor][1] for anchor in anchors])
    for (v, key), g in zip(anchors, same):
        for spec in ("late", "equal"):
            add(v, key, g, "anchors", spec, count_weights(g, spec == "equal"), 1e-5)
    for block, family in enumerate(sorted({r.family for r in same[0]}), 1):
        for (v, key), g in zip(anchors, same):
            rows = [r for r in g if r.family != family]
            a, b = estimate(rows, count_weights(rows), 1e-5)
            deletions.append(dict(block=block, vintage=v, key=key, intercept=a, slope=b))
    write(out, "profiles.csv", profiles)
    write(out, "overlap.csv", audits)
    write(out, "deletions.csv", deletions)
    january(folder, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fetch", action="store_true", help="get missing public inputs")
    args = parser.parse_args()
    run(args.inputs, args.out, args.fetch)
