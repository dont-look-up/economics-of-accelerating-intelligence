#!/bin/sh
# Rebuild the checked-in display inputs. Run the numerical replay separately.
set -eu
cd "$(dirname "$0")"
test -f ../../../publications/v02/preamble.tex || {
  echo "The series preamble is missing from this checkout." >&2
  exit 1
}
mkdir -p build
for pass in 1 2
do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex >"build/latex$pass.txt" || {
    tail -35 "build/latex$pass.txt" >&2
    exit 1
  }
done
if grep -E 'Overfull|Missing character|undefined references|multiply-defined|LaTeX Warning|Package .* Warning' build/paper.log
then
  echo "Typesetting diagnostics need review" >&2
  exit 1
fi
wc -c build/paper.pdf
