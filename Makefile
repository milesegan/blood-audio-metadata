.PHONY: check
check:
	python3 scripts/check.py

# Repeat the generated cases with an extended, reproducible seed range.
SEEDS ?= 8:64
.PHONY: campaign
campaign:
	blood test --release --tag campaign --seeds $(SEEDS)
