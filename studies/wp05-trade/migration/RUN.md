# WP05 / T4 · Local verification

15 December 2026 UTC. The instructions and command sequence are in [README.md](README.md). Use Python's standard library. The local versions were Python 3.14.1 and pdfTeX 1.40.24 from TeX Live 2022. The analysis uses no random numbers, optimization tolerances, proprietary estimators or network access. The initial floating-point identities use absolute tolerance 1e-9 before rounding. The two published ratios allow 0.000051 for printing the means and reported estimates. The independent LP uses exact rational arithmetic.

A clean source directory at studies/wp05-trade/migration/ contained only inputs, code, documentation and checksums, with the shared preamble at publications/v02/preamble.tex. The run rebuilt all ten original tables (74 rows) and nine supplemental tables (130 rows including the chart subset). All output digests matched. The independent optimizer and its verification-only replay agreed on 80 rational certificates. Twelve tests passed. No external microdata or raw source downloads were used in this arithmetic replay. See [review.md](review.md) for the failed first LP formulation and correction.

Two fresh pdfLaTeX passes produced eight pages, six tables and two data-driven figures. Layout review covered all rendered pages, including a corrected spill of the accounting note onto a separate page. No remaining overfull boxes or unresolved references appeared in the final log. The staged PDF matched the local manuscript byte for byte. These hashes identify the exact local build. Typography or bytes can change across TeX installations.

| Artifact | SHA-256 |
| --- | --- |
| Common preamble | 5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3 |
| Compiled paper | 2061982e34d0fdbdbd4e62201b8059923bf4985d9bc5bf1fcdaaddfa60b2d15c |

SHA256SUMS covers files in this chapter and both tables directories. It excludes itself, the generated build directory, common preamble and source websites. Reproduction here means agreement on the preserved extractions and calculations. The register lists document versions and locators. No hashes of remote documents, external registration, public commit, independent human review or live source preservation are certified by this local record.
