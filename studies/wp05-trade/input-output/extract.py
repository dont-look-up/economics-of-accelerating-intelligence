"""Build the distributed annual ICIO/TiM input files. No multipliers are fitted here.

Input ICIO amounts are USD millions at four decimals. Store integer hundreds of US
dollars. TiM reports employment in thousands, and compensation in USD millions.
"""
import argparse
import csv
import gzip
import io
from collections import Counter
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
YEARS = (2022, 2019)
USES = ["HFCE", "NPISH", "GGFC", "GFCF", "INVNT", "DPABR"]
GROUPS = ["E", "M", "R"]
TRADE = ("C26", "C13T15", "C29", "C", "_T")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
TAIL = ["TLS", "VA", "OUT"]


def render(rows):
    buf = io.StringIO(newline="")
    csv.writer(buf,lineterminator="\n").writerows(rows)
    return buf.getvalue().encode("utf-8")


def put(files, dest, write):
    for name, data in files.items():
        if len(data) > 470000:
            raise ValueError("Revisit partitioning of "+name)
        path = dest / name
        if write:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
        elif not path.is_file() or path.read_bytes() != data:
            raise ValueError(f"Mismatch in {path}")


def units(text):
    if text == "0":
        return 0
    # Values in ICIO print at most four places, including shorthand 1e-04.
    if "e" in text.lower():
        x = Decimal(text)*10000
        if x != int(x):
            raise ValueError(text)
        return int(x)
    whole, _, part = text.partition(".")
    if len(part) > 4:
        raise ValueError(text)
    return int(whole+part.ljust(4,"0"))


def sectors(k):
    return "E" if k == "C26" else "M" if k.startswith("C") else "R"


def tim_group(k):
    if k.startswith("C24"):
        return "C24"
    if k.startswith("C30"):
        return "C30"
    return k if k.startswith("C") else "other"


