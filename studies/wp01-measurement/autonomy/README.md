# WP01-A · Can the publisher remove the reviewer?

**What faster translation buys in hours, quality and price.** Research draft 0.2, 15 December 2026. An empirical measurement chapter of *The Economics of Accelerating Intelligence*.

[English manuscript, 28 pages](paper.pdf) · [LaTeX](paper.tex) · [PDF checksum](paper.sha256) · [Deutsche Zusammenfassung](DE.md) · [Claims and data](claims.tsv) · [Field guide](dictionary.md) · [Sources and search record](sources/evidence.md) · [Checks and corrections](execution.md) · [Objections](response.md)

A publisher orders the same English texts in six languages. Each of 18 professionals in DivEMT translated some excerpts from scratch and post-edited others. We recover the original paper's 18 median production rates and 12 speed gains, then ask four different questions about a fixed order.

1. **How much human time is released?** The principal basket has 413 English sentences, each rendered into Arabic, Dutch, Italian, Turkish, Ukrainian and Vietnamese. A 62.34% throughput increase at unchanged hours corresponds to a 38.40% reduction in hours for the order with Google Translate. A published median speed gain can give quite a different estimate for a full order.
2. **Did the drafts go straight to the customer?** Every draft had a professional editor. On the Google workflow, 29.33 of the 38.40 percentage points saved came on sentences the editor changed. Every unchanged draft also took measurable time.
3. **Could two drafts bypass review?** Suppose the publisher wants to send out at least 10% of the original hours while matching the assigned editor's wording on 95% of those hours. A rule using agreement between the two drafts selects no eligible threshold. Even optimizing on the test outcomes inside agreement-by-language groups, coverage could reach only 1.72% and 0.53%, respectively. An informed selector with richer signals could do better. Another definition of quality could change the result.
4. **Would the saving finance typical price reductions?** At stated US hourly charges and service prices, the Google workflow can afford at most a 5.07% reduction on the Arabic order and 6.34% on the Vietnamese order before additional costs. These amounts could cover two or three entries in a published menu of 34 reductions. They do not estimate any firm's actual margin.

| Matched quantity | Google Translate + review | mBART-50 + review |
|---|---:|---:|
| Human hours from scratch | 95.29 | 95.29 |
| Human hours with the draft | 58.70 | 73.07 |
| Hours saved on the same tasks | 36.59 | 22.22 |
| Hours spent on sentences retained unchanged | 2.42 | 1.23 |
| Entire excerpts unchanged among 564 complete target excerpts | 4 | 3 |
| Discrepancy on unseen texts at the training volume cutoff | 82.43% | 87.94% |

The last row applies to 9.47% of test hours sent out at a cutoff chosen to reach 10% of training hours, ignoring discrepancy. It refers to the wording of one assigned editor. A change may be optional. A missed serious error can survive review. Bypassing review in production was never assigned. Exposure, actual sales, semantic adequacy and total cost per autonomously delivered standard hour cannot be estimated from this trial.

## Challenges that could change the answer

- [Known mistakes](validation/design.md). A separate experiment deliberately planted critical problems. Even when all were highlighted, 31 of 78 opportunities led to no edit at the problem. Across three unmarked reviewers the published margins permit hits on at most 18 of 26 problem–language cells. Independently repeating the average single-review rate predicts 82.05%, outside that feasible range.
- [Japanese manuals](manuals/design.md). A supplier reports just three clear mistranslations among 100,000 sentences across three documents. Under a separate threshold below 0.01% applied per document, at least 70,000 sentences must be on passing documents. If each document must instead be free of detected problems, every document could fail.
- [Repeat attempts](retry/design.md). For the original GDPval time comparison, using the GPT-5 inputs gives 1.122 times human throughput after one attempt, review and possible full human redo. With a second attempt after a miss it gives 1.213 under independent draws at a common rate and 0.941 if the same cases always fail. The published inputs cannot identify this dependence.
- [Closer price comparison](prices/check.md). The unpaired medians for a one-step human service versus a post-edited service imply price gaps of six and seven US cents per word. The corresponding savings on this order at the stated median wage are 1.22 and 1.59 cents. No contract is observed jointly with a task.

These exercises have different systems, periods and denominators. They enter no pooled rate. The [selection note](selection.md), [design](design.md) and [additional diagnostics](validation.md) say what was known when each choice was made. The training/test split holds texts apart within an existing archive. The supplementary studies were selected after the primary calculations. The clocks are from historical work. Neither the languages nor the tariff imply where the professionals worked.

## Reproduce the calculations

Use ordinary CPython 3.11 or later, with assertions enabled. The scripts use only its standard library. The supplied numerical extracts suffice for a complete offline calculation of the published tables. From this directory run

```sh
python3 -B verify.py
```

The [checker](verify.py) verifies [SHA256SUMS](SHA256SUMS), the historical locks and three internal review manifests. It regenerates the 23 principal result tables (7,195 rows), 11 supplementary tables, five vector illustrations and the numerical reconciliations in temporary directories. It includes exact tests of allocation, arithmetic identities, boundary conditions and shared rounding witnesses. [Execution notes](execution.md) explain coverage and tolerances. Numeric replay reproduces the calculations conditional on the extracts. Reconstructing these extracts requires the next step.

### Optional reconstruction from source

Read the [source notes and terms](sources/evidence.md) and [input locators](sources/inputs.md) first. Keep the eleven files, including the original logs, in a private directory outside this project. The [manifest](data/archives.csv) pins paths, revisions, Git identities, byte counts and SHA-256. The [download list](sources/archives.tsv) contains two tab-separated fields, local name and raw URL, without a header. If access to the public archives and local use are permitted, one way to obtain and verify them on a POSIX system with curl is

```sh
raw=$(mktemp -d) || exit 1
while read -r name url
do
    curl --fail --show-error --silent --location --proto '=https' \
        --output "$raw/$name" "$url" || break
done < sources/archives.tsv
python3 -B verify.py --raw "$raw"
```

With files already held locally, pass their directory directly to `--raw`. No network call is made by the verifier. The source step rejects a byte or identity mismatch, checks the English joins, runs the original training procedure, rebuilds 14 aggregate extracts from the archived assignments and repeats the second analyst's raw checks. It needs temporary directory symlink support. The separate source download is network dependent. The chapter distributes no source or target passages, participant-level records or key logs. Numerical source transcriptions for the supplementary cases are supplied with their respective designs.

### Manuscript

The manuscript uses the series [preamble](../../../publications/v02/preamble.tex). In a full checkout from this directory run

```sh
mkdir -p build
pdflatex -halt-on-error -output-directory=build paper.tex
pdflatex -halt-on-error -output-directory=build paper.tex
```

Compare the local build using `shasum -a 256 -c paper.sha256`. Font and TeX versions may change a new PDF's bytes. All five illustrations use generated TeX from [graphics.py](graphics.py). The verification command recomputes their source using the checked numerical tables.

## Review status

Codex selected sources, implemented the calculations and drafted this chapter. A second automated analyst within the project worked from the underlying data and designs before seeing the primary answers for the [task experiment](review/README.md), [known mistakes](validation/review/README.md) and [manuals](manuals/review/README.md). The record retains an erroneous alternative timing filter in the original main run and a language alignment error in the first review. The corrected implementations agree on 63,222 overlapping positions of the main results. The retry and closer price checks have internal calculation tests only. Human review of the interpretations and direct quality adjudication remain open.
