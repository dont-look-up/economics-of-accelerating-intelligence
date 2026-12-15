#!/bin/sh
# Use a local copy of the v02 series preamble. No external requests or shell escapes.
set -eu
cd "$(dirname "$0")"
pre="${1:-}"
if [ -z "$pre" ]; then pre=../../../publications/v02; fi
if [ ! -f "$pre/preamble.tex" ]; then
    echo 'Supply the directory containing the v02 journal preamble.' >&2
    exit 2
fi
stage=build/print
target="$stage/studies/wp04-distribution/pensions"
mkdir -p "$target/results" "$stage/publications/v02"
cp "$pre/preamble.tex" "$stage/publications/v02/"
cp paper.tex "$target/"
cp results/exposure.csv "$target/results/"
python3 -B plot.py "$target/results/intervals.csv"
(
    cd "$target"
    for pass in 1 2 3; do
        pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode paper.tex > "compile-$pass.log" || {
            tail -n 40 "compile-$pass.log"
            exit 1
        }
    done
    if grep -E 'Overfull|undefined references|Rerun to get|multiply defined' paper.log; then exit 1; fi
    grep 'Output written' paper.log
)
cp "$target/paper.pdf" build/paper.pdf
