# WP01-S v1.0 · Selection and data access before estimation

## Decision record · 15 December 2026 UTC

The priority was a randomized AI intervention involving real work with primary public individual or firm records. We looked first for new evidence in Africa, Asia and Latin America, then for a distinct within-study question wherever a verified public release was obtainable. Required items were interpretable assignment, source methods, a labor endpoint, provenance, a lawful access route and an analysis separable from earlier work in the series. Literature and repository searches are purposive, with no claim of an exhaustive register. Direction, statistical significance and estimated effects in our new exercises did not enter the technical screen. The headline of the selected trial was known.

| Candidate | Verification and decision |
|---|---|
| Otis and colleagues, Kenyan entrepreneurs | Important business outcomes already treated in WP01 field. The [paper](https://escholarship.org/uc/item/0fb001r8) and preprint metadata do not give us verified incident-level bytes and terms. Do not infer that no data exist. |
| [Noy and Zhang](https://doi.org/10.1126/science.adh2586), professional writing | The authors cite [OSF xd7qw](https://doi.org/10.17605/OSF.IO/XD7QW). A [secondary download manifest](https://github.com/lipengyu88/reach-of-treatment-effects/blob/main/data/README.md) identifies files dch8w and hdszk. This research environment could not return data through the OSF landing page, node/file listing or the two file URLs. We could not verify bytes against the original deposit. |
| Generative AI as backup production | The [Zenodo record](https://zenodo.org/records/20416764) states that call records are proprietary. A license on a replication package does not deliver its unavailable microdata. |
| [Directed Search with AI](https://anantnyshadham.com/papers/directed-search-with-ai.pdf), Adhvaryu and colleagues | Credible published attrition and employment tables in a US sample. A fallback for aggregate identification. Not selected over an independently addressable public microdata trial. |
| [Becker, Rush, Barnes and Rein](https://arxiv.org/abs/2507.09089), METR | Official [public release](https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/tree/7ff2d7670235f531dff77eff58355bd77392f396) includes issue-level assignment, paired ex ante forecasts and realized minutes. Repository bytes were obtained through a read-only GitHub connection and checked against the Git blob identifier. This was the first candidate meeting all practical replication needs. |

**Overlap.** WP01 field, F03, quotes the trial mean and contrasts the follow-up. This chapter asks whether individual gains and an implementable selection decision follow from the same experiment. It is an internal replication and extension of that one experiment. Figure 18 of the original trial already stratifies by forecast. A forecast subgroup comparison by itself is not a new contribution. Later samples, enterprise deployments and self-reported perceptions must remain separate in synthesis. Country and occupation population weights are unavailable.

## Input specification

`source.csv` locks the three origin files inspected. The required input is `data_complete.csv`, 8,819 bytes, 246 data records, UTF-8 with LF endings, SHA-256 `1493fc46dc379b15d2c39273fa7a7ee98767ff0d90dea113f300d7338f165746`. The other two files specify the public procedure and display targets. Verify the raw bytes before parsing. Never silently follow a revised branch. No release license was found in the file listing, README or conventional LICENSE, LICENSE.md and LICENSE.txt paths on the inspected revision. The authors explicitly invite replication. We publish original analytical code, a checksum-pinned retrieval route and aggregate derived statistics only. Follow the origin's terms. No copy, row-by-row derivative, task text, identity matching or author source code belongs in this bundle.

| Input field | Interpretation and use |
|---|---|
| `dev_id`, `issue_id` | Anonymous cluster and issue keys. No calendar ordering or imputation of hidden block membership. |
| `predicted_time_no_ai`, `predicted_time_ai_allowed` | Developer's two pre-assignment estimates in minutes. First enters the original log adjustment. Both enter the fixed policy. |
| `prior_task_exposure_1_to_5`, `external_resource_needs_1_to_3` | Optional measures introduced partway through collection. Excluded as conditioning variables. |
| `ai_treatment` | Random permission indicator. One permitted, zero disallowed. |
| `initial_implementation_time` | Developer's self-reported minutes through submission for review. |
| `post_review_implementation_time` | Developer's additional minutes addressing review. A blank is distinct from an observed zero. |

The data are a study cross-section, largely early 2025. No monetary or survey weights, currency or price conversions, seasonal adjustment, national geography, hourly pay mapping, classification crosswalks, worker employment records or representative informal-sector coverage are present in this analysis. Authoritative design references are sections 2.1–2.3, C.3.2–C.3.5, D, E and G of the original paper. A fixed issue set, absent spillovers and correct timing reports are sensitivity assumptions.
