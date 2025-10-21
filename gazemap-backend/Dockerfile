# GazeMap Backend Dockerfile
# Optimized for ARM64 with system dependencies

FROM python:3.11

# Install minimal system dependencies for PostgreSQL and other libraries
RUN apt-get update && apt-get install -y \
    curl \
    libpq-dev \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create application user for security
RUN useradd --create-home --shell /bin/bash --user-group --uid 1001 app \
    && mkdir -p /app \
    && chown -R app:app /app

# Set working directory
WORKDIR /app

# Copy requirements from current directory
COPY requirements.txt .

# Install remaining dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY api /app/api
COPY database /app/database
COPY migrations /app/migrations
COPY services /app/services
COPY tests /app/tests

# Change ownership of application files to app user
RUN chown -R app:app /app

# Switch to non-root user
USER app

# Expose the port the application will run on
EXPOSE 8000

# Health check configuration
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command to run the application
CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "api.main:app", "--bind", "0.0.0.0:8000", "--log-level", "debug"]