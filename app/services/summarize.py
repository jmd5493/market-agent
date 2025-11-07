"""Summary generation service.

Replace mock implementation with OpenAI GPT-4/5 when ready.
"""
from __future__ import annotations
from typing import Dict, Any

# Recommended later:
# from openai import OpenAI
# import os
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_summary(data: Dict[str, Any], analysis: Dict[str, Any]) -> str:
    """Return a human-readable summary for now (mocked).

    TODO: Replace with a call to OpenAI's Chat Completions or Responses API, e.g.:
        prompt = f"Summarize the Wilmington housing market given: {data} and {analysis}"
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content
    """
    region = data.get("region", "the region")
    price_change = analysis.get("median_price_change_pct", 0.0)
    inventory_change = analysis.get("inventory_change_pct", 0.0)
    dom_change = analysis.get("dom_change_pct", 0.0)

    direction = lambda x: "up" if x >= 0 else "down"

    mortgage_note = ""
    mr = analysis.get("mortgage_rate_current") or data.get("mortgage_rate")
    if isinstance(mr, (int, float)):
        mortgage_note = f" The current 30-year fixed mortgage rate is {mr:.2f}% which may influence buyer affordability and demand."

    return (
        f"In {region}, median listing prices are {direction(price_change)} {abs(price_change)}% "
        f"over the sampled period. Inventory moved {direction(inventory_change)} by "
        f"{abs(inventory_change)}%, while days on market trended {direction(dom_change)} by "
        f"{abs(dom_change)}%." + mortgage_note + " Overall, conditions appear stable with gradual shifts."
    )
