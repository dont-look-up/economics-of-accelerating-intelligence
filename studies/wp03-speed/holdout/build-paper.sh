#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
python3 -B render.py
if [ ! -r ../../../publications/v02/preamble.tex ]; then
  : "${H1_PREAMBLE_DIR:?Set H1_PREAMBLE_DIR to the local series preamble directory}"
  export TEXINPUTS="${H1_PREAMBLE_DIR}:${TEXINPUTS:-}"
fi
for pass in 1 2; do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex > build/compiler.log || {
    tail -n 55 build/compiler.log
    exit 1
  }
done
if grep -E 'Overfull|undefined references|Rerun to get' build/paper.log; then exit 1; fi
grep 'Output written' build/paper.log
