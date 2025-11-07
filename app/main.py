from fastapi import FastAPI

from app.routes.reports import router as reports_router

# FastAPI application instance
app = FastAPI(
    title="Market Intelligence AI Agent",
    version="0.1.0",
    description=(
        "Backend service scaffold to collect Wilmington, NC housing market data, "
        "analyze trends, summarize with GPT-4/5, and export a PDF report.\n\n"
        "NOTE: Endpoints currently return mock data. Integrate Zillow and FRED APIs later."
    ),
)

# Mount routers
app.include_router(reports_router, tags=["reports"])  # exposes /report


@app.get("/health")
async def health() -> dict:
    """Simple health check endpoint."""
    return {"status": "ok"}
