# Canadian forecasts issued for evaluation in 2027

**All targets pending.** Numbers fixed on 15 December 2026 UTC after the historical evaluation in [Section 8 of WP01-B](../paper.pdf). These are three separate tests. The [design](design.md), [issued files](ISSUED.sha256) and [scoring code](score.py) govern the test. This guide explains their use. The SHA-256 of the issue manifest is `fffef805eec1e9ffad1ca4c9387ed057b8ef7c90da3ddfc58edf838c1de24fc7`. Publication before the relevant observations become available must be verifiable from the repository history for the test to count as prospective. An internal date alone is insufficient. See the [public issue commit](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/6e5051e052b2dde57a1818ae2b23ab0248787f5a).

## What was fixed

| Target | Frozen comparison | Declared success condition |
|---|---|---|
| Q2 use of AI in production | [21 rates per method](use_issue.csv) for the frame, 16 industries and four size groups | The Q3 2026 plan has lower MAE across all 16 industries than each alternative |
| Q3 change in vacancy rate | Two earlier Q3 rates, with or without the Q3 2026 plan | Both MAE and RMSE fall for all twelve strict sectors at both weights. MAE also falls on each of the twelve omissions under both weights |
| Q3 payroll growth | Earlier Q3 growth rates, with or without the same plan | Same requirement as for vacancy rates, scored separately |

For use, other forecasts are persistence at 2026 use, persistence plus 7.0 points, extrapolation of the industry's 2025–26 change, and the 2026 plan plus 4.7 points. All use predictions were clipped to 0–100. Each industry counts once. The national and size scores have no bearing on the criterion.

Labour forecasts use the [historical definitions](../transfer.md) one year later, with the same twelve or fifteen industries, equal or fixed July 2024 SEPH payroll weights from the July 2025 release, and six methods. The 2026 target training cross-section is fixed. The [coefficients](labour_models.csv) include 464 full and single-deletion fits. The [1,476 industry rows](labour_issue.csv) contain all six forecasts, the corresponding weights and the 2026 vacancy base. A named omission removes the industry in training and scoring. `all` keeps every eligible sector. Broader-sample scores, alternative baselines, mean bias and centred losses are diagnostics.

## How a future assessment can be reproduced

A separate evaluation should archive the dated releases or permissible excerpts, URLs, checksums, wording, coverage, units, revisions, grades, exceptions and actual scoring files. Never edit the issued numbers or templates. The scorer reads only local files. It does no retrieval or monitoring.

From the chapter directory with Python 3.11+ the blank templates return three pending decisions. To prepare a local copy choose a new directory.

```sh
python3 -B forward/score.py
mkdir evaluation
cp forward/use_template.csv evaluation/use.csv
cp forward/labour_template.csv evaluation/labour.csv
```

Keep all columns and rows, even when observations are unavailable. Use UTF-8 CSV, decimal points, one-decimal values without a percent sign or thousands separators, and ISO release dates `YYYY-MM-DD`. Match keys as strings, including NAICS ranges. Every row with a final status needs its first-release date and a link to the relevant official Statistics Canada release or notice. The scorer checks syntax, date year and HTTPS domain. A reviewer needs to verify release chronology, wording, units and actual source values. Links in synthetic tests are never contacted.

- **Use.** Record the first published Q2 2027 CSBC share in percent using AI to produce goods or deliver services during the preceding twelve months. Preserve the official grade and exact group. Use official tables at matching precision. The prior ITL extraction belongs only to the historical inputs.
- **Payroll.** Use the seasonally adjusted July, August and September 2027 SEPH first releases. Each row needs that release's current and previous-year counts in thousands. Enter both counts even if the previous year's first publication differed. Record any grade affecting the pair.
- **Vacancies.** Copy the seasonally adjusted JVWS rate in percent for each of the same months as first released. Preserve the published caution grade. The fixed base is the mean of the three 2026 first-release rates already stored in `base_vacancy`. Never infer it from SEPH.
- **Release dates.** The labour template expects the regular joint release. If publication dates separate, keep each series in its own identical template copy with the other series pending. Submit the copies in separate scoring runs, document the two dates and keep only the intended series decision from each run. A substantive change in definition still retires that test.
- **Revisions.** Preserve the first published observations. A subsequent release or revision can support an additional labelled comparison. It cannot replace or complete a suppressed first release.

| Status | Meaning and numerical fields |
|---|---|
| `pending` | Evaluation still open. Leave values empty |
| `observed` | Comparable first-release value present, retain E grades. F cannot enter |
| `suppressed` | First-release value withheld or unavailable for that cell. Leave the affected value or both payroll counts empty |
| `absent` | The programme or item was omitted. Leave values empty and document the official release or notice |
| `retired` | New question, population, denominator, seasonal treatment or classification breaks comparability for that cell. Leave values empty and explain the break |

Mark changes **before** comparing errors. If the whole instrument changes, retire all affected rows. A change affecting only a broader sector does not retire an unaffected strict comparison. A comparable code relabeling should be documented one-to-one. No imputation, aggregation into substitute industries, relabelling after observing outcomes, or choice between vintage estimates is part of this evaluation. If comparability or the release record is unresolved, leave it pending. Where a programme disappears without a citable notice or release, state that no assessment can be made.

```sh
python3 -B forward/score.py --use evaluation/use.csv --labour evaluation/labour.csv --save evaluation/scores.json
```

The JSON must be a new file. Omit either input to leave its test pending. Results include SHA-256 for each input, the sectors scored and the full array of losses and alternatives. The issuance code can be rerun separately with `python3 -B issue.py new_predictions` where the last path must not exist. Rerunning it is unnecessary for scoring.

## Scoring

For vacancy changes average the three displayed 2027 rates and subtract the fixed base. For payroll use the average of the three values of $100\log(N_t/N_{t-12})$ from each current release. Omit a sector from that outcome's available-case score if any required month is unavailable. Models compared on that support always use the same weights. No model is refitted.

Write $e_i=y_i-f_i$, with weights normalized on scored cases. MAE is the weighted mean of $|e_i|$, RMSE the square root of the weighted mean of $e_i^2$, bias the weighted mean of $e_i$, and centred RMSE the square root of the weighted mean squared deviation from bias. Ties count individual absolute errors no greater than $10^{-9}$. A gain is the baseline loss less the loss with plans. It must exceed $10^{-9}$ to count as an improvement. A tie cannot satisfy the strict inequality. For labour, `plan_gain` compares the plan with intercept against the intercept alone. `history_gain` governs the criterion.

A material break or omitted target takes precedence over a pending release. Pending takes precedence over suppression. With suppression on the primary support and otherwise complete inputs the outcome is `incomplete`. Report available cases as descriptive comparisons. A complete test returns `passes` or `fails`. The [synthetic tests](../tests.py) deliberately construct both passing and failing panels. Agreement with the central equal-weight fit alone can fail the stricter deletion rule. The synthetic values are never published as observed data or used to fit the models.
