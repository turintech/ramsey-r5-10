CC ?= cc
PYTHON ?= python3

.PHONY: verify verify-large selftest properties check-properties paper clean

# The K149 and K163 colourings: about half a minute in all.
verify: verify/verify verify/enumerate build/r4-15.txt
	$(PYTHON) verify/verify_ramsey.py graph/r5-10.g6 5 10
	$(PYTHON) verify/verify_ramsey.py graph/r5-10.txt 5 10
	./verify/verify 5 10 graph/r5-10.g6
	./verify/enumerate graph/r5-10.txt
	$(PYTHON) verify/verify_ramsey.py graph/r4-15.g6 4 15
	./verify/verify 4 15 graph/r4-15.g6
	./verify/enumerate build/r4-15.txt
	cd graph && sha256sum -c SHA256SUMS

# The K515 and K861 colourings, with verify_par on all cores. A long run: with
# verify_par-as-run.c the blue searches took 1533 s and 521 s on 64 threads of
# an AMD EPYC 7V13 (verify/CHECKS.md).
verify-large: verify/verify_par build/r7-13.txt build/r10-12.txt
	cd graph && sha256sum -c SHA256SUMS
	./verify/verify_par 7 13 build/r7-13.txt
	./verify/verify_par 10 12 build/r10-12.txt

verify/verify: verify/verify.c
	$(CC) -O2 -o $@ $<

verify/enumerate: verify/enumerate.c
	$(CC) -O2 -o $@ $<

verify/verify_par: verify/verify_par.c
	$(CC) -O3 -fopenmp -o $@ $<

# enumerate.c and verify_par.c read the text format: build/r4-15.txt from graph/r4-15.g6, and so on.
build/r%.txt: graph/r%.g6 tools/g6_to_txt.py
	mkdir -p build
	$(PYTHON) tools/g6_to_txt.py $< $(subst -, ,$*) > $@.tmp
	mv $@.tmp $@

selftest:
	$(PYTHON) verify/verify_ramsey.py --selftest
	$(PYTHON) tools/g6_to_txt.py graph/r5-10.g6 5 10 | cmp - graph/r5-10.txt
	@echo "g6_to_txt.py reproduces graph/r5-10.txt"

properties:
	$(PYTHON) tools/properties.py graph/r5-10.txt

check-properties:
	$(PYTHON) tools/properties.py graph/r5-10.txt | diff - tools/expected-properties.txt

paper:
	@command -v latexmk >/dev/null || { echo "make paper needs LaTeX with latexmk; the built PDFs are paper/r510.pdf and paper/ramsey4.pdf"; exit 1; }
	$(PYTHON) tools/properties.py graph/r5-10.txt --write
	cd paper && latexmk -pdf -interaction=nonstopmode r510.tex ramsey4.tex

clean:
	rm -f verify/verify verify/enumerate verify/verify_par
	rm -rf build
	@if command -v latexmk >/dev/null; then cd paper && latexmk -c r510.tex ramsey4.tex; fi
