# Historical record

**Withdrawn assertion.** The first draft described the February OECD reports as archived. That was incorrect. The earlier values remain available only as numerical transcriptions and indexed excerpts. This folder preserves the record of the correction. Use the [current paper](../paper.pdf), [response](../response.md) and [updated register](../review/sources.md) for the active evidence and conclusions.

The first draft and the immediate revision have separate historical SHA-256 lists. Reconstruct each list by looking up each listed path with a final .txt suffix inside its dated folder first. If that file is absent, use the listed path in the chapter root. [The version test](../test_extension.py) implements that rule for all 10 initial and 27 revised files. This preserves the original code, design, inputs, response and manuscript without copying identical inputs twice.

- [First draft list](first/SHA256SUMS.txt) covers the original exercise and source notes.
- [Revised list](revised/SHA256SUMS.txt) covers the work after the first critique, including the updated country-note release.
- The earlier manuscripts and build scripts retain their historical paths and output conventions. They are included as plain text for scrutiny. The active build uses [the current script](../build-paper.sh).

The joint T2/F2 critique and its script are preserved under [review](../review/). Its T2 portion replays separately. Neither the first draft nor the revision includes a copy or digest of an OECD source PDF.
