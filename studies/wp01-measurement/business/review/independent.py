"""WP01-B independent reconstruction. Python 3.10+.

Default invocation from chapter: python3 -B review/independent.py
Optional first argument is the chapter directory, optional second argument
writes the results into an empty directory instead of comparing bytes.
"""
from pathlib import Path
import sys
import cn
import br
import us
import response
import canada
from checks import HERE, check_inputs, compare


def results(root):
    check_inputs(HERE,"ASSIGNMENT.sha256")
    check_inputs(HERE,"SCOPE.sha256")
    check_inputs(root,"BASE.sha256")
    out={}
    for m in (cn,br,us,response,canada):
        m.calculate(root/"data",out)
    return out


def main():
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    tables=results(root)
    if len(sys.argv)>2:
        dst=Path(sys.argv[2])
        dst.mkdir(parents=True,exist_ok=True)
        for name,data in tables.items():
            with (dst/name).open("xb") as f:
                f.write(data)
    else:
        compare(tables,HERE/"first")
    print(f"{len(tables)} independent WP01-B tables {'created' if len(sys.argv)>2 else 'matched'}")


if __name__=="__main__":
    main()
