# The initial international edition

[Public snapshot](https://github.com/dont-look-up/economics-of-accelerating-intelligence/tree/a2d4e177938db6bc924cb80f75a5b001b498e5e6) · [46-page volume](../../publications/Research-0.1.pdf) · [Original checksums](../../series/SHA256SUMS) · [Verification record](../../series/verification.txt)

This edition introduced the eight questions and a first set of research notes. At that stage several examples were mathematical demonstrations. Their scope is unchanged. For the current studies use the [main index](../../README.md).

## Exact recovery

Run from the repository root. The destination must be new. This procedure works without Git or the network.

    python3 -B series/v02/legacy.py --export build/edition-0.1
    (cd build/edition-0.1 && make series)

The [11 superseded navigation and build files](navigation.json) are stored as UTF-8 strings keyed by their original paths. The other 98 files still live in their original places. The verifier assembles the entire tree in memory, verifies the original SHA-256 manifest and calculates the Git tree object recursively including the two files excluded from that manifest. The expected object is `958bc0f6494c13956e1b1c0477c4683016fc8be8`. This also checks exact file names and modes. All 109 paths had mode 100644.

Local and public commit objects have distinct parent histories. Their file trees agree. The permanent link above identifies the public edition. The root `series/SHA256SUMS` belongs to 0.1. Run the original direct manifest check only in a restored 0.1 checkout.
