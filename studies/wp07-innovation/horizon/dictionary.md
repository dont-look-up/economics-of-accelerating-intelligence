# WP07-H · Measurement and data contract

[dictionary.tsv](dictionary.tsv) defines the fields in every distributed CSV and in the two search registers. It records the file, field, type, unit, whether blanks are permitted and the field definition. A blank means no comparison was defined, no position changed or no note was assigned. It never encodes a failed attempt. UTF-8 text, LF line endings, decimal point and no thousands separators in machine-readable data. Comma-separated numerical files have a header. The dictionary and search logs use tabs.

## Provenance, units and timing

METR is the upstream provider of all trial-level inputs. [inputs.csv](inputs.csv) pins eleven blobs across three revisions. See [evidence.md](evidence.md) for access, rights, references and the provenance issue. All inputs were retrieved on 15 December 2026 UTC. The archive date orders vintages. The calendar day of public release orders aliases. The trial's execution date has no role in the trend. No artificial monthly panel, time interpolation, price basis, exchange rate, seasonal adjustment, deflator, purchasing-power conversion or imputation is applied. No person-level or country identifiers are present in the analytical records. An indicator marked zero is an observed exclusion, non-selection, numerical failure against a stated tolerance or absence of a flag according to its field definition.

| Archive | Snapshot | Source population | Use |
|---|---|---|---|
| M | 19 March 2025 UTC, initial suite | 14 dated aliases, 18,171 machine rows and 793 human rows | Historical fitting on 11 aliases, 14,049 machine rows |
| J | 21 January 2026 UTC, suite 1.0 | 33 aliases, 40,836 machine rows and 793 human rows | Archive comparison only |
| L0 | 6 March 2026 UTC, suite 1.0 | 33 aliases, 40,836 machine rows and 793 human rows | Historical reprocessing, later test on six or 15 releases, comparison with J |
| L1 | 6 March 2026 UTC, suite 1.1 | 20 aliases, 23,235 machine rows and 773 human rows | Coverage and transfer, with 16 matched systems and four unpaired |

Human observations are counted and then excluded from outcome fits. The recorded human duration still defines the horizontal axis. For most tasks this is a geometric mean for successful human reference attempts [18,22 in the evidence register](evidence.md). A change in that reference can change a horizon even when AI outcomes do not change. The first and last systems in the primary test are dated 16 April and 24 November 2025. Later systems share tasks, developers and model families. The 82,242 machine rows in M, L0 and L1 are processing volume. J adds a separate 40,836 comparisons, of which 40,440 run IDs match L0. No sum across files or specifications measures independent sample size.

## Observation and weighting

Within each raw file, `alias` identifies an evaluator configuration. Only the exact trailing ` (Inspect)` is stripped for cross-version matching. The measurement columns used are the release map and headline settings, `score_binarized`, `human_minutes`, `invsqrt_task_weight`, `equal_task_weight` and identifiers for checking repetition and matching. The unexported task tuple combines ID, family and human duration. Versions are checked separately where recorded. Scalar `cloned` is a source marker. Absent markers are treated as zero in flag counts only. No historical identity is inferred from the flag.

In a given system sample let a task belong to a family with n distinct tasks and have k attempts. Under the headline weights each attempt receives weight proportional to 1/(k√n). Equal-task weights use 1/k. Thus a family receives total mass proportional to √n or n respectively. Both differ from equal family weighting. The checks compare these independently computed masses with the archived weights. Aggregation within equal duration uses total and successful weight, sufficient for the logistic likelihood.

| Label | Meaning |
|---|---|
| `archive` | Archived inverse-square-root weights without renormalisation. Penalise half the squared slope by 0.1 in M and 0.00001 in L0/L1 |
| `early` | Same family rule, mass normalised to one, penalty 0.1 in both estimation periods |
| `late` | Same as early with penalty 0.00001 |
| `equal` | Equal task mass, normalised, penalty 0.00001 |
| `shared` | Fit one slope to the 11 training aliases, each with normalised headline weights and its own intercept. Apply penalty 0.00001 once per training alias. Fit later intercepts with this slope fixed |
| `all` | All machine attempts observed for that system and vintage, including failures |
| `pair` | Per-system intersection of task tuples in L0 and L1. Reconstruct all weights |
| `anchors` | Four-way intersection for both anchor systems and both protocols. Reconstruct all weights |
| `unflagged` | Drop all truthy clone positions in the affected L0 system. Reconstruct weights. This also changes the task mix |

