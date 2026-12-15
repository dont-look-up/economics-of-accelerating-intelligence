#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
python3 -B exhibits.py
for i in 1 2; do
    pdflatex -no-shell-escape -file-line-error -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex >build/compiler.log || {
        tail -n 30 build/compiler.log
        exit 1
    }
done
if grep -E 'Overfull|undefined references|multiply defined|Missing character|Rerun to get' build/paper.log; then exit 1; fi
grep 'Output written' build/paper.log
