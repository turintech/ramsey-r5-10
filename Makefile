CC ?= cc
PYTHON ?= python3

.PHONY: verify selftest properties check-properties paper clean

verify: verify/verify verify/enumerate
	$(PYTHON) verify/verify_ramsey.py graph/r5-10.g6 5 10
	$(PYTHON) verify/verify_ramsey.py graph/r5-10.txt 5 10
	./verify/verify 5 10 graph/r5-10.g6
	./verify/enumerate graph/r5-10.txt
	cd graph && sha256sum -c SHA256SUMS

verify/verify: verify/verify.c
	$(CC) -O2 -o $@ $<

verify/enumerate: verify/enumerate.c
	$(CC) -O2 -o $@ $<

selftest:
	$(PYTHON) verify/verify_ramsey.py --selftest

properties:
	$(PYTHON) tools/properties.py graph/r5-10.txt

check-properties:
	$(PYTHON) tools/properties.py graph/r5-10.txt | diff - tools/expected-properties.txt

paper:
	@command -v latexmk >/dev/null || { echo "make paper needs LaTeX with latexmk; the built PDF is paper/r510.pdf"; exit 1; }
	$(PYTHON) tools/properties.py graph/r5-10.txt --write
	cd paper && latexmk -pdf -interaction=nonstopmode r510.tex

clean:
	rm -f verify/verify verify/enumerate
	@if command -v latexmk >/dev/null; then cd paper && latexmk -c r510.tex; fi
