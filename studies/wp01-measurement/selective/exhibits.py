"""Typeset tables and vector figures from public checked aggregates."""
from csv import DictReader
from pathlib import Path
from replicate import verify

HERE = Path(__file__).resolve().parent
REV = {"arm_mean": "Arm means", "unbounded": "Any review",
       "initial": "Initial only", "to60": "0--60 min"}
CELL = {"pooled": "Pooled", "developer": "Developer", "rule": "Forecast group",
        "developer_rule": r"Developer $\times$ group"}


def records(name, **filters):
    with (HERE/"tables"/(name+".csv")).open(encoding="utf-8") as f:
        return [r for r in DictReader(f)
                if all(r[k] == str(v) for k, v in filters.items())]


def row(name, **filters):
    found = records(name, **filters)
    assert len(found) == 1
    return found[0]


def num(x, d=1, s=1):
    y = float(x)*s
    if abs(y) == float("inf"):
        return r"+\infty" if y > 0 else r"-\infty"
    return f"{y:.{d}f}"


def interval(r, k, d=1, s=1):
    return "$["+num(r[k+"_lo"], d, s)+", "+num(r[k+"_hi"], d, s)+"]$"


def cash(r, *keys, d=1, s=1):
    return ["$"+num(r[k], d, s)+"$" for k in keys]


def put(name, lines):
    assert name.isalpha()
    return "\\newcommand{\\"+name+"}{%\n"+"\n".join(lines)+"%\n}\n"


def table(name, rows):
    return put(name, [" & ".join(line)+r" \\" for line in rows])


def tables():
    out = []
    rr = records("regressions")
    labels = ["Arm means", "Initial only", "0 / 60", "60 / 0", "0 / 0", "60 / 60"]
    out.append(table("ReplRows", [[label]+cash(r, "log_transform", "raw_ratio", d=2, s=100)
                      +[interval(r, "cluster_t", 2, 100)] for r, label in zip(rr, labels)]))
    out.append(table("BaseRows", [[label, r["issues"]]
                       +cash(r, "f0_mean", "f1_mean", "initial_mean", d=2)
                       +[r["review_missing"], r["review_zero"]]+cash(r, "review_mean", d=2)
                       for label, r in zip(("Disallowed", "Allowed"), records("sample"))]))
    out.append(table("PrecisionRows",
                     [[label]+cash(rr[0], k+"_se", d=5)+[interval(rr[0], k, 2, 100)]
                      for label, k in (("Classical", "classical"),
                                       ("HC3", "hc3"), ("Developer cluster", "cluster"))]))
    out.append(table("CellRows", [[CELL[r["by"]], r["groups_both"], r["overlap_n"],
                                  interval(r, "share", 1, 100), interval(r, "gain", 2),
                                  interval(r, "net", 1)]
                           for r in records("cells", review="unbounded")]))
    out.append(table("AreaRows", [[r["from_minutes"]+"--"+r["to_minutes"]]
                  +cash(r, "low_contribution", "high_contribution", d=3)
                  +cash(v, "low_contribution", "high_contribution", d=3)
                  for r, v in zip(records("witness_areas", review="arm_mean"),
                                  records("witness_areas", review="unbounded"))]))
    out.append(table("PointRows", [[REV[r["review"]], interval(r, "share", 1, 100),
                          interval(r, "gain", 2), interval(r, "loss", 2), interval(r, "net", 2)]
                          for r in records("marginals", threshold=20, cap=240)]))
    out.append(table("EstimandRows", [[k, row("selector", review="arm_mean", threshold=k,
                                   cap=240)["eligible"]]
                  +[interval(row("marginals", threshold=k, cap=240, review=mode),
                             "share", 1, 100) for mode in ("arm_mean", "unbounded")]
                  +cash(row("selector", review="arm_mean", threshold=k, cap=240),
                        "vs_never_lo", "vs_always_lo", d=2)
                  for k in ("10", "20", "30")]))
    out.append(table("SensitivityRows", [[k if k != "+inf" else "None",
                    interval(row("marginals", review="unbounded", threshold=20, cap=k),
                             "net", 1),
                    interval(row("marginals", review="unbounded", threshold=20, cap=k),
                             "gain", 2)]
                    +cash(row("selector", review="arm_mean", threshold=20, cap=k),
                          "vs_never_lo", "vs_always_lo", d=2)
                    for k in ("120", "240", "480", "+inf")]))
    out.append(table("PolicyRows", [[REV[k]]
                    +[interval(row("selector", review=k, threshold=20, cap=240), c, 2)
                      for c in ("vs_never", "vs_always", "vs_never_std", "vs_always_std")]
                    for k in ("unbounded", "to60")]))
    out.append(table("CIrows", [[REV[r["review"]], r["arbitrary"],
                    interval(r, "share", 1, 100), interval(r, "gain", 1),
                    interval(r, "vs_never", 1), interval(r, "vs_always", 1)]
                    for r in records("projection")]))
    out.append(table("OmitRows", [[REV[r["review"]], r["added"], r["target_n"]]
                    +cash(r, "share_hi", s=100)+[interval(r, "gain", 2), interval(r, "net", 2)]
                    for r in records("omissions", basis="empirical")]))
    out.append(table("DirectRows", [[REV[r["review"]], r["arbitrary"],
                      r["at_least_below_threshold"], r["at_most_meeting_threshold"]]
                  +cash(r, "incidence_upper", "deterministic_k_upper", d=2, s=100)
                    for r in records("directional")]))
    return "".join(out)


