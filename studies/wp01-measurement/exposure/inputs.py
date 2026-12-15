"""Source pins, input guards and deterministic CSV helpers. Python 3.11+."""
from __future__ import annotations
import csv
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GFILES = {
    "data/frame.csv": "e60cccc0eb94eb3474beb565523802fea29b8558dd0bba16b99bda82918d4ad3",
    "data/europe.csv": "dca9c2cde0286b22ef8a223b6b3b8d17a60511c811c66e0c5f6f3ea56d859364",
    "imputation/flags.csv": "b3f60382910f137247e0e5aba9be3005e18d6d3315312ef49f8e311bfa7b0111",
}
M_REPO = "jagged-global-economy/jagged-global-economy.github.io"
M_REF = "260fe56ab61a0d445345890c2695360e52584e1b"
ILO_REPO = "pgmyrek/2025_GenAI_scores_ISCO08"
ILO_REF = "ce5fc25c2a0db2757c5bfa797c4cfc8b408431ea"
BOOK = "Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx"
FILES = {
    BOOK: "c1940b87e7293b1eb95b530b6d3da7cd806b61d217c4bff1e69372b2cff5c90a",
    "manifest.csv": "9d90248717bcde31a72c62e67be398a244562c6dd34e4e653c3e2825cba687f8",
    "data/core/isco2_exposure_scores.csv": "e3df98149d53ff6659f40e1b47f66c62f4420022768d3c3501378471a0d06736",
    "data/core/nation_exposure_enriched.csv": "b6370b8ac5c37f0ec0bd759a55ffff6971864728642c83faeeedd7600e8bb2b8",
    "data/core/nation_exposure_by_sex.csv": "9cc8b0c370552cd941ec6151955b96acdbf9e319d47b4142c688765f9e1f2b19",
    "data/mechanisms/occupation_contributions.csv": "8cd96d78900f54e6eae25f3ee2a090e5c97282c61dd44ff2c14633680c7051e8",
    "data/mechanisms/wage_weighted_exposure.csv": "b8efefd94c3153d713110e6a8c4be27afe8a3abee0ddecef67c670ec3449ac32",
    "data/validation/microsoft_ai_diffusion_country_adoption.csv": "184b89c241aceb08b35b7b335fdda9e5562ecfc242dd5b189e2348d9377f5b2d",
    "data/validation/observed_outcomes_vs_exposure_stats.csv": "2d26d8c5c84332f94b2087e1774ef46fdd10097d3bd23e28bc008e6c3d62805a",
}

def check(condition, message):
    if not condition:
        raise ValueError(message)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(path, expected):
    check(digest(path) == expected, f"SHA-256 mismatch for {path}")

def world_folder(gdir=None):
    p = Path(gdir) if gdir else ROOT.parent / "global"
    for f, h in GFILES.items():
        verify(p / f, h)
    return p

def read(p):
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def indexed(rows, key="code"):
    d = {}
    for row in rows:
        k = row[key]
        check(k and k not in d, f"missing or duplicate {key} {k!r}")
        d[k] = row
    return d

def clean(v):
    if v is None:
        return ""
    if isinstance(v, float):
        check(math.isfinite(v), "non-finite value")
        return format(v, ".12g")
    if isinstance(v, bool):
        return int(v)
    return v

def write(p, rows):
    rows = list(rows)
    check(len(rows) > 0, f"empty file {p}")
    with p.open("w", encoding="utf-8", newline="") as f:
        fields = list(rows[0])
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            check(set(r) == set(fields), f"row schema mismatch {p}")
            w.writerow({k:clean(r[k]) for k in fields})

PINS = {
    "design.md": "6b85bf1569a1faed70ba6e0a77e12641f9bdf9c5697e28ba94d82987d48b5929",
    "data/lac.csv": "30e018cb907da4e772978f9d36ebfdf24bf745ee6f470a5395b7cd2b47f60f3e",
    "data/wp121.csv": "89467350c601e6a2995f3628f6c72d4f603bb191df2821bde79af7577e6c1754",
    "data/occupation.csv": "3a08655d3351c356a9b655348454a6f88ee058b5de6a37dd9fd1c5321ad38391",
    "data/exposure.csv": "325f52e9dea1e7fbfbd4247af0c731f0ab89d91c6a0f369ce71d17a477f61b76",
    "data/weights.csv": "b827b0060d302a8f9e889553004c26027765aee33ba14172953448f8c38cf93a",
}

PINS.update({
    "work-design.md": "c90eb6263ca864335541ded6111c3629da50f68e8cb4340be5e87b6fcd07d54b",
    "data/work.csv": "6caf09f959847ce5866b35e2ed54cd3014c6fd557cd1e9334938f83493fb7f0d",
})
