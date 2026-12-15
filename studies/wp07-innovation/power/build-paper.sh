#!/bin/sh
# Run from studies/wp07-innovation/power within the series checkout.
set -eu
cd "$(dirname "$0")"
test -f ../../../publications/v02/preamble.tex || {
  echo "Missing series preamble. Run within the checkout." >&2
  exit 1
}
mkdir -p build
python3 -B replicate.py
for pass in 1 2
do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex > "build/latex$pass.txt" || {
    tail -35 "build/latex$pass.txt" >&2
    exit 1
  }
done
if grep -E 'Overfull|Missing character|undefined references|multiply-defined|LaTeX Warning|Package .* Warning' build/paper.log
then
  echo "Typesetting diagnostics require review" >&2
  exit 1
fi
wc -c build/paper.pdf
