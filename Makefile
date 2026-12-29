PYTHON ?= python3
.PHONY: verify check paper test quantum lean

verify: check test paper

check:
	$(PYTHON) -B scripts/check_artifacts.py

test:
	$(PYTHON) -B checks/verify.py

paper:
	$(PYTHON) -B scripts/build_paper.py

quantum:
	$(PYTHON) -B checks/verify.py --quantum

lean:
	cd lean && lean GraphCore.lean
