# Market Intelligence AI Agent - FastAPI Dockerfile
# Includes libraries required by WeasyPrint for PDF generation.

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Minimal system dependencies for current API runtime.
# NOTE: WeasyPrint full PDF support requires additional libraries (cairo, pango, gdk-pixbuf, etc.).
#       These will be added later when the /report/pdf endpoint is implemented.
RUN apt-get update \
     && apt-get install -y --no-install-recommends \
         build-essential \
         libffi-dev \
         libcairo2 \
         libpango-1.0-0 \
         libpangocairo-1.0-0 \
         libgdk-pixbuf-2.0-0 \
         libfreetype6 \
         libharfbuzz0b \
         fonts-liberation \
     && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
