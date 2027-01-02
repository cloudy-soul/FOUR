FROM python:3.11-slim
WORKDIR /app
ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt && pip check
ENV HYPOTHESIS_STORAGE_DIRECTORY=/tmp/hypothesis
ENV PYTHONPATH=/app/src:/app
COPY config/ config/
COPY src/ src/
COPY scripts/ scripts/
COPY tests/ tests/
COPY pytest.ini .env.example .
USER 1000:1000
RUN python scripts/check_imports.py && python -m pytest -q -p no:cacheprovider
ENTRYPOINT ["python"]
CMD ["scripts/rank_demo.py"]
