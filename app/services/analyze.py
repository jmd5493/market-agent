"""Basic analysis routines for market data.

Uses pandas for simple descriptive statistics and changes over time.
"""
from __future__ import annotations
from typing import Dict, Any

import pandas as pd


def _percent_change(series: pd.Series) -> float:
    if len(series) < 2:
        return 0.0
    start, end = series.iloc[0], series.iloc[-1]
    if start == 0:
        return 0.0
    return round(((end - start) / start) * 100.0, 2)


def analyze_market_trends(data: Dict[str, Any]) -> Dict[str, Any]:
    """Compute simple trend metrics from mocked data.

    Expected `data` keys: dates, median_listing_price, inventory, avg_days_on_market
    """
    df = pd.DataFrame(
        {
            "date": data.get("dates", []),
            "median_price": data.get("median_listing_price", []),
            "inventory": data.get("inventory", []),
            "dom": data.get("avg_days_on_market", []),
        }
    )

    # Convert to appropriate types if needed
    df["median_price"] = pd.to_numeric(df["median_price"], errors="coerce")
    df["inventory"] = pd.to_numeric(df["inventory"], errors="coerce")
    df["dom"] = pd.to_numeric(df["dom"], errors="coerce")

    price_change_pct = _percent_change(df["median_price"]) if not df.empty else 0.0
    inventory_change_pct = _percent_change(df["inventory"]) if not df.empty else 0.0
    dom_change_pct = _percent_change(df["dom"]) if not df.empty else 0.0

    return {
        "observations": int(len(df)),
        "median_price_current": float(df["median_price"].iloc[-1]) if not df.empty else None,
        "inventory_current": float(df["inventory"].iloc[-1]) if not df.empty else None,
        "dom_current": float(df["dom"].iloc[-1]) if not df.empty else None,
        "median_price_change_pct": price_change_pct,
        "inventory_change_pct": inventory_change_pct,
        "dom_change_pct": dom_change_pct,
        "mortgage_rate_current": data.get("mortgage_rate"),
    }
