.PHONY: test detect gate discover clean

test:
	python3 -m pytest tests -q

detect:
	python3 -m darkfinity.cli detect . --json

gate:
	python3 -m darkfinity.cli gate . --json || true

discover:
	python3 -m darkfinity.cli discover --max-length 2

clean:
	rm -rf build dist *.egg-info .pytest_cache
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
