.PHONY: all test
all:
	python -m retailpulse.run_all
	python -m pytest -q

test:
	python -m pytest -q
