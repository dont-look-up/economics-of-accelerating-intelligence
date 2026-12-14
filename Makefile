.PHONY: test smoke verify
test:
	python3 -m unittest discover -s tests -v
smoke: test
	python3 src/demo.py
verify: smoke
	shasum -a 256 -c results/SHA256SUMS

.PHONY: series paper
series: verify
	python3 series/reviews/check_pilot.py
	python3 series/data/check.py
	cd series/replication && python3 test_audit.py && python3 audit.py | diff -u checks.json -
	python3 studies/wp01-measurement/check.py
	cd studies/wp02-hiring && python3 analyze.py && python3 -m unittest && shasum -a 256 -c SHA256SUMS
	cd studies/wp02-hiring/international && python3 check.py && shasum -a 256 -c SHA256SUMS
	cd studies/wp03-speed && python3 speed.py && python3 decomposition.py && python3 -m unittest
	cd studies/wp05-trade && python3 synthetic.py && python3 -m unittest && shasum -a 256 -c SHA256SUMS
	cd studies/wp04-distribution && python3 distribution.py && python3 -m unittest && shasum -a 256 -c SHA256SUMS
	cd studies/wp06-fiscal && python3 -m unittest && python3 fiscal.py
	python3 studies/wp07-innovation/verify.py
	python3 studies/wp08-policy/policy.py
	node synthesis/test_explorer.js
	shasum -a 256 -c series/SHA256SUMS

paper:
	python3 publications/build.py build