def axes(xmin, xmax, step, height, cm):
    arr = [r"\begin{tikzpicture}[x="+str(cm)+r"cm,y=1cm,font=\sffamily\small]"]
    for tick in range(xmin, xmax+1, step):
        col = "slate" if tick == 0 else "faint"
        arr += [rf"\draw[{col}] ({tick},0) -- ({tick},{height});",
                rf"\node[below,text=slate,font=\sffamily\footnotesize] at ({tick},0) {{${tick}$}};"]
    return arr


def segment(l, h, i, col="blue", thick="2.1pt"):
    return [rf"\draw[{col},line width={thick}] ({l},{i})--({h},{i});",
            rf"\draw[{col},line width=.85pt] ({l},{i-.12})--({l},{i+.12}) ({h},{i-.12})--({h},{i+.12});"]


def charts():
    z = axes(0, 100, 20, 4.15, .085)
    for idx, (title, r, col) in enumerate([
        ("Arm means", row("marginals", review="arm_mean", cap=240, threshold=20), "sea"),
        ("Any review", row("marginals", review="unbounded", cap=240, threshold=20), "blue"),
        ("All fair, any review", row("projection", review="unbounded", arbitrary=0), "slate"),
        ("25 unknown, any review", row("projection", review="unbounded", arbitrary=25), "coral")]):
        y = 3.65-idx
        low, high = 100*float(r["share_lo"]), 100*float(r["share_hi"])
        z += [rf"\node[left,text=ink] at (-1,{y}) {{{title}}};"]
        z += segment(low, high, y, col)
        z += [rf"\node[right,text={col}] at (102,{y}) {{${high:.1f}\%$}};"]
    z += [r"\draw[slate!50,densely dashed] (-47,2.15)--(120,2.15);", r"\end{tikzpicture}"]
    out = put("IncidencePlot", z)
    z = axes(-80, 80, 20, 3.0, .064)
    r = row("refined", review="unbounded", arbitrary=25, order="shared_split")
    g = row("selector", review="unbounded", threshold=20, cap=240)
    t = row("selector", review="arm_mean", threshold=20, cap=240)
    for k, lab, y in (("vs_never", "Against no access", 2.35),
                       ("vs_always", "Against full access", .95)):
        z += [rf"\node[left,text=ink] at (-82,{y}) {{{lab}}};"]
        z += segment(float(r[k+"_lo"]), float(r[k+"_hi"]), y+.14, "blue", "1.5pt")
        z += segment(float(g[k+"_lo"]), float(g[k+"_hi"]), y-.14, "sea", "3.4pt")
        val = float(t[k+"_lo"])
        z += [rf"\fill[coral,draw=white,line width=.6pt] ({val},{y-.14}) circle[radius=2.5pt];"]
    out += put("PolicyPlot", z+[r"\end{tikzpicture}"])
    z = axes(0, 35, 5, 2.7, .254)
    for y, title, r in zip((2.1, .8), ("Developer", r"Developer $\times$ group"),
                            records("null_calibration")):
        m = 100*float(r["mean_under_null"])
        sd = 100*float(r["sd_under_null"])
        obs = 100*float(r["empirical"])
        z += [rf"\node[left,text=ink] at (-.5,{y}) {{{title}}};"]
        z += segment(m-sd, m+sd, y+.14, "blue", "1pt")
        z += [rf"\fill[blue] ({m},{y+.14}) circle[radius=2.35pt];",
              rf"\fill[coral] ({obs},{y-.14}) circle[radius=2.35pt];",
              rf"\node[right,text=blue,font=\sffamily\footnotesize] at (35.6,{y+.14}) {{${m:.1f}$}};",
              rf"\node[right,text=coral,font=\sffamily\footnotesize] at (35.6,{y-.18}) {{${obs:.1f}$}};"]
    out += put("PlaceboPlot", z+[r"\end{tikzpicture}"])
    return out


if __name__ == "__main__":
    verify("TABLES.sha256")
    (HERE/"build").mkdir(exist_ok=True)
    (HERE/"build"/"exhibits.tex").write_text(tables()+charts(), encoding="utf-8")
