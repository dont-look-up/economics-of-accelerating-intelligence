"""Optional independent verification against pinned original public inputs. No downloads."""
import argparse
import csv
import gzip
import hashlib
import re
import subprocess
from decimal import Decimal
from pathlib import Path

import weights as w

RAW = '13a5251b35e3cac6abfcfea7ddf42464a3585e9c0f788be55dff8c486edce98e'
PDF = 'd9397e9ae9cced6d589ea9616ea34a7ad5d80744bd6d00f728914ca3577a9209'
MS = '4a076d6aded6d8c9e60ddfff8a28476a72bb94e5293ae8feaa40c6bda06bd92a'
ALIASES = {'Democratic Republic Of The Congo': 'Congo (DRC)',
           'Slovak Republic': 'Slovakia', 'Turkey': 'Türkiye'}


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Mismatched SHA-256 for {path.name}')


def employment(path, mirror=None):
    """Use ILO's own codes. Compare every selected cell with the unmodified bulk file."""
    verify(path, RAW)
    levels, _, _, known, _ = w.inputs()
    src, last = {}, {}
    with gzip.open(path, 'rt', encoding='utf-8-sig', newline='') as f:
        for n, row in enumerate(csv.DictReader(f), 1):
            assert row['indicator'] == 'EMP_2EMP_SEX_ECO_NB'
            if (row['sex'], row['classif1']) != ('SEX_T', 'ECO_SECTOR_TOTAL'):
                continue
            code, year = row['ref_area'], int(row['time'])
            last[code] = max(last.get(code, 0), year)
            if year == 2024:
                count = Decimal(row['obs_value'])*1000
                assert code not in src and count == int(count) > 0
                assert row['obs_status'] == ''
                src[code] = int(count)
    assert (n, len(last), len(src)) == (986748, 270, 263)
    assert {k: src[k] for k in levels} == levels
    assert {k: v for k, v in src.items() if not k.startswith('X')} == known
    roster = set().union(*w.roster().values())
    assert roster-last.keys() == set('CAF CHA ERI ESH GNQ PRK VIR'.split())
    assert {k: last[k] for k in (roster & last.keys()) - src.keys()} == {
        'AFG': 2021, 'LBN': 2023, 'PSE': 2023, 'SDN': 2022,
        'SSD': 2014, 'SYR': 2012, 'UKR': 2021}
    if mirror:
        reextracted = w.extract(mirror)
        assert [dict(zip(reextracted[0], r)) for r in reextracted[1:]] == w.read(w.HERE/'levels.csv')
    print('ILOSTAT: 986,748 records, 263 selected totals, all 205 retained rows agree.')


def pdf_cells(path):
    """Read the four appendix pages using Ghostscript's text device."""
    verify(path, PDF)
    table = {}
    for page in range(13, 17):
        lines = subprocess.check_output([
            'gs', '-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=txtwrite',
            f'-dFirstPage={page}', f'-dLastPage={page}', '-sOutputFile=-', str(path.resolve())
        ], encoding='utf-8')
        for line in lines.splitlines():
            match = re.fullmatch(r'\s*(.*?)\s+([\d.]+)%\s+([\d.]+)%\s+([-\d.]+)\s*', line)
            if not match:
                continue
            label, a, b, d = match.groups()
            label = ALIASES.get(label, label)
            assert label not in table and Decimal(b)-Decimal(a) == Decimal(d)
            table[label] = (page, Decimal(a), Decimal(b))
    return table


def vendor(csv_file, pdf):
    verify(csv_file, MS)
    table = pdf_cells(pdf)
    _, _, groups, _, panel = w.inputs()
    labels = {panel[k]['label']: k for k in groups['labels']}
    assert len(table) == len(labels) == 147 and table.keys() == labels.keys()
    differences, seen = [], set()
    with csv_file.open(encoding='mac_roman', newline='') as f:
        for row in csv.DictReader(f):
            label = row['Economy']
            assert label not in seen
            seen.add(label)
            code = labels[label]
            page, x, y = table[label]
            a, b = [Decimal(row[t+' 2026 AI Diffusion'].removesuffix('%')) for t in ('Q1','Q2')]
            assert (a, b) == tuple(Decimal(panel[code][c]) for c in ('q1_26','q2_26'))
            assert b == y
            if a != x:
                differences.append(dict(code=code, pdf_page=str(page), csv_q1=f'{a:.1f}',
                                        pdf_q1=f'{x:.1f}', q2_both=f'{y:.1f}'))
    assert seen == labels.keys()
    assert sorted(differences, key=lambda r: r['code']) == sorted(
        w.read(w.HERE/'report_differences.csv', w.DIFF), key=lambda r: r['code'])
    print('Microsoft: 147 matched labels, 4 Q1 discrepancies, 0 Q2 discrepancies.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ilo', type=Path, help='ILOEST archive .csv.gz')
    parser.add_argument('--mirror', type=Path, help='Additional transformed employment.csv check')
    parser.add_argument('--microsoft', type=Path, nargs=2, metavar=('CSV','PDF'))
    args = parser.parse_args()
    if (args.mirror or not args.microsoft) and not args.ilo:
        parser.error('Use --ilo for employment or --microsoft CSV PDF for vendor checks.')
    if args.ilo:
        employment(args.ilo, args.mirror)
    if args.microsoft:
        vendor(*args.microsoft)
