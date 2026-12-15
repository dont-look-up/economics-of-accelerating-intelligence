#!/bin/sh
# Run from the chapter or give the series publications/v02 directory as $1.
set -eu
cd "$(dirname "$0")"
pre="${1:-}"
if [ -z "$pre" ]; then pre=../../../publications/v02; fi
if [ ! -f "$pre/preamble.tex" ]; then
    echo 'Supply the directory containing the v02 journal preamble.' >&2
    exit 2
fi
stage=build/print
target="$stage/studies/wp08-policy/institutions"
mkdir -p "$target/original" "$target/figures" "$stage/publications/v02"
cp "$pre/preamble.tex" "$stage/publications/v02/"
cp paper.tex "$target/"
cp original/appendix.tex original/frontier.tex "$target/original/"
cp figures/*.csv "$target/figures/"
(
    cd "$target"
    for pass in 1 2; do
        pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode paper.tex > "compile-$pass.log" || {
            tail -n 40 "compile-$pass.log"
            exit 1
        }
    done
    if grep -E 'Overfull|undefined references|Rerun to get' paper.log; then exit 1; fi
    grep 'Output written' paper.log
)
cp "$target/paper.pdf" build/paper.pdf
