"""Verify WP05-I. Only fetch.py --download accesses the network."""
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser
import subprocess
import sys

HERE=Path(__file__).resolve().parent
PHASES=("COVERAGE","DESIGN","DATA","EXTENSIONS","EXTERNAL","INPUT","DIAGNOSTICS",
        "INITIALDETAIL","RETENTION","WITNESS","MIX")
REVIEW=("SCOPE","BLIND","REVIEW")
MAX_BYTES=470000


def files(directory=HERE):
    for p in directory.iterdir():
        if p.name in ("__pycache__","build") or p.name.startswith("."):
            continue
        if p.is_symlink():
            raise ValueError(f"Refusing symlink {p}")
        if p.is_dir():
            yield from files(p)
        elif p.is_file() and p.name!="SHA256SUMS":
            yield p.relative_to(HERE).as_posix()


def check(path,base=HERE):
    names=set()
    for line in (base/path).read_text(encoding="utf8").splitlines():
        digest,f=line.split("  ",1)
        p=base/f
        if f in names or ".." in Path(f).parts or Path(f).is_absolute() or p.is_symlink():
            raise ValueError(f"Invalid path {f}")
        if p.stat().st_size>MAX_BYTES:
            raise ValueError(f"Unexpected file size in {p}")
        if sha256(p.read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Hash mismatch for {f} in {path}")
        names.add(f)
    if not names:
        raise ValueError(f"Empty manifest {path}")
    return names


def run(name,*args):
    subprocess.run([sys.executable,"-B",name+".py",*args],check=True,cwd=HERE)


def review(name,output,*args):
    folder=HERE/"review"
    got=subprocess.check_output([sys.executable,"-B",name+".py","..",*args],cwd=folder)
    if got!=(folder/output).read_bytes():
        raise ValueError(f"Review transcript mismatch in {output}")
    print(f"Matched review/{output}",flush=True)


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--paper",action="store_true",help="also build the manuscript with pdfLaTeX")
    ap.add_argument("--source",type=Path,help="also verify raw sources and solve detailed accounts")
    opts=ap.parse_args()
    if not __debug__:
        raise ValueError("Run without Python optimization")
    names=set(files())
    manifest=check("SHA256SUMS")
    if names!=manifest:
        raise ValueError(f"Files outside manifest or missing {names^manifest}")
    for title in PHASES:
        check(title+".sha256")
    for title in REVIEW:
        check(title+".sha256",HERE/"review")
    print(f"{len(names)} hashed files. All phase and review manifests OK.",flush=True)
    for task in ("catalog","experiment","allocation","rivals","retained","witness","mix","exhibits"):
        run(task)
    run("tests")
    run("comparison","--replay")
    review("retention","retention.txt")
    if opts.source:
        source=str(opts.source.resolve())
        # Detailed rebuild also verifies all source hashes, confirms the
        # group extracts and compiles the kernel in a temporary directory.
        run("detailed","--source",source)
        run("witness","--source",source)
        review("physical","audit.txt",source)
    if opts.paper:
        subprocess.run(["sh","build-paper.sh"],check=True,cwd=HERE)
        pdf=(HERE/"build/paper.pdf").read_bytes()
        if not pdf.startswith(b"%PDF-") or len(pdf)>MAX_BYTES:
            raise ValueError("Invalid or unexpectedly large PDF")
        print(f"{sha256(pdf).hexdigest()}  build/paper.pdf")
    print("WP05-I verified")


if __name__=="__main__":
    main()
