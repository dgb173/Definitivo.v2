FROM mcr.microsoft.com/playwright/python:v1.46.0-jammy

# Prevent Python from writing .pyc files and enable unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install Python dependencies first (better layer caching)
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . /app

# Expose Flask port
EXPOSE 5000

# Health-related environment (optional)
ENV PORT=5000 \
    PYTHONIOENCODING=utf-8

# Gunicorn for production serving
CMD ["gunicorn", "-w", "2", "--threads", "4", "--timeout", "300", "-b", "0.0.0.0:5000", "app:app"]
