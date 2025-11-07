from fastapi import APIRouter
from fastapi.responses import Response

from app.services.data_fetch import (
    fetch_wilmington_housing_data,
    fetch_zillow_snapshot,
    fetch_fred_mortgage_rate,
)
from app.services.analyze import analyze_market_trends
from app.services.summarize import generate_summary
from app.utils.pdf_generator import generate_pdf

router = APIRouter()


@router.get("/report")
async def generate_report():
    """Return mock Wilmington, NC market data, simple analysis, and a fake summary.

    TODO:
    - Replace data_fetch with Zillow and FRED API calls.
    - Replace generate_summary with OpenAI GPT-4/5 integration.
    - Add a separate endpoint to return a PDF report using WeasyPrint.
    """
    # 1) Fetch data (mock for now)
    data = fetch_wilmington_housing_data()
    # Attempt real Zillow snapshot (non-blocking fallback). If successful, append latest point.
    zillow = await fetch_zillow_snapshot(region=data["region"])
    fred_rate = await fetch_fred_mortgage_rate()
    if zillow and isinstance(zillow, dict):
        price = zillow.get("median_listing_price")
        inv = zillow.get("inventory")
        dom = zillow.get("avg_days_on_market")
        # Relaxed rule: append if price + inventory present; fallback DOM to last known if missing
        if price is not None and inv is not None:
            today = zillow.get("fetched_at")
            data["dates"].append(today)
            data["median_listing_price"].append(price)
            data["inventory"].append(inv)
            dom_value = dom if dom is not None else data["avg_days_on_market"][-1]
            data["avg_days_on_market"].append(dom_value)
            data["sources"].append("zillow")
    if fred_rate is not None:
        data["mortgage_rate"] = fred_rate
        data["sources"].append("fred")

    # 2) Analyze trends (simple calculations)
    analysis = analyze_market_trends(data)

    # 3) Summarize insights (fake summary string for now)
    summary = generate_summary(data, analysis)

    return {
        "region": data.get("region"),
        "period": data.get("period"),
        "data": data,
        "analysis": analysis,
        "summary": summary,
        "zillow_snapshot": zillow,
    }


@router.get("/report/pdf")
async def generate_report_pdf():
    """Return a mock HTML-as-PDF response for the Wilmington market report.

    NOTE:
    - This is a stub. It currently returns HTML bytes with a text/html media type.
    - When WeasyPrint is enabled, switch to true PDF bytes and media_type="application/pdf".
    - The data and analysis are identical to the JSON endpoint above.
    """
    # 1) Fetch data (mock for now)
    data = fetch_wilmington_housing_data()
    zillow = await fetch_zillow_snapshot(region=data["region"])
    fred_rate = await fetch_fred_mortgage_rate()
    if zillow and isinstance(zillow, dict):
        price = zillow.get("median_listing_price")
        inv = zillow.get("inventory")
        dom = zillow.get("avg_days_on_market")
        if price is not None and inv is not None:
            today = zillow.get("fetched_at")
            data["dates"].append(today)
            data["median_listing_price"].append(price)
            data["inventory"].append(inv)
            dom_value = dom if dom is not None else data["avg_days_on_market"][-1]
            data["avg_days_on_market"].append(dom_value)
            data["sources"].append("zillow")
    if fred_rate is not None:
        data["mortgage_rate"] = fred_rate
        data["sources"].append("fred")

    # 2) Analyze trends (simple calculations)
    analysis = analyze_market_trends(data)

    # 3) Summarize insights (fake summary string for now)
    summary = generate_summary(data, analysis)

    # 4) Prepare context for Jinja2 template
    price_rows = list(zip(data.get("dates", []), data.get("median_listing_price", [])))

    context = {
        "period": data.get("period"),
        "price_rows": price_rows,
        "inventory_latest": analysis.get("inventory_current"),
        "dom_current": analysis.get("dom_current"),
        "summary": summary,
        "mortgage_rate": data.get("mortgage_rate"),
        "sources": ", ".join(sorted(set(data.get("sources", [])))),
        "updated_at": zillow.get("fetched_at") if zillow else None,
    }

    # Generate real PDF bytes via WeasyPrint utility
    pdf_bytes = generate_pdf(context)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline; filename=\"wilmington-market-report.pdf\""},
    )
