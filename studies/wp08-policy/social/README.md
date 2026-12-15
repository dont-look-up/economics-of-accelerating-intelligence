# WP08-C · What can cash replace?

**Research draft 0.2 · 15 December 2026**

[English manuscript](paper.pdf) · [LaTeX](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Claims](claims.csv) · [Sources, versions, rights and search](evidence/sources.md) · [Criticism and response](review/response.md)

Can an income transfer replace what people lose when a job changes? A Finnish trust survey and two Bangladesh experiments address different parts of that question. Evidence from Kenya, the United States, Germany, Brazil, Canada, Norway and Sweden tests what can be learned about cash, trust and family outcomes across settings. None estimates an effect of AI adoption.

- A reported 0.48-point politician trust difference can disappear under opposing quarter-to-third-point departures among people who did not answer. Even among people assumed to answer under either assignment, observed means and standard deviations permit both signs. We construct distributions that attain the bounds.
- Paid roles outperform comparable cash on a short-run psychosocial index in two experiments in refugee camps. One is a preliminary draft. Its nominally unpaid participants received compensation at the end, and the printed coefficients do not support a claim about the size of the advantage over the sum of two alternatives.
- A voluntary offer on top of guaranteed income creates a separate choice. Supervision, time costs, spillovers and the budget determine the relevant cash alternative. No case for compulsory work follows from these contrasts.

Related chapters address [funding and timing](../institutions/README.md), [allocation of a limited budget](../allocation/README.md) and [first-month coverage](../../wp06-fiscal/coverage/README.md). Their model assumptions do not calibrate this chapter.

## Offline reproduction

Run in this directory with Python 3.10 or newer and assertions enabled. The numerical pipeline uses only the standard library.

    python3 -B replicate.py
    sh build-paper.sh

The [replay](replicate.py) first checks each distributed file against [SHA256SUMS](SHA256SUMS), all four extension seals and the original manifest. It validates the search counts and internal source labels. It then creates a temporary copy without the ten computational outputs, reruns the original calculations and all three new scripts, runs eleven unit tests and performs separate mathematical checks. Every regenerated file must match byte for byte. No network, credentials, participant files or changes to the distributed results are required.

The [build script](build-paper.sh) runs pdfLaTeX twice on the English paper in a local staging tree. It reads the shared `../../../publications/v02/preamble.tex` and writes `build/paper.pdf`. If using the chapter in isolation, run `sh build-paper.sh PATH_TO_PUBLICATIONS_V02`. Tested with CPython 3.14.1 and TeX Live 2022. The preamble used here has SHA-256 `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. This chapter's manifest excludes itself, shared series files and local build products. The typeset PDF and external research PDFs are outside the numerical replay.

## Designs and scope

The ten files listed in [the original manifest](original/SHA256SUMS) and the manifest itself are unchanged. The initial working label WP08-S is preserved. The [first design](original/design.md) was recorded after source inspection. The original statements about an unresolved invitation count and unavailable journal text describe that earlier review. Sections 2 and 10 of the current paper update them.

| Note | Timing and scope |
| --- | --- |
| [Extension](extension.md) · [seal](EXTENSION.sha256) | After seeing earlier results. Questions on response types, integer moments, conditional correlation checks, costs and alternative evidence before the new calculations. |
| [Catalogue](catalogue.md) · [seal](CATALOGUE.sha256) | After finding public Finnish metadata and the journal version of the Bangladesh experiment. Before the histogram and full component checks. |
| [Companion](companion.md) · [seal](COMPANION.sha256) | After finding the later trial. Includes the observed [index inputs](evidence/companion.csv) before calculating their implications. |
| [Sign sensitivity](sign.md) · [seal](SIGN.sha256) | After observing the moment bounds. Before testing the minimum respondent-composition shifts in 72 cases. |

These are local, dated provenance records. The full study is exploratory. The authors of the cited studies supplied their own designs and inferential rules. The calculations here are deterministic, without a new minimum detectable treatment effect, trial enrolment, sampling distribution or sequential testing. Infeasible moment specifications, failed identities or output drift terminate replay. The 1.96 diagnostic is conditional on a normal reference. The 95% item-completion scenario refers to missing answers and has no inferential meaning. Human review is pending.

## Input and output dictionary

| Files | Contents and units |
| --- | --- |
| [Original inputs](original/inputs.csv), [completed-frame sensitivity](original/selection.csv), [marginal uncertainty](original/covariance.csv) | FI1 is a count. FI5 uses treatment then control mean and SD in scale points. BD2 uses work then cash coefficients and their standard errors versus a common small-fee arm. The two original outputs retain eight-place rounding. |
| [Frames](evidence/frames.csv), [ratings](evidence/ratings.csv), [catalogue code](catalogue.py) | Counts of people or codes. Blank frame cells indicate unavailable or inapplicable values. The eleven ratings are 0–10, with a separate 99 for no rating. The portal summaries cover every numeric code. |
| [Catalogue results](results/catalogue.csv), [splits](results/archive_splits.csv) | A split fixes the number of excluded ratings in the payment group. The unlinked gap assigns the lowest or highest available scores to that group. The discrepancy is in total score units. Extensions count choices of additional valid-item counts across the possible splits. No count is a probability or a number of distinct people. |
| [Moments](moments.py), [bounds](results/selection_bounds.csv) | 36 combinations of three outcomes, two frames, two item-completion rates and three control-only shares. `r,s` are synthetic response probabilities, `p1,p0` shares of joint responders among each arm's respondents. Support uses means only. Exact uses SDs too. Rounded allows changes of up to .005 in every mean and SD. |
| [Certificates](results/certificates.csv), [conditional thresholds](results/sign.csv) | A law is stored as `integer=mass` pairs separated by a vertical bar. Masses are conditional on response within the arm. Empty means zero mass. `subtotal` is the joint responders' contribution to the arm mean. `cut` identifies a binding scale restriction or the two adjacent-score indices in Section 7. In sign results `adverse` moves both means against the observed difference, holding the SDs fixed. |
| [Figure inputs](figures/response.csv) | 151 control-only shares from 0 to 15 percentage points. `slo,shi` give mean-only bounds. `mlo,mhi` add SD restrictions. Central politician ratings and hypothetical reached frame throughout. |
| [Journal inputs](evidence/work.csv), [work calculations](work.py), [direct contrasts](results/comparisons.csv), [later trial](results/companion.csv) | The first study uses eight favourable-direction estimates and the published test probabilities. Blank q indicates no index value supplied. `rho_needed` is the threshold for a positive lower normal endpoint. `p_only` varies rounded equality probabilities. `round` varies those and printed margins. The later trial uses three printed comparisons. Its covariance is hypothetical. |
| [Separate checks](review/verify.py), [boundary tests](test_social.py) | Independent program paths verify count arithmetic, moment laws, supporting cuts, interpolation, normal inversion by root finding, covariance factorisation and the budget identity. Truncation and interpretation limits are documented in the [response](review/response.md). |

Exact fractions use integers or numerator/denominator strings. New numerical outputs display up to nine decimal places. These digits serve reproducibility and convey no claim of corresponding empirical precision.
