FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml create_tables.py seed.py ./
COPY src/ src/
RUN pip install --no-cache-dir .
