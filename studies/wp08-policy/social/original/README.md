# WP08-S | Offline replication

Read paper.tex and DE.md alongside evidence.md. The design was frozen before local calculations and after source inspection. Its SHA-256 is b705f71fbd7c260906c1cbcdbf0af6449e6d9a527def6b0d12e7d1938f7f0436. Equal missing means and the substitution of intended sample counts are exploratory. Search decisions are in search.tsv.

Run from this directory with ordinary CPython 3.10+ and assertions enabled. No packages, internet or confidential records required.

    shasum -a 256 -c SHA256SUMS
    python3 -B audit.py

The second command recomputes and compares selection.csv (three Finnish outcomes) and covariance.csv (four Bangladesh estimates) byte for byte. It checks response shares, total counts, extreme imputation corners, tipping identities, covariance algebra and leading contrasts. To regenerate both CSVs after editing the inputs run python3 -B audit.py --write in a copy. Preserve the row order and coding specified in evidence.md. Source hand-transcription and quoted tests require manual checking against the original tables. Standard errors for Finland assume all interviewed persons answered that item, independent observations and no weights. In covariance.csv a rho_cut greater than one is unattainable, a value below minus one means the diagnostic holds across feasible correlations. Marginal SEs are held at their displayed precision. Calculations do not reproduce the original regressions.

Optional PDF build with a TeX installation including microtype and booktabs, run twice after creating the build directory.

    mkdir -p build
    pdflatex -halt-on-error -output-directory=build paper.tex
    pdflatex -halt-on-error -output-directory=build paper.tex
