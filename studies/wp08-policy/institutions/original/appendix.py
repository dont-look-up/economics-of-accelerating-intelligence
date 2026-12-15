"""Render compact policy and reference tables from the two CSV registers."""
import argparse
from audit import HERE, read_csv, verify_records


def tex(s):
    tr = {"%": r"\%", "&": r"\&", "_": r"\_", "#": r"\#", "$": r"\$",
          "–": "--", "’": "'", "−": r"$-$", "§": r"\S{}"}
    return "".join(tr.get(c, c) for c in s)


def sources(row):
    return " ".join(r"\src{%s}" % k for k in row["source_ids"].split())


def output():
    verify_records()
    m = read_csv("matrix.csv")
    e = read_csv("evidence.csv")
    lines = [r"% Generated from matrix.csv and evidence.csv by appendix.py."]
    fields = [("Mechanism", "useful_when"), ("Reach", "eligibility_and_exclusions"),
              ("Finance", "funding_and_incidence"), ("Lead time", "lead_time_assumption"),
              ("Administration", "administration"), ("Evidence", "evidence_summary"),
              ("Main risk", "harm_or_evasion"), ("Test", "empirical_discriminator"),
              ("Across borders", "cross_border_spillover")]
    for idx,row in enumerate(m):
        if idx % 3 == 0:
            lines += [r"\topic{APPENDIX A \quad / \quad DECISION TABLE \quad %s OF 6}{%s}" %
                      (idx//3+1,["Hours and skills","Subsidies and guaranteed work",
                       "Income and services","Ownership and economic rents",
                       "Taxes, competition and infrastructure",
                       "Cooperation and temporary limits"][idx//3]),
                      r"{\small Timing and eligibility are design assumptions. Evidence refers to the specific settings cited.}\par"]
        lines += [r"\smallskip\sign{%s \enspace %s} \hfill %s\par\nobreak" %
                  (row["instrument_id"],tex(row["instrument"]),sources(row)),
                  r"{\fontsize{9.5}{11.3}\selectfont\renewcommand{\arraystretch}{1.03}",
                  r"\begin{tabularx}{\linewidth}{@{}L{25mm}X@{}}\toprule"]
        for key,col in fields:
            lines.append(r"\textbf{%s} & %s\\" % (key,tex(row[col])))
        lines.append(r"\bottomrule\end{tabularx}}\par")
    for idx,row in enumerate(e):
        if idx % 8 == 0:
            lines += [r"\topic{APPENDIX B \quad / \quad EVIDENCE REGISTER \quad %s OF 4}{Source and version notes}" % (idx//8+1),
                      r"{\small Titles link to sources. Full access records and selected funding disclosures are in \texttt{evidence.csv}. Multiple versions of a study count once.}\par"]
        lines += [r"\medskip\hypertarget{src-%s}{\sign{%s}} \textbf{%s}. \href{%s}{%s}%s\par\nobreak" %
                  (row["source_id"],row["source_id"],tex(row["authors"]),row["url"],tex(row["short_title"]), "" if row["short_title"].endswith("?") else "."),
                  r"{\small %s. \textit{%s}. %s. %s.\par}" %
                  tuple(tex(row[k]) for k in ("version","read_level","locator_and_coverage","version_or_limit"))]
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    result=output()
    path=HERE / "appendix.tex"
    if args.write:
        path.write_text(result,encoding="utf-8")
    if path.read_text(encoding="utf-8") != result:
        raise SystemExit("appendix.tex differs from data")
    print("PASS appendix generated from both registers")
