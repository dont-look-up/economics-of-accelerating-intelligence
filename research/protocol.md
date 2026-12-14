# Protocol 0.1 · 14 December 2026 · exploratory draft

Can accelerating task substitution raise peak nonemployment even when total displacement is fixed? The target population for the later empirical study is working-age residents of Germany. Denmark offers linked labor records and a European comparison. The US contrasts labor market institutions. Compare harmonized outcomes only. No country data enter this pilot.

## Estimand before simulation

One synthetic cohort of unit mass, initially employed. Months 1–60. Expose a disjoint share of initial workers each month. A fraction d of newly exposed workers loses employment. Each subsequent month a fraction p of the previous displaced stock finds permanent employment. No other flows. Denote cumulative exposure by A and displaced share by U.

    U(0) = 0
    U(t) = (1-p) U(t-1) + d [A(t)-A(t-1)]

Primary contrast in percentage points: 100 times the difference of the separate maxima of U, fast minus slow. Secondary: same-date gaps at 6, 12, 24 and 60 months and sum of U in person-months per initial worker. Fast and slow distribute the same increment across 12 and 48 months, centered at month 24.5 to match cumulative exposure. An early fast ramp tests timing. Baseline with no automation. All parameters are illustrative.

## Identification and falsification

Demand(t-1) affects both adoption(t) and hiring(t). Adoption(t) affects tasks(t), separations(t) and employment(t+1). Employment(t+1) feeds demand(t+2). Selection into adopting firms, anticipated hiring freezes, mismeasured task substitution and competitor spillovers preclude a causal interpretation of raw adoption comparisons.

Hypothesis: compression increases peak stock when transitions take time. A nonpositive peak gap at positive d,p refutes this in the stated reference design. If demand expansion and new tasks fully absorb displaced hours, net hours should remain stable. Persistent aggregate losses despite measured new tasks challenge that explanation. If capital investment, retirements and transfers cushion losses, disposable income and consumption should stay resilient. Concurrent sustained declines challenge that channel. Neither hypothesis is identified by the pilot.

No statistical tests on deterministic scenarios. Before main runs freeze data vintages, empirical thresholds, observation filters, power and validation rules. No external preregistration.
