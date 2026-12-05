.PHONY: test figures all clean-figures

test:
	python -m pytest

figures:
	cd research && for e in exp01_salt_collision exp02_avalanche exp04_substitution_gate exp05_mds_gate \
	  exp06_smart_attack exp07_threat_register exp08_workplan_and_history exp09_v0_gate exp10_benchmark; do \
	  echo "== $$e"; python $$e.py || exit 1; done

all: test figures

clean-figures:
	rm -f docs/figures/fig*.png research/results/*.json research/results/*.npy research/results/*.csv