def metadata(source):
    # The Item IDs in the row sheet are not unique. Use text labels.
    with ZipFile(source/"ReadMe_ICIO_small.xlsx") as z:
        strings = ["".join(x.itertext()) for x in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        def codes(n):
            rows = ET.fromstring(z.read(f"xl/worksheets/sheet{n}.xml")).iter(NS+"row")
            out = []
            for row in rows:
                parts = []
                for cell in row.findall(NS+"c"):
                    elem = cell.find(NS+"v")
                    if elem is not None:
                        s = elem.text
                        parts.append(strings[int(s)] if cell.get("t") == "s" else s)
                if parts and parts[0].isdigit():
                    out.append((int(parts[0]), parts[1]))
            return out
        rows, cols = codes(4), codes(5)
    if len(rows) != 4053 or len(cols) != 4537:
        raise ValueError("metadata dimensions")
    row, col = [s for _,s in rows], [s for _,s in cols]
    areas = [s.split("_",1)[0] for s in row[:4050:50]]
    sectors = [s.split("_",1)[1] for s in row[:50]]
    nodes = [a+"_"+k for a in areas for k in sectors]
    fd = [a+"_"+k for a in areas for k in USES]
    if (len(set(areas)) != 81 or len(set(sectors)) != 50 or row != nodes+TAIL
            or col != nodes+fd+["OUT"]):
        raise ValueError("inconsistent workbook labels")
    duplicates = {n:c for n,c in Counter(n for n,_ in rows).items() if c>1}
    return areas, sectors, nodes, fd, duplicates


def satellites(source, year, areas):
    wanted = {"oecd_tim": {("LABR", "USD"):6, ("EMPN", "PS"):3},
              "oecd_tiva": {("VALU", "USD"):6}}
    rows = {}
    for key, checks in wanted.items():
        with gzip.open(source/(key+".csv.gz"), "rt", encoding="utf-8-sig", newline="") as f:
            for rec in csv.DictReader(f):
                unit = (rec["MEASURE"], rec["UNIT_MEASURE"])
                a, ind = rec["REF_AREA"], rec["ACTIVITY"]
                if (unit not in checks or rec["TIME_PERIOD"] != str(year) or a not in areas):
                    continue
                if rec["COUNTERPART_AREA"] != "W" or rec["FREQ"] != "A" or int(rec["UNIT_MULT"]) != checks[unit]:
                    raise ValueError("unexpected SDMX units")
                m = (unit[0], a, ind)
                if m in rows or not rec["OBS_VALUE"]:
                    raise ValueError(f"duplicate or ambiguous observation {m}")
                rows[m] = rec["OBS_VALUE"]
    return rows


def compress(source, year, detail=None, store=None):
    areas, industries, nodes, fd, duplicates = metadata(source)
    labels = [a+"_"+g for a in areas for g in GROUPS]
    gmap = [3*(k//50)+GROUPS.index(sectors(industries[k%50])) for k in range(4050)]
    ancil = satellites(source, year, areas)
    grouped = [[0]*243 for _ in labels]
    by_use = [[0]*6 for _ in labels]
    invest = [[0]*81 for _ in areas]
    row_out = []
    cols = [0]*4050
    row_gap, zero_check = [], []
    minima = [0]*7
    nneg = [0]*7
    out = {}
    with (source/f"{year}_SML.csv").open("r",encoding="utf-8-sig") as f:
        if f.readline().strip().split(",") != ["V1"]+nodes+fd+["OUT"]:
            raise ValueError("ICIO column labels differ")
        for k, expected in enumerate(nodes+TAIL):
            r = f.readline().strip().split(",")
            if len(r) != 4538 or r[0] != expected:
                raise ValueError((k, expected, r[0], len(r)))
            raw = [units(v) for v in r[1:]]
            if k >= len(nodes):
                out[expected] = raw
                continue
            z, y, total = raw[:4050], raw[4050:-1], raw[-1]
            row_out.append(total)
            row_gap.append(total-sum(z)-sum(y))
            g = gmap[k]
            dest = grouped[g]
            if detail is not None:
                detail(z)
            for i, val in enumerate(z):
                if val:
                    cols[i] += val
                    dest[gmap[i]] += val
                    if val < 0:
                        nneg[0] += 1
                        minima[0] = min(minima[0],val)
            for i, val in enumerate(y):
                kind = i%6
                by_use[g][kind] += val
                if val < 0:
                    nneg[1+kind] += 1
                    minima[1+kind] = min(minima[1+kind],val)
                if g%3 == 0 and kind == 3:
                    invest[k//50][i//6] = val
            if total == 0:
                zero_check.append((expected,sum(map(abs,z)),sum(map(abs,y))))
        if f.read().strip():
            raise ValueError("extra ICIO rows")
    output, va, tax = (out[s][:4050] for s in ("OUT","VA","TLS"))
    if row_out != output:
        raise ValueError("row and column output mismatch")
    gap = [x-v-t-z for x,v,t,z in zip(output,va,tax,cols)]
    if store is not None:
        store.update(output=output,va=va,tax=tax,gap=gap,nodes=nodes,ancil=ancil)
    def sums(items):
        totals = [0]*243
        for g,val in zip(gmap, items):
            totals[g] += val
        return totals
    gross, cost, product_tax = map(sums,(output,va,tax))
    agreements = [["area","industry","icio_usd100","tiva_usd100","difference_usd100",
                   "allowance_usd100","compatible","tax_usd100","tax_adjusted_gap_usd100",
                   "tax_allowance_usd100","tax_compatible"]]
    for j,a in enumerate(areas):
        for code in TRADE:
            if ("VALU",a,code) not in ancil:
                continue
            ids = [i for i,s in enumerate(industries) if code=="_T" or s==code
                   or (code == "C" and s.startswith("C"))]
            v = sum(va[50*j+i] for i in ids)
            alt = units(ancil["VALU",a,code])
            radius2 = len(ids)+10 # Half a final digit at each precision.
            # After checking the plain VA comparison, inspect the distinct
            # TiVA definition including taxes less subsidies on intermediate products.
            taxes = sum(tax[50*j+i] for i in ids)
            leftover = v+taxes-alt
            radius_tax = radius2+len(ids)
            agreements.append([a,code,v,alt,v-alt,f"{radius2/2:.1f}",int(2*abs(v-alt)<=radius2),
                               taxes,leftover,f"{radius_tax/2:.1f}",int(2*abs(leftover)<=radius_tax)])
    def sat(m,a,g):
        ids = {"E":("C26",), "M":("C","C26"), "R":("_T","C")}[g]
        if any((m,a,k) not in ancil for k in ids):
            return ""
        values = [Decimal(ancil[m,a,k]) for k in ids]
        x = values[0]-sum(values[1:])
        if x*10 != int(x*10):
            raise ValueError("satellite has finer precision than expected")
        return int(x*10)
    account = [["node","out","va","tls","sales_gap","cost_gap","pay_usd100k","emp_100",*USES]]
    for n,r in enumerate(labels):
        a,g = r.split("_")
        account.append([r,gross[n],cost[n],product_tax[n],gross[n]-sum(grouped[n])-sum(by_use[n]),
                        gross[n]-cost[n]-product_tax[n]-sum(z[n] for z in grouped),
                        sat("LABR",a,g),sat("EMPN",a,g),*by_use[n]])
    files = {f"{year}/accounts.csv":render(account),
             f"{year}/investment.csv":render([["supplier",*areas]]+[[a]+row for a,row in zip(areas,invest)]),
             f"{year}/concordance.csv":render(agreements)}
    for j,g in enumerate(GROUPS):
        files[f"{year}/z_{g}.csv"] = render([["supplier",*labels]]+
                           [[labels[i]]+grouped[i] for i in range(j,len(labels),3)])
    rows = [["statistic","value"]]
    def measure(label,value):
        rows.append([label,value])
    for kind,r in [("sales",row_gap),("cost",gap)]:
        limit = (4050+1+(486 if kind=="sales" else 2))/2
        measure(f"{kind}_halfunit_allowance_usd100",limit)
        measure(f"{kind}_max_abs_gap_usd100",max(map(abs,r)))
        measure(f"{kind}_fails",sum(abs(v)>limit for v in r))
    for name, v, minimum in zip(["intermediate",*USES],nneg,minima):
        measure("negatives_"+name,v)
        measure("minimum_"+name+"_usd100",minimum)
    measure("missing_employment_areas",sum(row[7]=="" for row in account[1::3]))
    measure("missing_compensation_areas",sum(row[6]=="" for row in account[1::3]))
    measure("zero_output",len(zero_check))
    measure("zero_output_with_sales",sum(z+y>0 for _,z,y in zero_check))
    measure("zero_output_with_inputs",sum(x==0 and (v or t or z)!=0
            for x,v,t,z in zip(output,va,tax,cols)))
    measure("negative_value_added",sum(v<0 for v in va))
    measure("nonpositive_value_plus_tax_with_output",sum(v+t<=0 and x>0 for v,t,x in zip(va,tax,output)))
    measure("tiva_fails",sum(1-r[6] for r in agreements[1:]))
    measure("tiva_tax_adjusted_fails",sum(1-r[-1] for r in agreements[1:]))
    measure("tiva_checked",len(agreements)-1)
    measure("duplicated_workbook_numeric_IDs",len(duplicates))
    measure("min_us_c26_gfcf_usd100",min(row[areas.index("USA")] for row in invest))
    measure("negatives_c26_gfcf",sum(x<0 for row in invest for x in row))
    measure("negative_aggregate_pay",sum(r[6]!="" and r[6]<0 for r in account[1:]))
    measure("negative_aggregate_emp",sum(r[7]!="" and r[7]<0 for r in account[1:]))
    measure("aggregate_pay_gt_va",sum(r[6]!="" and 1000*r[6]>r[2] for r in account[1:]))
    measure("nonpositive_aggregate_out",sum(x<=0 for x in gross))
    measure("max_aggregate_intermediate_share",format(max(sum(z[n] for z in grouped)/x
                                                    for n,x in enumerate(gross) if x>0),".12f"))
    files[f"{year}/audit.csv"] = render(rows)
    return files


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--source",type=Path,default=ROOT/"build/source")
    p.add_argument("--year",type=int,choices=YEARS)
    opts=p.parse_args()
    for y in (opts.year,) if opts.year else YEARS:
        tables=compress(opts.source,y)
        print(tables[f"{y}/audit.csv"].decode(),flush=True)
        put(tables, ROOT/"data", opts.write)
