#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
if [ ! -r ../../../publications/v02/preamble.tex ]; then
  : "${SYN_G_PREAMBLE_DIR:?Set SYN_G_PREAMBLE_DIR to the folder containing the series preamble.tex}"
  export TEXINPUTS="${SYN_G_PREAMBLE_DIR}:${TEXINPUTS:-}"
fi
for pass in 1 2; do
  pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex > build/compiler.log || {
    tail -n 45 build/compiler.log
    exit 1
  }
done
if grep -E 'Overfull|undefined references|Rerun to get' build/paper.log; then exit 1; fi
grep 'Output written' build/paper.log
