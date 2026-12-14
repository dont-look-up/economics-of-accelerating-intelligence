"""Exploratory published-statistic analysis. Run from this directory."""
import csv
from math import erfc, sqrt
from statistics import NormalDist
from pathlib import Path

Z = NormalDist().inv_cdf(.975)
Z_FAMILY = NormalDist().inv_cdf(1 - .025/36)


def read():
    with open("data/coefficients.csv") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for row in rows:
        key = (row["outcome"], int(row["column"]))
        b, s = float(row["beta"]), float(row["se"])
        if key in out or not s > 0:
            raise ValueError(row)
        out[key] = (b, s)
    return out


def bounds(first, second):
    b1, s1 = first
    b2, s2 = second
    d = b1 - b2
    low, high = abs(s1-s2), s1+s2
    rho = (s1**2+s2**2-(d/Z)**2)/(2*s1*s2)
    return d, low, high, d-Z*high, d+Z*high, rho


def save(name, header, rows):
    path = Path("results") / name
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        for row in rows:
            w.writerow([f"{v:.8f}" if isinstance(v, float) else v for v in row])


def main():
    data = read()
    rows = []
    for (outcome, col), (b, s) in data.items():
        if outcome == "highly_complex":
            continue
        p = erfc(abs(b/s)/sqrt(2))
        rows.append((outcome, col, b, s, b-Z*s, b+Z*s, p,
                     b-Z_FAMILY*s, b+Z_FAMILY*s, min(1., p*36)))
    save("intervals.csv", "outcome column beta se lower95 upper95 p_normal "
         "bonf_lower95 bonf_upper95 bonf_p", rows)
    pairs = [(k, 9, k, 1) for k in ("overall", "unskilled", "qualified", "highly_qualified")]
    pairs += [("highly_qualified", 9, "unskilled", 9),
              ("highly_complex", 9, "highly_qualified", 9)]
    save("contrasts.csv", "a col_a b col_b diff se_min se_max widest_lo95 widest_hi95 rho_cutoff",
         [(a, i, b, j, *bounds(data[a, i], data[b, j])) for a, i, b, j in pairs])


if __name__ == "__main__":
    main()
