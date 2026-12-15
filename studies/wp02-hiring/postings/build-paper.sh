#!/bin/sh
set -eu
mkdir -p build
python3 -B -m unittest exhibits
for pass in 1 2; do
    pdflatex -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build paper.tex > build/report.log || {
        tail -30 build/report.log
        exit 1
    }
done
if grep -E 'Overfull|undefined references|Rerun to get|Missing character' build/paper.log; then exit 1; fi
grep 'Output written' build/paper.log
