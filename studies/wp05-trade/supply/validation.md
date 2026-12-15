# T5 · Local verification record

15 December 2026 UTC. This is a deterministic, exploratory companion at `studies/wp05-trade/supply`. No random seed, licensed numerical package or remote service is needed for the calculation. The independent review uses the same transcriptions.

## Clean build and resource measurements

At 04:09:12–04:09:15 UTC an empty directory was populated with the files listed in the package manifest, that manifest and the shared series preamble in its repository position. No prior PDF or TeX auxiliary file was copied. The measured command was `python3 -B verify.py --paper` with no preamble override. The final package was rechecked in a second stage after this record was written.

* The test system used macOS 15.7.4 arm64, CPython 3.14.1, pdfTeX 1.40.24 from TeX Live 2022 and Ghostscript 9.55.0. Child resource counters and a monotonic clock recorded 2.864 seconds elapsed, 2.520 seconds user CPU, 0.252 seconds system CPU and 60,981,248 bytes peak child resident set. This is one observed local run.
* The shared preamble's SHA-256 was `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. It is provided by the series repository.
* [Verification](verify.py) checked 85 files in [SHA256SUMS](SHA256SUMS), seven earlier study manifests and five review manifests. The aggregate manifest omits itself and the build folder. The PDF is reproducible locally and may differ in bytes with another TeX package set.
* The direct and staged PDFs matched exactly. Each had 12 pages and 322,030 bytes, SHA-256 `8ce79c631615d0a5b6474c699ed6be8daa3a16439b6d899e51bd1d10002a3667`. All pages were rendered and visually inspected. A trial revision of section 9 ran over by several lines. Tightening the prose restored the intended layout. The final TeX log contained no overflow, underflow or unresolved reference warnings.
* After removing the entire results and tables directories from a disposable copy, running all six producers with `--write` recreated their contents and restored a passing manifest. This supplements the in-memory recalculation in the default test command.

## Checks and limits

|Test|Result and remaining scope|
|---|---|
|Blind reconstruction|[Scope](review/scope.md), [sealed outputs](review/BLIND.sha256), [comparison](review/compared.txt). Both programs reproduce their saved output byte for byte. Shared inputs and model family limit independence.|
|Original and amended calculations|45 tests in [tests.py](tests.py) and [extension tests](test_extensions.py). Reproduced 20 CSV files with 418 numerical rows, eight tables and chart data. The [machine-readable index](schema.csv) covers 287 fields across 28 extract and result files.|
|Precision|Input and accounting operations use rational arithmetic. Upper and lower loss witnesses agree with the independent reconstruction within 10⁻⁸ NT$ million. The interior square root is enclosed in a rational interval of width 10⁻¹⁵, with objective gap below 10⁻⁹ before formatting.|
|Failed equalities|Fourteen out of 28 primary diagnostics exceed their independent rounding tolerance. Four of 13 subsequent funding comparisons also fail. These include earlier principal draws affected by repayment. They are retained as scope or reconciliation findings. The [failure log](response.md) gives the discarded constant-loss construction and its retained test.|
|Further sensitivity|Checks cover both reporting calendars, a common unknown ownership percentage, all 192 initial decision cases, all 12 growth frontiers and six thresholds. The subsequent funding test checks all indivisible assignments and the divisible bound. A small integer population and all rounding corners are verified independently of the direct formula.|
|Source risk|[Search record](sources.md) identifies provider versions and gaps. Source bytes were not archived. A successful checksum does not validate original data capture. Funding, finer reporting and the US grouping were post-review additions. No separate economic or legal audit.|
|Causal inference|No estimated supply elasticity, firm counterfactual, population inference, forecast or distribution to final residents. The public accounts cannot identify these quantities.|

## Deliberate failure checks

A disposable staged copy was changed one file at a time. Reversing the 2024 signed elimination, perturbing the financing lower bound and the fine-precision threshold by 10⁻⁸, and changing one generated table cell were each detected by the package hash and the relevant producer. A change to the German 48.94-point figure and a separate change to the manuscript's 542.871 funding amount failed the language-specific checks as well as the hash. Perturbing a percentage in the saved reviewer comparison failed the independent replay. Restoring the original bytes returned all 45 tests to passing.

Numerical tables and selected textual callouts are checked mechanically. Other prose, interpretation and citations require human review. The local record precedes publication and does not certify a remote commit, outside timestamp or external sign-off.
