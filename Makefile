PYTHON ?= python3
.PHONY: verify check paper test quantum

verify: check test paper

check:
	$(PYTHON) -B scripts/check_artifacts.py

test:
	$(PYTHON) -B checks/verify.py

paper:
	$(PYTHON) -B scripts/build_paper.py

quantum:
	$(PYTHON) -B checks/verify.py --quantum
