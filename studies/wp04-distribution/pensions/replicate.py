#!/usr/bin/env python3
"""Regenerate the WP04-P ledger in memory. No packages or network required."""
import argparse
from common import ROOT, Reports, verify
import calendar_checks
import denominators
import editorial
import entitlements
import exposure
import fragility
import joint
import placement
import requests_uf
import reserve


def main(write):
    locks = sorted(ROOT.glob('*.sha256'))
    for name in locks:
        if not write or name.stem not in {'FIRST', 'JOINT'}:
            verify(name)
    placement.self_test()
    joint.self_test()
    fragility.self_test()
    entitlements.self_test()
    tables = Reports()
    snapshots = exposure.all_funds(tables)
    reserve.run(snapshots, tables)
    requests_uf.run(tables)
    denominators.run(tables)
    joint.run(snapshots, tables)
    fragility.run(snapshots, tables)
    calendar_checks.run(snapshots, tables)
    entitlements.run(snapshots, tables)
    tables.emit(save=write)
    editorial.run()
    for name in locks:
        verify(name)
    if (ROOT / 'SHA256SUMS').exists():
        verify('SHA256SUMS')
    print(f'Passed {len(locks)} design, input and calculation manifests. '
          'See README for the two independent replays.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true',
                        help='Replace all results CSVs and compare sealed outputs.')
    main(parser.parse_args().write)
