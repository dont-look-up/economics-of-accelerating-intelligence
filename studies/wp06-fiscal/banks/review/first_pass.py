"""Reconstruct frozen US outputs in scratch or verify against a fixed copy."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import capital
import checks_us
import outcomes
from tools_us import HERE, digest, inputs


def compute(root, dest):
    data = inputs(root)
    capital.run(dest, data)
    outcomes.run(dest, data)


def verify(root):
    for line in (HERE/"FIRST.sha256").read_text().splitlines():
        desired, name = line.split(maxsplit=1)
        assert digest(HERE/name) == desired, name
    with TemporaryDirectory() as q:
        scratch = Path(q)
        compute(root, scratch)
        expected = {f.name:digest(f) for f in (HERE/"first").glob("*.csv")}
        actual = {f.name:digest(f) for f in scratch.glob("*.csv")}
        assert actual == expected, [k for k in actual if actual[k] != expected.get(k)]
        print("Independent US replay passed",len(expected),"tables")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--chapter",type=Path,default=HERE.parent)
    parser.add_argument("--save",type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise ValueError("Enable assertions")
    checks_us.run()
    if args.save:
        args.save.mkdir(exist_ok=False)
        compute(args.chapter,args.save)
    else:
        verify(args.chapter)
