# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY d2c/config/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY d2c/ /app/d2c/

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "d2c.api.main:app", "--host", "0.0.0.0", "--port", "8000"] 