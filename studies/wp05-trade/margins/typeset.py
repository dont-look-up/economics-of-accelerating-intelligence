"""Build the new T2 figure and numerical table bodies from audited CSVs."""
from decimal import Decimal as D
from pathlib import Path
import argparse

from extension import ROOT, rows

LABELS = ["India, computer", "Israel, computer", "Israel, professional", "Costa Rica, professional"]


def selected():
    result = [x for x in rows("extension/capacity.csv")
              if D(x["foreign_share"]) == 1 and D(x["elasticity"]) == D("1.5")]
    assert [(x["country"], x["sector"]) for x in result] == [
        ("IND", "computer"), ("ISR", "computer"), ("ISR", "professional"), ("CRI", "professional")]
    return result


def color(v, digits=3):
    return "$"+f"{D(v):+.{digits}f}"+"$"


def plot():
    out = [r"% Generated from extension/capacity.csv by typeset.py",
           r"\begin{tikzpicture}[x=.47cm,y=1cm,font=\sffamily\small,text=ink]"]
    for tick in [18, 22, 26, 30, 34, 38, 40]:
        out.append(rf"\draw[faint] ({tick},0)--({tick},3.94);")
        out.append(rf"\node[anchor=north,text=slate,font=\sffamily\footnotesize] at ({tick},0) {{{tick}\%}};")
    out.append(r"\draw[coral,dashed] (20,0)--(20,3.94);")
    out.append(r"\node[anchor=north,text=coral,font=\sffamily\footnotesize] at (20,0) {20\%};")
    for j, (r, name) in enumerate(zip(selected(), LABELS, strict=True)):
        y = 3.46-j
        out.append(rf"\node[anchor=east] at (17.53,{y:.2f}) {{{name}}};")
        for a, o, col, step in [("new","u","blue",.18), ("old","old","sea",-.18)]:
            pos = y+step
            lo, hi = (D(100)*D(r[a+"_"+k]) for k in ("min", "max"))
            point = D(100)*D(r[o])
            out.append(rf"\draw[{col},line width=2.3pt,line cap=round] ({lo:.5f},{pos:.2f})--({hi:.5f},{pos:.2f});")
            if a == "new":
                out.append(rf"\filldraw[draw={col},fill=white,line width=.9pt] ({point:.5f},{pos:.2f}) circle (2.05pt);")
            else:
                out.append(rf"\fill[{col}] ({point:.5f},{pos:.2f}) circle (2.3pt);")
            out.append(rf"\node[anchor=west,text={col},font=\sffamily\footnotesize] at ({hi+D('.3'):.5f},{pos:.2f}) {{{point:.2f}}};")
    return "\n".join(out+[r"\end{tikzpicture}", ""])


def capacity():
    for name, r in zip(LABELS, selected(), strict=True):
        yield [name, f"{D(r['removal'])*100:.3f}", f"{D(r['u'])*100:.2f}",
               f"{D(r['old'])*100:.2f}", color(r["maximum"], 4),
               "$[" + f"{D(r['max_display_low']):+.4f}, {D(r['max_display_high']):+.4f}" + "]$"]


def adoption():
    for label, combo in zip(LABELS, selected(), strict=True):
        def select(cut, mode):
            r, = [r for r in rows("extension/decisions.csv")
                  if r["country"] == combo["country"] and r["sector"]==combo["sector"]
                  and D(r["foreign_share"]) == 1 and D(r["manual"])==1 and D(r["setup"])==0
                  and D(r["saving"])==D(cut) and r["case"]==mode]
            return r
        a, b, h = select(".10","capacity"), select(".20","capacity"), select(".20","add")
        yield [label, f"{D(a['saving_required'])*100:.2f}", color(a["profit_change"]),
               color(b["profit_change"]), color(h["profit_change"]), color(h["d_delta"])]


def scope():
    for r, v in zip(rows("rbi_scope.csv"), rows("extension/rbi_bounds.csv"), strict=True):
        if r["unit"] != "INR_crore":
            continue
        numbers = [r["total"], r["US"], r["computer"], v["computer_us_min"], v["computer_us_max"]]
        yield [r["period"].replace("-","--")] + [f"{D(i):,.0f}" for i in numbers] + [
            f"{D(v['min_pct']):.2f}--{D(v['max_pct']):.2f}"]


def export(out):
    out.mkdir(exist_ok=True, parents=True)
    (out/"thresholds.tex").write_text(plot(), encoding="utf-8")
    for name, src in [("capacity",capacity), ("decisions",adoption), ("scope",scope)]:
        data = "\n".join(" & ".join(row)+r" \\" for row in src())+"\n"
        (out/(name+".tex")).write_text(data, encoding="utf-8")


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=ROOT/"extension")
    export(p.parse_args().out)
