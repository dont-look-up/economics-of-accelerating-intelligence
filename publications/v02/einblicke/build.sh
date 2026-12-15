#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
python3 -B zahlen.py
for i in 1 2
do
    pdflatex -halt-on-error -interaction=nonstopmode -file-line-error -output-directory=build bericht.tex >build/log.txt || { tail -30 build/log.txt; exit 1; }
done
grep -F 'Output written on build/bericht.pdf (10 pages,' build/bericht.log
if grep -E 'Missing character|undefined references|Overfull .vbox|^! ' build/bericht.log; then exit 1; fi
cp build/bericht.pdf build/KI-und-Arbeit-Zwischenstand.pdf
