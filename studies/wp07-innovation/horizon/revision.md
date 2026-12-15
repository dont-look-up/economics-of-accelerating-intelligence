# WP07-H · Correction for the changed comparison population

15 December 2026 UTC. Post-analysis, all 11-system and later forecast results already known. This note records an unplanned clarification before computing the added comparison.

The fixed 11-alias panel in design.md changes the vintage and estimator. It **also differs in membership from the conference paper and arXiv v4**. On checking Figure 1 of the later paper directly, I identified o3 as an additional system. The later paper's Section 3.2 and Figure 1 label it explicitly and place GPT-3 and GPT-3.5 at proxy dates. The graph's 50% fitted horizon for o3 is about 110 minutes according to the text on page 6. It is the first release in the original six-system test. The original second target is thus a transport diagnostic, not a matched replication. It would be misleading to report only the fixed-panel failure.

Use all twelve later Figure 1 names in L0, adding o3 to the 11 aliases already fixed in the original protocol. For both success standards and both already fixed penalties, report (a) the separate 12-system result, (b) the corresponding 11-system L0 result and (c) the difference between them. Use the same estimator, original calendar dates, ordinary least squares and the predeclared one-day tolerance against v4's 204 and 207 days. Preserve both failures and passes. Compare the o3 level with the paper's quoted value at 50%. Do not change settings to improve the match, claim recovery of the exact upstream snapshot or add o3 to any training set used in the release forecasts.

This analysis is descriptive. The 12-system estimates use one of the six later systems, so they can never count as an independent prediction of all six. No new claim about the accuracy of the underlying researchers' code follows.
