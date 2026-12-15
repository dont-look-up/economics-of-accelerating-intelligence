"""Generate the numerical exhibits included by paper.tex. Units in body headers."""
import argparse
from decimal import Decimal, localcontext
from fractions import Fraction as F
from supply import calculate, load, publish, show
from cash import calculate_extra
from financing import compute as bilateral


def num(v, digits=1):
    z = F(v)
    with localcontext() as ctx:
        ctx.prec = 55
        n = f"{Decimal(z.numerator)/Decimal(z.denominator):,.{digits}f}"
    if n.startswith("-"):
        return r"\(-\)"+n[1:]
    return n


def match(table, **keys):
    row, = (r for r in table if all(r[k] == v for k, v in keys.items()))
    return row


def tab(header, body):
    n = len(header)
    def line(row):
        if len(row) != n:
            raise ValueError(row)
        return " & ".join(row) + r" \\"
    return "\n".join([
        r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}l" + "r"*(n-1)+r"@{}}",
        r"\toprule", line(header),r"\midrule",
        *(line(row) if row else r"\midrule" for row in body),
        r"\bottomrule",r"\end{tabular*}", ""])


def follows(label, rows, key, precision=1, factor=1):
    return [label]+[num(r[key]*factor, precision) for r in rows]


def tables():
    aa, zz = load("associate"), load("counterparty")
    a, z = list(aa.values()), list(zz.values())
    gg = load("groups")
    t = calculate()
    h = calculate_extra()["supplement"]
    y = ["2023","2024","2025"]
    files = {}
    files["groups"] = tab(["Consolidated operating margin (\\%)", *y],
        [follows(name, [r for r in t["operating"] if r["group"] == name],"margin_pct",2)
         for name in ("ZEISS","ASML","TSMC")])
    files["ledger"] = tab(["EUR million unless indicated", *y],[
        follows("Purchases from related group", a, "purchases_eurm"),
        follows("Investee net sales, lagged", a, "lagged_sales_eurm"),
        follows("Investee net income, lagged", a, "lagged_net_income_eurm"),
        follows("ASML proportionate share", a, "proportionate_income_eurm"),
        follows("Policy alignment", a, "policy_alignment_eurm"),
        follows("Acquisition basis", a, "basis_adjustment_eurm"),
        follows("Intercompany profit elimination", a, "intercompany_elimination_eurm"),
        follows("Income recognized by ASML", a, "recognized_income_eurm"),
        follows("Dividend received by ASML", a, "dividend_received_eurm"),
        [],
        follows("Proportionate share per 100 purchased", t["ownership"], "pro_rata_per100",2),
        follows("Recognized income per 100", t["ownership"], "recognized_per100",2),
        follows("Dividend received per 100", t["ownership"], "receipt_per100",2)])
    files["money"] = tab(["EUR million",*y],[
        follows("Paid by September year-end", z, "paid_to_asml_eurk",3,F(1,1000)),
        follows("Due at September year-end", z, "payable_to_asml_eurk",3,F(1,1000)),
        follows("Received in calendar year", a, "dividend_received_eurm"),
        follows("Carrying value at December year-end", a, "investment_eurm"),
        follows("Change in carrying value", h, "change_eurm"),
        follows("OCI attributable to associate", a, "oci_share_eurm"),
        follows("Cash flow adjustment for associate", h, "adjustment_eurm"),
        follows("Gap with income, OCI and cash", h, "simple_gap_eurm"),
        follows("Gap using broader adjustment", h, "extended_gap_eurm")])
    assign = bilateral()["assignment"]
    c = []
    for july, june, label in ((0,0,"Neither"), (0,1,"June"), (1,0,"July"), (1,1,"Both")):
        one, two = [match(assign, november_in_total=included, july_in_column=july, june_in_column=june)
                    for included in (1,0)]
        c.append([label, num(one["needed_repayment_eurm"],3)] +
                 ["Yes" if r["attainable"] else "No" for r in (one,two)])
    files["funding"] = tab(["In loan column","Minimum","Fits within 87.9","Fits within 256.9"],c)
    geo = [r for r in t["geography"] if r["start"] == 2024]
    files["geography"] = tab(["Customer facility", "2024", "2025", "Change", "Elsewhere"],
        [[r["region"]]+[num(r[k]) for k in ("start_sales_eurm","end_sales_eurm",
                                            "block_change_eurm","change_outside_eurm")]
         for r in geo[:-1]] + [[], ["Taiwan + S. Korea"]+
        [num(geo[-1][k]) for k in ("start_sales_eurm","end_sales_eurm","block_change_eurm",
                                    "change_outside_eurm")],
         ["Worldwide", num(gg[2024]["asml_sales_eurm"]), num(gg[2025]["asml_sales_eurm"]),
          num(geo[-1]["global_change_eurm"]), "---"]])
    rows = []
    for theta, m, r, q, k in ((0,10,0,1,0), (F(".249"),0,0,1,0),
            (F(".249"),10,0,1,0), (F(".249"),10,1,1,0),
            (F(".249"),10,1,1,1), (F(".249"),10,1,F(".25"),1)):
        row = match(t["substitution"], theta=theta, margin=m, rho=0, alpha=1, reroute=r, q=q, fixed=k)
        rows.append([num(100*theta,1), str(m), str(r), num(q,2), str(k)] + [
            num(row[col],2) for col in ("switch_premium_cutoff","switch_advantage","outage_loss","restore_advantage")])
    files["switch"] = tab([r"Stake \%",r"\(m\)",r"\(r\)",r"\(q\)",r"\(F\)",
        r"\(p^*\)","Switch gain","Outage loss","Restore gain"], rows)
    units = F(1,1000)
    scoped = [match(t["categories"],year=i,scope="outer") for i in (2024,2025)]
    hpc = [match(t["categories"],year=i,scope="HPC") for i in (2024,2025)]
    groups = list(gg.values())[1:]
    files["tsmc"] = tab([r"NT\$ billion, except shares", *y[1:]],[
        follows("Net revenue", groups,"tsmc_net_revenue_twdm",3,units),
        follows("Operating income",groups,"tsmc_operating_income_twdm",3,units),
        follows("High-performance computing sales",groups,"tsmc_hpc_twdm",3,units),
        follows("HPC share of sales (\\%)",hpc,"sales_frac_lo",2,100),
        follows("Minimum HPC operating income",hpc,"income_floor_twdm",3,units),
        follows(r"Accelerator income ceiling at 20\% of sales",scoped,"income_cap_twdm",3,units),
        follows(r"Ceiling as share of operating income (\%)",scoped,"share_cap_pct",2)])
    results = []
    chart = []
    for name, tag, label, style in (("outer","10--20 / 10--20","Outer","a"),
            ("narrow","13--17 / 17--20","Narrow","b"),
            ("example","15 / 18","Example","c")):
        rows = [r for r in t["frontier"] if r["scope"] == name]
        first = [r for r in t["thresholds"] if r["scope"] == name]
        results.append([tag, num(rows[0]["upper_growth_share_pct"],2),
                        num(rows[1]["upper_growth_share_pct"],2)]+[
                        num(100*r["min_margin_drift"],2) for r in first])
        coords = " ".join("("+show(100*r["max_margin_drift"])+","+show(r["upper_growth_share_pct"])+")" for r in rows)
        chart += [r"\addplot["+style+r",line width=1.15pt] coordinates {"+coords+"};",
                  r"\addlegendentry{"+label+"}"]
    chart.append(r"\addplot[only marks,mark=*,mark size=1.9pt,ink,forget plot] coordinates {"+
                 " ".join("("+show(100*r["min_margin_drift"])+",100)"
                          for r in t["thresholds"] if r["share_of_change"] == 1)+"};")
    files["thresholds"] = tab([r"Sales shares, \% (2024 / 25)",r"\(U(0)\)",r"\(U(.1)\)",
                               "Half", "All"], results)
    files["curves"] = "\n".join(chart)+"\n"
    return {"tables/"+k+".tex": v for k, v in files.items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    publish(tables(), p.parse_args().write)
    print("Numerical exhibits complete")
