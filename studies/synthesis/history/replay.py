"""Offline replay of all numerical and graphical outputs."""
from pathlib import Path
import accounting,durations,windows,sensitivity,bounds,thresholds,arithmetic,services,coverage_report,graphics

def replay(data,dest):
    dest.mkdir(parents=True,exist_ok=True)
    panel=durations.Panel(data)
    events,pairs=durations.run(panel,dest)
    win=windows.run(panel,dest)
    hs,flags=sensitivity.run(panel,data,dest)
    bounds.run(panel,hs,flags,dest)
    thresholds.run(panel,hs,dest)
    arithmetic.run(data,dest)
    services.run(data,dest)
    accounting.run(data,dest)
    coverage_report.run(panel,events,win,hs,dest)
    graphics.run(panel,data,dest)

if __name__=='__main__':
    from sys import argv
    replay(Path(argv[1]),Path(argv[2]))
