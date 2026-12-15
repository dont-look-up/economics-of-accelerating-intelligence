#!/bin/sh
set -eu
cd "$(dirname "$0")"
outdir=$(mktemp -d ./robots-latex.XXXXXXXX)
trap 'rm -rf "$outdir"' EXIT
for pass in 1 2
do
  pdflatex -file-line-error -halt-on-error -interaction=nonstopmode \
    -output-directory="$outdir" paper.tex >"$outdir/output" || {
    tail -n 45 "$outdir/output"
    exit 1
  }
done
if grep -E 'Overfull|undefined references|Citation .+ undefined|Missing character:' "$outdir/paper.log"
then
  exit 1
fi
grep 'Output written on' "$outdir/paper.log"
cp "$outdir/paper.pdf" paper.pdf
