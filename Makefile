PYTHON ?= python3

.PHONY: verify test reproduce figures
verify:
	$(PYTHON) scripts/verify.py
test:
	$(PYTHON) -m unittest discover -s tests -v
reproduce:
	$(PYTHON) scripts/reproduce.py --output runs/scheduling
figures:
	$(PYTHON) scripts/reproduce.py --output runs/scheduling-figures --figures
