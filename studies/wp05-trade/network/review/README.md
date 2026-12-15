# T3 internal review and exact replay

Read the [memo](review.md), [source audit](sources.md) and [record of prior exposure](preread.md). The independently constructed interval witnesses and economic tests use the same source aggregates and scenario assumptions as T3. The reviewer saw the design and inherited some results. There was no human referee, fresh estimation sample or independent access to microdata.

From this directory run the following with Python 3.10 or newer, standard library only. Assertions must remain enabled. The script finds the nearest ancestor holding margins.csv or accepts the network directory as its sole argument.

~~~sh
python3 -B verify.py
~~~

[First-pass files](FIRST.sha256) record hashes of the independent reconstruction and criteria frozen before reading the paper and solver. This is an internal record without an external timestamp. The [target identifiers](target-fingerprints.txt) identify the reviewed version for historical comparison and are not a validation manifest for later editorial revisions.

|Program|Scope|Expected output|
|---|---|---|
|[independent.py](independent.py)|Uses the four original T3 source extracts plus documented external summary values|[Initial run](arithmetic.txt)|
|[compare.py](compare.py)|After reading the draft, matches the 14 derived numeric CSVs using the first reconstruction|[All rows](comparison.txt)|
|[reverse.py](reverse.py)|Adds separately transcribed affiliate activity totals and all named host columns|[New empirical intervals](reverse_bounds.csv)|
|[contracts.py](contracts.py)|Tests voluntary adoption by market, shared profit incentives and perturbations|[Scenario results](contracts.txt)|

[verify.py](verify.py) reads all files without writing into the target. It compares each replay with its archive, checks the search-log counts and validates both manifests. [contracts.tex](contracts.tex) is a one-page optional appendix for the series preamble. The initial temporary TeX wrapper misinterpreted an escape in the document terminator. A literal terminator fixed it. No data or calculation changed.
