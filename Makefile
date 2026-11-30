.PHONY: install test lint format run api docker-up docker-down docker-build clean

# ── Python ────────────────────────────────────────────────────────────────────

install:
	pip install --upgrade pip
	pip install -r requirements.txt

test:
	pytest --cov=src --cov=agent --cov-report=term-missing -v

lint:
	ruff check .
	black --check .

format:
	black .
	ruff check --fix .

# ── Application ───────────────────────────────────────────────────────────────

run:
	streamlit run app.py --server.port 8501

api:
	uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

# ── Docker ────────────────────────────────────────────────────────────────────

docker-build:
	docker build --target runtime -t frankenstein-lingua:latest .

docker-up:
	docker compose up -d

docker-down:
	docker compose down

# ── Misc ──────────────────────────────────────────────────────────────────────

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	rm -f .coverage coverage.xml
