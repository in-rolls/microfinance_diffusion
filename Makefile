PY = uv run python

.PHONY: all data analysis lint ci-docker

all: data analysis

data:
	$(PY) scripts/download.py

# communication.py takes about eight minutes (two seeds); the rest takes seconds.
analysis:
	$(PY) scripts/centralities.py
	$(PY) scripts/communication.py
	$(PY) scripts/regressions.py
	$(PY) scripts/placebo.py
	$(PY) scripts/panel.py
	$(PY) scripts/figure.py

lint:
	uv run black --check scripts
	uv run isort --check-only scripts
	uv run flake8 scripts

ci-docker:
	docker run --rm -v "$(PWD)":/src -w /src python:3.13-slim sh -c \
		"pip install -q uv && uv sync -q && make lint all"
