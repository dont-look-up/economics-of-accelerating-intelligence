# T3 · Local verification record

15 December 2026 UTC. This record concerns the exploratory companion in `studies/wp05-trade/network`. The computation is deterministic, using local transcriptions, rational arithmetic for the trade calculations and no random seed. It fits in a single process at a time apart from short-lived helper processes.

## Measured clean run

At 02:42:51–02:42:55 UTC a new directory was populated with the files named by the local manifest, the manifest itself and the v02 preamble in its repository-relative position. No existing PDF, TeX auxiliary file, installed research module or cached numerical result outside those files was used. The script verified the archived outputs before recomputing them in new temporary directories. A separate in-place regeneration inside the staging copy also reproduced all distributed numbers.

* Environment was Darwin arm64, CPython 3.14.1, pdfTeX 1.40.24 from TeX Live 2022 and Ghostscript 9.55.0. Python uses only its standard library. The measured command was `python3 -B verify.py --paper` without `T3_PREAMBLE_DIR`.
* Wall time was 3.884 seconds, with 3.500 seconds user CPU, 0.313 seconds system CPU and 61,177,856 bytes maximum reported child-process resident set. These are local measurements using Python's monotonic clock and child resource counters, without a performance guarantee.
* The [active manifest](SHA256SUMS) identifies source, design, input, output, documentation, review and test files. It excludes itself and the build directory. This record was added after the timed run. The final staged check uses the same command with this record included in the manifest.
* Shared preamble SHA-256 was `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`.
* Inspected `build/paper.pdf` had 11 pages, 330,977 bytes and SHA-256 `0c2dd19f4f37863bef6c3f278a1d6ce62c12a9dc47e5bf46008880af58c0c783`. The direct and staged build matched byte for byte. Both used two passes. No overflow or unresolved-reference warnings appeared. All pages were rendered and inspected. Both sets of rasters matched. Other toolchains may produce different PDF bytes.
* Integration occurred before repository publication. No commit hash, tag, human sign-off or external timestamp was available for this local run. The [original file list](reviewed/SHA256SUMS.txt), [review target hashes](review/target-fingerprints.txt) and [first-pass hashes](review/FIRST.sha256) identify earlier inputs without a circular dependency. A remote checkout remains a separate release check.

## Verification matrix

|Requirement|Result|Evidence and limits|
|---|---|---|
|Design and revisions|Passed locally|[Original design](design.md), [extension design](extension-design.md) and [prior exposure](review/preread.md) distinguish stages. Selection followed inspection of published values.|
|Primary evidence and permissions|Partial|[Source register](sources.md) records both vintages, transcribed fields, rights and direct checks. No matched microdata. The linked form and workbook could not be fully examined.|
|Survey and affiliate bounds|Passed conditionally|The [independent check](review/comparison.txt) matches 471 rows in 14 files and verifies 128 destination, activity and delivery tables. The [reverse check](review/reverse.py) constructs 32 host-by-activity tables. [Additional tests](test_integration.py) cover all 32,768 assignments of five units to three binary axes and both reporting strata. A common transaction universe remains an assumption.|
|Ownership and contract decisions|Passed conditionally|[Portfolio enumeration](test_integration.py) prices all eight possible separate decisions and both bundled choices. It checks 56 selected portfolios, the T2 production identity, ties, alternative costs and the rejected offers. The [review calculation](review/contracts.txt) includes perturbations and unrestricted geographic assignments.|
|Offline replay|Passed locally|32 tests, four independently replayed review programs, 20 numerical CSVs with 542 rows, plus the review's eight affiliate rows. [Verification](verify.py) also checks all 30 prior file hashes and all six target identifiers.|
|Numerical precision|Passed locally|Original scripts use fractions up to export. Original tests of rounded cells allow 6 × 10⁻⁹ to 2 × 10⁻⁷ depending on the operation. The independent comparison allows less than 10⁻⁸. Added comparisons with directly serialized numbers allow 6 × 10⁻⁹. Portfolio and accounting identities use exact equality. The illustrative normal intervals involve floating-point square roots.|
|Manuscript and communication|Passed locally|English manuscript, generated figure, [German digest](summary_de.md), [claim map](claims.csv), [correction and responses](response.md). [Table tests](test_paper.py) and visual review supplement direct numerical checks. The PDF source contains hand-written prose and citations.|
|Independent external review|Open|A separate internal reviewer saw some results beforehand and later integrated the revisions. No external human extraction, referee or independent assessment of the added cases.|
|Causal inference and prediction|Outside this design|No identified causal effect, external validation sample, behavioral probability, forecast, dynamic transition or policy recommendation. The empirical exercise reports deterministic bounds. The decision experiments supply conditional counterexamples.|

## Failures, remediation and negative checks

Earlier derivation and arithmetic corrections remain in [design.md](design.md). The integrated TeX comparison found an incorrect UK-only USD interval in the initial manuscript. [The correction](response.md) is explicit. A trial layout let two lines of the T2 comparison spill to a new page. The exposition was tightened and all 11 pages rechecked. A first resource-measurement wrapper exited after successful verification because the local environment denied its kernel clock query. The timed rerun above used Python's counters.

Five deliberate failures were confined to a disposable stage. Changing a bundled gain by 0.00000002 was detected separately by the checksum, the exhaustive portfolio test and byte replay. Reintroducing the earlier UK error in each language triggered the corresponding table test. Restoring the staged files and regenerating all numerical outputs returned the manifest and all tests to passing. These checks test the safeguards against specific mistakes. They cannot establish correctness of the underlying source values.
