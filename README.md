# Market Intelligence AI Agent

Backend service to collect Wilmington, NC housing market data, analyze trends, summarize with GPT-4/5, and export a PDF report.

## What it does
- Gathers market data (Zillow/FRED – placeholders for now)
- Analyzes price, inventory, and days-on-market trends
- Generates a human-readable summary (mock for now)
- Prepares a report (HTML now; PDF later via WeasyPrint)

## Project structure
```
app/
  main.py                # FastAPI app bootstrap and /health
  routes/
    reports.py           # /report JSON + /report/pdf (stub)
  services/
    data_fetch.py        # Mock Wilmington data (TODO: Zillow, FRED)
    analyze.py           # Trend calculations via pandas
    summarize.py         # Mock narrative (TODO: OpenAI GPT-4/5)
  utils/
    pdf_generator.py     # Render HTML and (later) generate PDFs
  templates/
    report_template.html # Report layout (Jinja2-ready)
```

## Endpoints
- GET `/health` – liveness check
- GET `/report` – returns JSON: { data, analysis, summary }
- GET `/report/pdf` – returns a generated PDF (application/pdf)

## Run locally

Option A: Docker Compose (recommended for K8s parity)
```bash
# Build image and start the app with live reload
# Exposes http://localhost:8000
# Uses .env if present

docker compose up --build
```

Option B: Python virtualenv
```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Then open:
- http://localhost:8000/health
- http://localhost:8000/report
- http://localhost:8000/report/pdf (mock HTML; real PDF later)

## Configuration
- Copy `.env.example` to `.env` and add keys when integrating real providers:
  - `OPENAI_API_KEY`, `ZILLOW_API_KEY`, `FRED_API_KEY`

## Next steps
- Implement Zillow and FRED clients in `services/data_fetch.py`
- Replace mock summary with OpenAI in `services/summarize.py`
- Switch `utils/pdf_generator.py` to WeasyPrint and update `/report/pdf` to return `application/pdf`
- Add liveness/readiness probes and container hardening for production
