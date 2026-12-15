# WP01-B · Local replication record

**Research draft 0.2, 15 December 2026.** The full check ran from 05:29:44 to 05:29:51 UTC in a fresh temporary copy of the intended series layout. The local check passed. It used the staged manuscript and code, the pinned inputs and four files from the series checkout. This record covers local verification. Remote publication and download checks are separate.

## Scope and version

The [initial design](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/b10187da0f491a41ffe9c107475e239792e612b1) and [2027 predictions](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/6e5051e052b2dde57a1818ae2b23ab0248787f5a) have separate commit records. The [decision log](response.md) records what earlier results were known at each stage. The enclosing publication commit identifies the final source tree. It had yet to be assigned at verification time.

Each line of [SHA256SUMS](SHA256SUMS) gives the SHA-256 digest and relative path of one distributed file. To avoid a circular reference, the local run fingerprint omits this record, the chapter landing page and the manifest itself. It covers 245 files in path order including the code, protocols, inputs, held-out predictions, internal checks, tables and manuscript.

```sh
grep -vE '  (README\.md|execution\.md)$' SHA256SUMS | shasum -a 256
```

| Item | SHA-256 |
|---|---|
| Run fingerprint | `367b955e066d547879aac23a706f026aae8a2735cf475173e786f94b5fb28a71` |
| [Distributed manuscript](paper.pdf) | `7b57659af0c0e2af9db001ac600c92ff6a1b075b1029ab82922706e235779ad9` |
| [2027 issue manifest](forward/ISSUED.sha256) | `fffef805eec1e9ffad1ca4c9387ed057b8ef7c90da3ddfc58edf838c1de24fc7` |
| [First independent reconstruction](review/SHA256SUMS) | `50e38f1d02577708b574c6a88a1360b15f2c32ebdce06de5c03404755602a0d7` |
| [Second independent reconstruction](review-transfer/SHA256SUMS) | `116945e8a279dfec512dda1e288f486752b5bbe1ff02b43ab32f966de641bccb` |
| [WP01-G frame](../global/data/frame.csv) | `e60cccc0eb94eb3474beb565523802fea29b8558dd0bba16b99bda82918d4ad3` |
| [Series preamble](../../../publications/v02/preamble.tex) | `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3` |

The two other files from the checkout were the [shared source notes](../../../shared/data/README.md) and [source inventory](../../../shared/data/sources.json) for link verification. All local Markdown destinations resolved. The calculation scripts use the [documented extracts](dictionary.tsv). The replay verifies their integrity without fetching external sources.

## Execution

From the chapter directory, the equivalent commands are

```sh
python3 -B verify.py --paper --frame ../global/data/frame.csv
python3 -B forward/score.py
```

Python 3.14.1 on macOS 15.7.4, arm64, with pdfTeX 3.141592653-2.6-1.40.24 from TeX Live 2022. Assertions were enabled. The analysis is deterministic and requires no random seed, package installation, network connection, credentials or paid data access. Python elapsed time and child resource counters for the first command gave 7.58 seconds of wall time, 7.061 seconds of user CPU, 0.470 seconds of system CPU and a maximum resident set of 62,406,656 bytes. These figures cover the local check including compilation. They exclude source collection, development, preparation of the temporary tree and the separate scorer call.

| Check | Outcome |
|---|---|
| Source and design integrity | All 17 stage manifests, both review manifests, the prospective issue, 38 claim records and six geographic rows passed |
| Historical output | 46 CSVs and two TeX inputs matched byte for byte |
| Prospective output | Five CSVs matched byte for byte. Decimal cross-checks covered 464 fits |
| Internal reviews | 33 independent tables regenerated. Comparisons covered 4,842 main rows and, separately, 96 transfer scores, 440 paired losses and 440 mixture rows |
| Manuscript | 42 pages, 478,441 bytes, no reported layout or reference alerts. Embedded build dates can change PDF bytes across compilations |
| Empty scorer | Use, payroll and vacancy outcomes all pending |
| Negative control | Adding a newline to a temporary copy of `tables/ca_transfer.csv` caused the verifier to fail and identify the altered file |

**Interpretation.** Successful replay includes the worse 2026 vacancy forecasts after adding planned use and the failed comparison of industry use plans against an extrapolated national increase. Recovering these results does not resolve the measurement and identification issues. In particular, forty Canadian use cells still rely on a secondary transcription. Both independent implementations were produced within the same AI-assisted project. External review, human source checks and the three future evaluations remain open.
