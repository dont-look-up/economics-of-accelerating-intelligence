.PHONY: test smoke verify
test:
	python3 -m unittest discover -s tests -v
smoke: test
	python3 src/demo.py
verify: smoke
	shasum -a 256 -c results/SHA256SUMS