Human minutes must be positive, weights finite and positive, both binary outcomes present, and fitted slopes negative. We neither truncate fitted thresholds to the data range nor replace missing fits by zero. `below50` and related indicators refer to the full archival estimates only. At 80% GPT-2 falls below support in M and L0. The crossing grid in §11 is checked for observed duration support under both methods and both vintages.

## Calendar, aliases and projections

Day zero is 19 March 2025. The historical list is fixed in `replay.ROSTER` and verified against the declared exclusion list in M. Training dates must be strictly earlier. Long-run historical OLS gives every system equal weight. Log horizons use base two, while probability odds and penalties use natural logarithms. The error is log base two of observed over predicted duration. A gain is persistence loss minus method loss. A positive signed error and a positive gain have different interpretations.

- `primary` uses six L0 systems strictly after day zero, applying both archive exclusion lists. `broad` includes every later L0 alias with a valid fit and date. Only `errors.csv` uses broad rows with a nested primary indicator instead of duplicating the primary cohort.
- `_recent` starts fitting at January 2023. `_early`, `_late` and `_equal` specify symmetric treatments of M and L0. `paired_L0` and `paired_L1` each use all six common later systems. The corresponding `paired_primary_` groups use the five of those in the L0 primary cohort. `L1_all` covers ten later systems. `L1_only` covers four without matched L0 outcomes.
- `ols` projects the fitted historical line. `flat` projects the last retained level. `published` starts at that level and uses the original stated doubling time of 213 days at 80% or 212 at 50%. The calendar clock starts at the actual release of the last training model in the two anchored methods. Dropping that model also changes the persistence reference.
- `provider` maps Claude to Anthropic, Grok to xAI, DeepSeek to DeepSeek, Qwen to Alibaba, Gemini to Google, Kimi to Moonshot and the named GPT, davinci and o-series aliases to OpenAI. This is a system-family grouping. It supplies no owner, researcher, deployment or country information. Developer omissions apply to the test set only.
- `scores.csv` and `common.csv` count releases even when several bear the same date. `omissions.csv` includes all deletion diagnostics. A cell with fewer than four retained observations is descriptive only under the original rule.
- In `translation.csv` the two units are the June 2024 Claude 3.5 Sonnet (Old) and the 7 August 2025 GPT-5 aggregate. `block` numbers are arbitrary identifiers for simultaneous family omissions within the four-way support. Index points divided by doublings have no interpretation as a research-production elasticity.
- `data/january.csv` uses the later penalty in both files for coefficient comparisons. Task position matches within alias and unchanged task tuple, including both published weights, are checked separately from run identifiers. `tables/crossing.csv` contains 56 integer probability levels plus the exact fitted intersection. There is no interpolation of actual success records.

## Relationship to the series

The series automation share A requires base-period shares of human hours and shares of comparable work really completed autonomously in each region. The benchmark family weights, binary evaluation scores and estimated horizons supply neither input. No regional v in percentage points per year, twelve-versus-sixty-month displacement profile, ISCO or sector crosswalk can be estimated here. Informal work, equipment ownership, private research, non-English research workflows and sites with limited access are unobserved or selectively represented. A model's release origin cannot replace these variables. Merging labour-force or national accounts totals onto these aliases would create artificial variation.

The suggested experiment instead fixes a resource budget and observes the effects of access and the reuse of validated findings over successive cohorts. To translate that result into a growth model would still require local adoption, diffusion, external knowledge, verification time, scarcity prices and returns to additional research effort. This chapter leaves that interface uncalibrated.
