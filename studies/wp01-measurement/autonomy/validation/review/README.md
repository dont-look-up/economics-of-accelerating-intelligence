# Second computation of the validation supplement

The separate automated implementation used the primary design and both CSV inputs, without access to primary results or code until the first numerical check was fixed. This is a check within one project using common source data. It cannot supply independent peer judgment, resolve the authors' aggregation definitions or audit unpublished records. Source checked visually in [Sarti et al. (2025)](https://aclanthology.org/2025.tacl-1.64.pdf), PDF pages 11 and 22. All 80 issue cells, all thirteen location rows with flags, edit percentages and the total line agree with the local input transcription. Credit for the underlying observations and summaries remains with the source authors.

## Sequence

The design manifest had SHA-256 bb0cae5f93b111b99d145a9b1d1cabb45a8772585d412a31ce28770b8574d59b. An initial attempted pass halted on the assumption that rounded flag totals agreed with the row icons. The two files included in that digest remain in `attempt/`. The original manifest bytes are preserved as `attempt/ATTEMPT.sha256` with SHA-256 02cef6023498a6d367acdb13236f499b3a8d8c7e77f3bb89fbd2bdc45cad74b5. An intermediate relocation of paths is documented as text. This first attempt was not a successful run. The two assertions of agreement with printed totals became visible diagnostics in `check.py`. The inconsistent human-consensus mark count is 16 of 26. The printed 65 percent implies 17. The four edit numerators, 34, 49, 47 and 47 out of 78, all agree with the published rounded percentages under the specified grouping.

The completed calculation of 15 December 2026 produced `FIRST.sha256` with digest 7bca54d12f875c149a5ac1fc87215c62b0912c59212f0aff09b2f126457dc67c. Both numerical passes were fixed before comparison. The subsequent reconciliation in `verify.py` also checks the deletion results using the separate extremum code. From the directory containing this note run

```sh
python3 -B verify.py ..
```

Here the argument is the directory holding `input/` and `output/`. Both local Python interpreters agree on 18,115 checked entries in 1,565 rows. Comparisons of fractions to printed decimals allow less than 1e-8 absolute error. Primary calculations and all first-pass output files are required.

## Reasoning

For each display the unknown table of hits can be viewed as a vector of up to four counts from zero through three under one sum constraint. With sampling without replacement the possible miss probabilities per entry are multiples of one third, including zero and one. After each display, keep the entire attainable set of vectors of products of these numerators, identifying permutations of their entries. Any future display can be permuted to align with any earlier assignment. Thus taking minima and maxima of the final sum gives sharp endpoints. Only the repeated segment needs special treatment for intact edited outputs. For each language enumerate all 64 binary editor-by-error tables and count editors who edited both positions. Each feasible table for one language is matched to every table for the other with the necessary remaining count. Draws can be coupled across texts without changing the expectation. This argument allows all placements of hits consistent with the recorded totals, including interdependent mistakes.

For one editor the problem-hit fraction is the printed implied numerator divided by 78. At the other extreme, for each row group with arm totals x the smallest possible number of affected problem-language cells hit by anyone is the ceiling of max(x) divided by three. Nest the occupied cells. The largest is the smaller of the cell count and the sum of the arm totals. Spread first hits before adding repeats. These two extremes are also checked independently in the code.

The all-twelve lower endpoints are 22/26 for problem coverage and 20/24 for intact outputs. The upper endpoints reach one. Among 255 fixed pooled panels, 215 permit an expected 95 percent problem-hit rate, 214 permit that rate on intact segments, and none require it on either measure. In 50 panels the unconditional replacement model exceeds the feasible upper bound on problem coverage. With three unmarked reviewers its excess is about 12.82 percentage points. The imposed panels do not establish how often a result would survive adjudication or meet a quality threshold in new prose.

For the quality table, the first pass used signed increases relative to MT and N, with a half-count or third-count envelope on each edited mean. The post-disclosure comparison explicitly enumerates finite endpoints respecting zero and checks the two severity weights that determine the sign on the entire ray. MT is treated as exactly counted. The available margins do not supply a joint distribution over all such comparisons.

