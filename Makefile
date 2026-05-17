.PHONY: test coverage lint format type-check check install dev clean

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/

coverage:
	pytest tests/ --cov=src --cov-report=html --cov-report=term-missing --cov-fail-under=85

lint:
	ruff check src/ tests/

format:
	black src/ tests/
	ruff check --fix src/ tests/

type-check:
	mypy src/ tests/

check: lint type-check coverage
	@echo "✓ All checks passed"

clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache/ .coverage htmlcov/ .mypy_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
