"""Describe every released CSV field, with units and counts of empty cells."""
from pathlib import Path
import argparse
import csv
from extract import ROOT,put,render

MONEY="USD million"
VOLUME="baseline USD million"
PEOPLE="persons"
PAY="USD 100000"
RATIO="ratio"
ALPHA="elasticity"
MIXED="persons or USD million by metric"
RATE="persons or USD million per million by metric"
FLAGS="indicator"
ID="label"
TICKS="elasticity steps of 2^-23"
HUNDREDS="USD 100"
TEXT="text"


def unit(file,name):
    kind=Path(file).stem
    if file in ("claims.csv","queries.csv","screen.csv","review/screen.csv",
                "discovery.csv","hits.csv"):
        if name=="date_utc": return "UTC date"
        if name in ("hits_seen","matched","displayed","token_budget","rank"): return "count or position"
        return TEXT
    if name=="year": return "year"
    if name in ("node","supplier","area","industry","study","method","partition","deleted",
                "origin","reporter","block","measure","metric","case","bundle","status",
                "support","rule","technology","destination","source","code","period","region",
                "sector","statistic","pay_signs","emp_signs","crossing"): return ID
    if name in ("sigma","eta","upper","lower","upper_to_tie"): return ALPHA
    if name.endswith("usd100") or name in ("out","tls","sales_gap","cost_gap","sales_to_US_E"):
        return HUNDREDS
    if name=="pay_usd100k": return PAY
    if name=="emp_100": return "100 persons"
    if file.startswith("data/"):
        if kind=="audit": return "see statistic"
        if name in ("compatible","tax_compatible"): return FLAGS
        return HUNDREDS
    if file.startswith("detailed/"):
        if kind=="raw_errors": return HUNDREDS if name=="T" else "integer per methods.md"
        if name in ("steps","power","price_steps","quantity_steps"): return "count"
        if "below_" in name: return FLAGS
        if name=="va": return HUNDREDS
        if name.startswith(("x","dx_")): return VOLUME
        return RATIO
    if kind=="switch": return "percent"
    if kind=="bundles": return RATIO if name=="gamma" else PEOPLE
    if kind=="origins": return RATIO if name=="weight" else FLAGS
    if kind=="certificate":
        if name.endswith("ticks"): return TICKS
        if name.startswith("dF"): return "measure per elasticity in F"
        return "by measure per dictionary.md"
    if kind=="checks":
        if name.startswith("max_closure"): return FLAGS
        if name in ("integer_radius","scale","ticks_per_unit"): return "integer per methods.md"
        return RATIO
    if kind=="composition": return RATIO if name=="factor" else "USD 100000 or 100 persons"
    if kind=="channels": return MIXED
    if kind=="contracts": return RATIO if name.startswith("fixed_share") else MIXED
    if kind=="claims":
        return RATIO if name in ("mobile","foreign_share_US","US_share_abroad") else MONEY
    if kind=="allocation": return RATIO if name=="free_share_to_tie" else MIXED
    if kind=="concentration":
        if name=="guarantee_without": return FLAGS
        if name.startswith("share_"): return RATIO
        return "persons per USD million"
    if kind=="bundle_bounds":
        if name=="opposite_at_one": return FLAGS
        if name in ("order_error_max","feedback_max","sufficient_share_strictly_above"): return RATIO
        return "persons per USD million"
    if kind=="mix":
        if name in ("old_pass_any_share","strict_below_double","opposite_90_05"): return FLAGS
        if name=="cuts": return "count"
        if name in ("old_US_upper","old_67_lower","US_upper_90_05","lower_67_90_05"):
            return "persons per USD million"
        return RATIO
    if kind=="retained":
        if name=="x0_US_E": return VOLUME
        if name.startswith("tie_") or name in ("saving","mu"): return RATIO
        if name.startswith(("retain","quarter","all")): return MIXED
        return RATE
    if kind=="nested":
        if name.startswith(("foreign_min","foreign_max","twofold_")) or name in ("initial","change"):
            return MIXED
        if name.endswith("per_dollar"): return RATE
        return RATIO
    if kind=="omissions":
        if name in ("reporters","missing_nodes","n_pos","n_neg"): return "count"
        if name=="intensity_to_tie": return "persons per baseline USD million"
        if name.startswith("sum_"): return VOLUME
    if kind=="joint":
        if name in ("active_unknown","n_pos","n_neg"): return "count"
        if name.startswith("sum_"): return "baseline USD million or potential USD million pay"
        if name in ("cap_to_tie","test_cap"): return "persons per baseline USD million or fraction of VA"
        return MIXED
    if name.startswith(("emp","inp_emp","ret_emp")): return PEOPLE
    if name.startswith(("va","pay","inp_pay","ret_pay","inp_va","ret_va")): return MONEY
    if name in ("tax","residual","leak","retained","rent","additional_input_bill","spending"):
        return MONEY
    if name.startswith(("dX","dx","q_","x0","ret_x","inp_x")) or "omitted_" in name:
        return VOLUME
    if name in ("x","q"): return VOLUME
    if name=="b": return "share of initial budget"
    return RATIO


def catalog():
    rows=[["file","column","unit","rows","empty"]]
    files=[p for d in ("","review","data/2022","data/2019","detailed","results","tables")
           for p in (ROOT/d).glob("*.csv") if p.name!="schema.csv"]
    for path in sorted(files):
        file=path.relative_to(ROOT).as_posix()
        with path.open(encoding="utf8",newline="") as f:
            head,*data=csv.reader(f)
        if not data or len(head)!=len(set(head)) or any(len(r)!=len(head) for r in data):
            raise ValueError("Invalid CSV "+file)
        for j,n in enumerate(head):
            missing=sum(row[j]=="" for row in data)
            rows.append([file,n,unit(file,n),len(data),missing])
    return {"schema.csv":render(rows)}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    options=p.parse_args()
    put(catalog(),ROOT,options.write)
    print("CSV schema and counts OK")
