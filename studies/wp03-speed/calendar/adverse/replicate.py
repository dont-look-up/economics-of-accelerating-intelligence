"""Full sign verification without rewriting any tables in the checkout."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
import sys
import calendar_check
import produce

ROOT=Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise ValueError('Enable assertions')
    with TemporaryDirectory() as temp:
        z=Path(temp)
        produce.output(z)
        calendar_check.outputs(z)
        assert sorted(q.name for q in z.glob('*.csv')) == sorted(q.name for q in ROOT.glob('*.csv'))
        for f in sorted(z.glob('*.csv')):
            if f.read_bytes() != (ROOT/f.name).read_bytes():
                raise ValueError('output drift '+f.name)
            print('Matched', f.name, flush=True)
    run([sys.executable,'-B','-m','unittest','-v','test_controls'],cwd=ROOT,check=True)


if __name__=='__main__':
    main()
