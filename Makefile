.PHONY: verify dev evaluate audit secrets
verify:
	uv sync --locked
	uv pip check
	uv run --locked ruff format --check .
	uv run --locked ruff check .
	uv run --locked pyright
	uv run --locked pytest -q --cov --cov-report=term-missing --cov-report=json:.coverage.json
	python3 -c "import json; print('Branch coverage', json.load(open('.coverage.json'))['totals']['percent_branches_covered'])"
dev:
	uv run --locked python scripts/local.py
evaluate:
	uv run --locked python evals/synthetic.py --out artifacts/latest
audit:
	@set -e; f=$$(mktemp); trap 'rm -f "$$f"' EXIT; uv export --locked --no-dev --no-hashes --no-emit-project > "$$f"; uvx pip-audit==2.10.1 -r "$$f" --no-deps --disable-pip
secrets:
	gitleaks detect --redact
	gitleaks protect --staged --redact
