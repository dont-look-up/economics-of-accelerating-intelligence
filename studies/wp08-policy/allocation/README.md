# WP08-A · When a care place replaces a payment

**Research draft 0.2 · 15 December 2026 · Conditional theory and source audit**

[English paper](paper.pdf) · [German summary](summary_de.md) · [Manuscript source](paper.tex) · [Claim map](claims.csv) · [Evidence, search and rights](evidence.md) · [Internal review and response](review/response.md)

A treasury must split actual receipts between immediate childcare contracts and delayed screened cash. A waiver can close the shortfall of an existing fee payer. A new place can help another family and displace an existing user. Paying cash to a family already helped by a waiver has a different marginal effect. The study asks how these facts affect the best protection against a missed opportunity.

In a one-year synthetic benchmark, valuing a net place-month like a closed monthly income gap yields a fixed care share of 13.9493% and annual worst regret of 0.278764 units per population household. A rule with advance information on attendance and displacement lowers this to 0.166369 on the full continuous rectangle. The endpoint-only estimate of 0.065663 is overly optimistic. Maximizing minimum aggregate relief selects all cash on the original range. The worst affected household still receives zero income relief under every fixed policy.

District variation lowers worst national regret to 0.244667 if districts can be divided continuously, face the same state and have no spillovers. Any local ceiling from 0.278764 through 0.543310 removes that gain. The limiting care-only districts face up to 0.933839. Finite equal-sized districts need at most one share outside the three vertices, and eight districts do better than nine. These results are about the stated model. They estimate neither automation losses nor a national policy parameter.

## Status of the evidence

The principal comparison in Uganda randomized care and cash on the same calendar. A combined offer provided both benefits, leaving the fixed-budget split unidentified. Nairobi employment coefficients can be checked from published aggregates, but the printed attrition rates fail a denominator check. A conditional reconstruction and a sensitivity range for missing outcomes remain separate from all policy calculations. The paper also uses evidence from Burkina Faso, Brazil, Canada, Togo, India, Norway and the United States to challenge mechanisms. No geography or selection weight turns these cases into an estimate for the world.

The original [design](design.md) contains a pre-run feasibility correction and a later district extension. [Initial review](review/review.md), [earlier source notes](sources.md) and original programs and CSVs retain the historic WP08-S mark. This edition uses WP08-A to identify the allocation study within the policy series. The [extension questions](extension.md) disclose which results were already known. The signal, incidence and denominator checks are exploratory. Computational review is internal. External peer review and individual-record replication are outstanding.

## Offline reproduction

Run from this chapter using CPython 3.10 or newer with its standard library. The verified environment used CPython 3.14.1. No network, registration or paid package is required.

    python3 -B replicate.py

This verifies [the original hashes](ORIGINAL.sha256), [the extension record](EXTENSION.sha256) and [the chapter manifest](SHA256SUMS). In a temporary directory it reproduces the two original scenario files byte for byte, regenerates and verifies the eight original district answers, checks the revised tables and figure data byte for byte, runs the tests and performs the separate interval audit. The original floating-point district program may return different equivalent dual supports. Both archived and regenerated certificates are checked. A deterministic interior test uses seed 8842. No statistical simulation is used.

For individual checks the following commands read the original archives. The publish command regenerates the revised results and figure data in place.

    python3 -B review/check.py .
    python3 -B publish.py
    python3 -B -m unittest -v
    python3 -B review/audit_extension.py

