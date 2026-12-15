#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
python3 -B exhibits.py
if [ ! -r ../../../publications/v02/preamble.tex ]; then
    if [ -r ../../economics-of-accelerating-intelligence/publications/v02/preamble.tex ]; then
        SELECTIVE_PREAMBLE_DIR=../../economics-of-accelerating-intelligence/publications/v02
    fi
    export TEXINPUTS="${SELECTIVE_PREAMBLE_DIR:-.}:${TEXINPUTS:-}"
fi
for pass in 1 2; do
    pdflatex -halt-on-error -file-line-error -interaction=nonstopmode -output-directory=build paper.tex > build/compiler.log || {
        tail -n 45 build/compiler.log
        exit 1
    }
done
if grep -E 'Overfull|undefined references|Rerun to get|Missing character' build/paper.log; then exit 1; fi
grep 'Output written' build/paper.log
if [ "$(wc -c < build/paper.pdf)" -ge 475000 ]; then echo "PDF too large" >&2; exit 1; fi
