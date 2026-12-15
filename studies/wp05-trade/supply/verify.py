"""T5. Check hashes, regenerate numerical work, replay review and optionally build PDF."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def check(path, base=ROOT):
    names = set()
    for line in (ROOT/path).read_text(encoding="utf8").splitlines():
        h, f = line.split("  ", 1)
        if f in names or ".." in Path(f).parts or Path(f).is_absolute():
            raise ValueError(f"Invalid manifest path: {f}")
        actual = sha256((base/f).read_bytes()).hexdigest()
        if actual != h:
            raise ValueError(f"Hash mismatch for {f} in {path}")
        names.add(f)
    if not names:
        raise ValueError("empty manifest")
    print(f"{len(names)} hashes verified in {path}", flush=True)
    return {str((base/f).relative_to(ROOT)) for f in names}


def replay(script, saved):
    out = subprocess.run([sys.executable, "-B", script], cwd=ROOT, check=True,
                         stdout=subprocess.PIPE)
    if out.stdout != (ROOT/saved).read_bytes():
        raise ValueError(f"Cannot reproduce {saved} from {script}")
    print(f"Reproduced {saved}", flush=True)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--paper", action="store_true", help="also run two passes of pdfLaTeX")
    paper = p.parse_args().paper
    if not __debug__:
        raise ValueError("Do not run under Python optimization")
    complete = check("SHA256SUMS")
    required = {"paper.tex", "build-paper.sh", "verify.py", "exhibits.py", "test_extensions.py",
                "tests.py", "claims.csv", "schema.csv", "summary_de.md", "dictionary.md",
                "response.md", "sources.md", "README.md", "cash.py", "supply.py",
                "loss.py", "financing.py", "precision.py", "queries.csv", "hits.csv", "screen.csv"}
    for kind in ("DESIGN", "DATA", "CASH", "RUN", "LOSS", "FINANCING", "PRECISION"):
        name = kind+".sha256"
        required.add(name)
        required.update(check(name))
    for kind in ("SCOPE", "BLIND", "POST", "FOLLOWUP", "inputs"):
        name = "review/"+kind+".sha256"
        required.add(name)
        required.update(check(name, ROOT if kind == "inputs" else ROOT/"review"))
    for d in ("data", "tables", "review", "results"):
        required.update(str(path.relative_to(ROOT)) for path in (ROOT/d).iterdir()
                        if path.is_file() and not path.name.startswith("."))
    if required - complete:
        raise ValueError(f"Missing from main manifest: {required-complete}")
    replay("review/independent.py", "review/first.txt")
    replay("review/compare.py", "review/compared.txt")
    subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", "tests", "test_extensions"],
                   cwd=ROOT, check=True)
    if paper:
        subprocess.run(["sh", "build-paper.sh"], cwd=ROOT, check=True)
        pdf = (ROOT/"build/paper.pdf").read_bytes()
        if not pdf.startswith(b"%PDF-") or len(pdf) > 475000:
            raise ValueError("Invalid or unexpectedly large PDF")
        print(f"{sha256(pdf).hexdigest()}  build/paper.pdf", flush=True)


if __name__ == "__main__":
    main()