For an independent checksum check use `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. The manifest covers text, programs and numeric artifacts. The rendered PDF is separate from the computational manifest so alternative TeX builds need not match byte for byte.

### Rebuild the journal PDF

The manuscript imports the [shared v02 preamble](../../../publications/v02/preamble.tex). With pdfLaTeX and the packages in that preamble, run the following command. The script stages a clean copy of the source structure, runs two passes, checks for overfull boxes and unresolved references, and writes `build/paper.pdf` without replacing the archived paper. TeX Live 2022 was used for this edition.

    sh build-paper.sh

If this chapter is detached from its repository, supply the path of the folder containing the common preamble as the first argument. Relative paths are resolved from the chapter. All five figures are drawn from the four whitespace-separated [plot data files](figures). The first two share a single table.

## Reading the files

| Files | Role |
|---|---|
| [relief.py](relief.py), [district.py](district.py), [original states](synthetic_states.csv), [fixed rules](synthetic_frontier.csv), [district witnesses](synthetic_district.csv) | Frozen first analysis. Original continuous search at 64 corners, four welfare weights and two smoothing treatments. State IDs start at zero. |
| [algebra.py](algebra.py), [allocation.py](allocation.py) | Exact rational reconstruction, comparisons of quadratic branches, saddle certificates, local ceilings and finite district assignments. |
| [incidence.py](incidence.py), [information.py](information.py) | Cost pass-through, minimum levels, reach and partially local states. Signal threshold, noisy two-action guarantee and vertex checks. |
| [publish.py](publish.py), [results](results) | New computed outputs from synthetic states. [Source arithmetic](source_audit.py) reads only [selected cells](published_cells.csv) and [aggregate counts](published_counts.csv) in a separate final step. |
| [Source screens](screens.csv), [queries](queries.csv), [evidence](evidence.md) | Search decisions, versions, access limits, disclosures and precise source locations. These are records of a targeted search. |
| [Initial interval audit](review/check.py), [extension audit](review/audit_extension.py) | No imports from the model. The second audit checks 64 dominance witnesses, 69 local limits and 11,262 finite-count boxes at absolute tolerance 1e-8. |

### Conventions and result keys

The population has unit mass and the horizon is twelve months. The share `u` is of collected receipts, including each channel's administrative cost. `m` denotes the fraction of months available for income relief, `c` the collected share of the levy, `v` attendance among booked places, `h` prior identical fee use, `delta` displaced free users per new use, `rho` insurance overlap among fee payers, `s` the affected approval rate and `f` the unaffected approval rate. The original corner order is Cartesian over `c, m, v, h, delta, rho`, with fast payment listed before delayed payment. In the older CSV the calendar is stored as `wait` in months. The added failure cases are IDs 64–71. The zero-attendance extension appends a separate copy of the 64 baseline profiles with attendance set to zero. In the access-interval scenario the upper-weight block starts at ID 64. A restricted scenario numbers its own subset locally.

- [scenarios.csv](results/scenarios.csv) gives fixed and district decisions, exact rational certificates and maximum local regret. Plans and adverse weights encode `share=mass` and `state=weight` respectively, separated by vertical bars. Each lower and upper fixed bound is a rational enclosure. Decimal columns are rounded to twelve places.
- [ledger.csv](results/ledger.csv) records 72 profiles at three shares. Unreached masses are population fractions. Contracts, payments, waiver counts, place-months and welfare are annual per population household. [checks.csv](results/checks.csv) records the main numerical examples.
- [signals.csv](results/signals.csv) is limited to signals on the finite corner grid. The cell labels list observed coordinate values in the order of their names. [alarm_vertices.csv](results/alarm_vertices.csv) and [alarm.csv](results/alarm.csv) verify the continuous information result. A blank cutoff means that using the same saturation share everywhere suffices.
- [dominance.csv](results/dominance.csv) gives the exact coefficient on state 35 and the minimum margin on each branch against the row being checked. [ceilings.csv](results/ceilings.csv) reports a feasible share, mass, outer limit, adversarial weight and exact lower and upper values. The outer limit need not be attainable. [counts.csv](results/counts.csv) gives N−1 fixed districts plus the last share, which can itself be a vertex. Vertex-only counts cover all N.
- [local_slices.csv](results/local_slices.csv), [incidence.csv](results/incidence.csv) and [minimum_gain.csv](results/minimum_gain.csv) separate local uncertainty, the tax burden and the level criterion. The last two cover the stated finite scenarios.
- [contrasts.csv](results/contrasts.csv) and [denominators.csv](results/denominators.csv) concern only published empirical aggregates. The normal intervals are illustrative. Missing-arm columns are inapplicable. The employment completion range is not a confidence interval.

The [response record](review/response.md) explains why an arithmetic identity, an optimizer cross-check, a maintained interpretation of the sources and external validity remain distinct.
