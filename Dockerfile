# Multi-stage lightweight Python Dockerfile for Indian Citizen Legal Rights Assistant
FROM python:3.11-slim AS builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Final runtime image
FROM python:3.11-slim

WORKDIR /app

# Copy installed python packages from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV APP_ENV=production

# Copy application source code and data
COPY app/ ./app/
COPY data/ ./data/
COPY scripts/ ./scripts/

# Ingest statutory sources and build search indexes during build
RUN python -m scripts.ingest_sources && python -m scripts.build_indexes

# Expose default port
EXPOSE 8000

# Start FastAPI server
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
