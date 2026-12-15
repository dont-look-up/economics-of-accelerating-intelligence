"""Regenerate the numerical tables to a directory chosen by the caller."""
import argparse
from pathlib import Path
from common import Tables
import panels
import applications
import incidence
import timing
import months
import cycle
import routing
import geography
import comparisons
import transfer
import graphics
import fieldwork


def reconstruct():
    result = Tables()
    panels.reconstruct(result)
    applications.reconstruct(result)
    incidence.united_states(result)
    incidence.canada(result)
    timing.reconstruct(result)
    months.reconstruct(result)
    cycle.reconstruct(result)
    routing.reconstruct(result)
    geography.reconstruct(result)
    comparisons.reconstruct(result)
    transfer.reconstruct(result)
    fieldwork.reconstruct(result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    result = reconstruct()
    result.write(args.directory)
    graphics.write(result,args.directory)
    print(f"{sum(map(len, result.values.values()))} rows across {len(result.fields)} tables.")
