# WP04 F2 · Independent referee check of the fractional assignment claim

[Referee memo and response advice](review.md) · [Pre-reading attempt](prereading.md) · [Exact monetary results](arithmetic.txt) · [Threshold counts](hulls.csv)

**Conclusion.** The theorem holds under a single global portfolio order and unrestricted common uniform matching, for every lower quantile in (0,1]. The submitted prefix augmentation is valid. The memo supplies a different matching proof, a rank-band implication, checks of the six economic examples and counterexamples to wider claims. This is an AI-internal check. It does not certify the model as an empirical account of household wealth or establish novelty.

## Offline reproduction

Use Python 3.10 or newer with its standard library, and an optional C++17 compiler for the full combinatorial sweep. Tested on CPython 3.14.1 and Apple clang 17.0.0. The complete command compiles only in temporary storage, reads no files from the paper and leaves the archive untouched.

    shasum -a 256 -c SHA256SUMS
    python3 -B reproduce.py

The three expected messages are arithmetic.txt matched, search.txt matched and hulls.csv matched. The full run took about 30 seconds on the audit host. A Python-only check of the six settings and all counterexamples takes about a second.

    python3 -B check.py
    python3 -B search_cases.py

The exploratory search finds particular witness pairs on a weight grid, printing zero-based permutation tuples, masks, numerators out of twelve, raw hit counts and fractions. Its [output](search.txt) documents discovery, with no exhaustiveness claim. The separate [arithmetic program](check.py) verifies all cited witnesses and compares entitlements using exact rational arithmetic. The [C++ verifier](rank_hulls.cpp) handles all real quantile levels by the interval argument in the memo. Its 64-bit support mask uses index (n+1)A+B and is valid only for n at most seven. It computes each row multiset once and checks every distinct support. Evidence comes from 1,225,281,233 multisets across sizes 1 through 7, after removing arbitrary relabelings of rows.

## Provenance

The review took place on 14 December 2026 UTC. The first written attempt is unchanged from the hash sent to the coordinating process before opening the proposed result. It assumes both rows and columns have stable orders. Its caution about the separate quantile of individual changes is clarified in Section 4 of the referee note. Only after the first attempt did the evaluator inspect the submitted files. They have the following hashes for the snapshots reviewed. The final manuscript may differ if it incorporates review advice.

|Object|SHA-256|
|---|---|
|prereading.md|`86807af50986f60d9110575601a77c88e1857533439a069f582f030cec620013`|
|Income manuscript paper.tex|`e4f9dbdf558985b2c288249e37182775b2f5a51c130ed69c9dce80858758a6ee`|
|Submitted split.py|`beb019f7c90c2c8104581125e143d513660ab0f55535388a6e67660862fbf3a0`|
|Submitted theorem_check.py|`3561e14cec07f59cf71dfb3c59ea0b61f573c65bb3ae95f9fca1c31cc8f69227`|

The reference scripts were also run read-only after the independent arithmetic. The original chain tests report 107,586 successful rotations for 117,649 six-row cutoff vectors. The separate threshold and dual programs here do not call those routines. Initial exhaustive verification stopped at size six by design. The expanded size-seven run matched all earlier rows. During cleanup of the exploratory witness search, a missing local size variable stopped a reproduction attempt. The four-type size was restored and the complete three-file reproduction passed. The proof, economic inputs and main enumeration did not change.
