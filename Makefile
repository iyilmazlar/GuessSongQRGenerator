.PHONY: help install check format lint test clean run run-legacy

help:
	@echo "Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make check      - Run environment check"
	@echo "  make test       - Run unit tests"
	@echo "  make format     - Format code with black"
	@echo "  make lint       - Run type checking with mypy"
	@echo "  make clean      - Remove generated files"
	@echo "  make run        - Run the card generator (new OOP version)"
	@echo "  make run-legacy - Run the legacy generate_cards.py"

install:
	pip install -r requirements.txt

check:
	python setup_check.py

test:
	pytest tests/ -v

format:
	black src/ main.py generate_cards.py config.py setup_check.py

lint:
	mypy src/ main.py

clean:
	rm -rf output/*.pdf output/*.png output/qrcodes/*.png
	rm -rf __pycache__ .mypy_cache .pytest_cache
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true

run:
	python main.py

run-legacy:
	python generate_cards.py

