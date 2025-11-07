"""Data fetching services for Wilmington, NC housing market.

This module will later integrate external APIs:
- Zillow API: for property prices, inventory, and listing trends.
  TODO: Implement function `fetch_zillow_data()` using Zillow endpoints.
- FRED API (Federal Reserve Economic Data): for mortgage rates, economic indicators.
  TODO: Implement function `fetch_fred_series()` for relevant series (e.g., MORTGAGE30US).

For now, we return mocked data to unblock analysis and summary layers.
"""
from datetime import date, timedelta
from typing import Dict, List, Optional, Any
import os
import logging
import httpx

# NOTE: When integrating real APIs, load credentials via python-dotenv from environment.
# Example:
# import os
# ZILLOW_API_KEY = os.getenv("ZILLOW_API_KEY")
# FRED_API_KEY = os.getenv("FRED_API_KEY")


logger = logging.getLogger(__name__)


def _get_env(name: str) -> Optional[str]:
  value = os.getenv(name)
  if value is None or value.strip() == "":
    return None
  return value.strip()


async def fetch_zillow_snapshot(region: str = "Wilmington, NC") -> Optional[Dict[str, Any]]:
  """Fetch a single snapshot of market data from Zillow via RapidAPI.

  Primary: /search_polygon if ZILLOW_POLYGON is provided and ZILLOW_FORCE_SEARCH is not truthy.
  Fallback: /search with location (ZILLOW_LOCATION or REGION or function arg).

  Env keys used:
    ZILLOW_API_KEY, ZILLOW_API_HOST, ZILLOW_POLYGON, ZILLOW_LOCATION, ZILLOW_FORCE_SEARCH
    ZILLOW_STATUS, ZILLOW_OUTPUT, ZILLOW_SORT_SELECTION, ZILLOW_LISTING_TYPE, ZILLOW_DOZ

  Returns aggregated metrics or None if unavailable.
  """
  api_key = _get_env("ZILLOW_API_KEY")
  api_host = _get_env("ZILLOW_API_HOST")
  polygon = _get_env("ZILLOW_POLYGON")
  force_search = (_get_env("ZILLOW_FORCE_SEARCH") or "").lower() in {"1", "true", "yes", "on"}
  # If the polygon was pasted URL-encoded, decode once so httpx encodes it properly.
  if polygon and ("%" in polygon or "+" in polygon):
    try:
      from urllib.parse import unquote_plus
      polygon = unquote_plus(polygon)
    except Exception:
      pass
  if not api_key or not api_host:
    logger.debug("Zillow credentials or host missing; skipping real fetch.")
    return None
  use_polygon = bool(polygon) and not force_search

  url = f"https://{api_host}/search_polygon" if use_polygon else f"https://{api_host}/search"
  headers = {
    "X-RapidAPI-Key": api_key,
    "X-RapidAPI-Host": api_host,
  }
  params = {
    "output": _get_env("ZILLOW_OUTPUT") or "json",
    "status": _get_env("ZILLOW_STATUS") or "forSale",
    "sortSelection": _get_env("ZILLOW_SORT_SELECTION") or "priorityscore",
    "listing_type": _get_env("ZILLOW_LISTING_TYPE") or "by_agent",
    "doz": _get_env("ZILLOW_DOZ") or "any",
  }
  request_mode = "polygon" if use_polygon else "search"
  request_location = None
  if use_polygon:
    params["polygon"] = polygon
  else:
    location = _get_env("ZILLOW_LOCATION") or region or _get_env("REGION") or "Wilmington, NC"
    params["location"] = location
    request_location = location

  try:
    async with httpx.AsyncClient(timeout=15.0) as client:
      if use_polygon:
        logger.info("Requesting Zillow search_polygon (len=%s, status=%s, sort=%s)", len(polygon), params.get("status"), params.get("sortSelection"))
      else:
        logger.info("Requesting Zillow search (location=%s, status=%s, sort=%s)", params.get("location"), params.get("status"), params.get("sortSelection"))
      resp = await client.get(url, headers=headers, params=params)
      if resp.status_code != 200:
        logger.warning("Zillow API non-200 (%s): %s", resp.status_code, resp.text[:200])
        return None
      data = resp.json()
      logger.info("Zillow response received with keys: %s", list(data.keys())[:5])
      listings = data.get("results") or data.get("listings") or []
      if isinstance(listings, list) and listings:
        try:
          first = listings[0]
          logger.info("Zillow first listing keys: %s", list(first.keys())[:15])
        except Exception:
          pass
      if not isinstance(listings, list) or not listings:
        if use_polygon:
          logger.info("Zillow polygon query returned zero listings; region=%s polygon_length=%s", region, len(polygon))
        else:
          logger.info("Zillow search query returned zero listings; location=%s", params.get("location"))
        return None
      # Extract prices with multiple fallbacks
      extracted_prices = []
      for item in listings:
        val = item.get("price")
        if isinstance(val, (int, float)):
          extracted_prices.append(float(val))
          continue
        # Try 'unformattedPrice' or string price like "$399,000"
        sval = item.get("unformattedPrice") or item.get("price")
        if isinstance(sval, str):
          import re
          digits = re.sub(r"[^0-9.]", "", sval)
          if digits:
            try:
              extracted_prices.append(float(digits))
              continue
            except ValueError:
              pass
      # DOM extraction from multiple fields
      dom_values = []
      for item in listings:
        dom = item.get("daysOnZillow")
        if dom is None:
          dom = item.get("doz") or item.get("daysOnZillowRaw")
        if isinstance(dom, str):
          try:
            dom = float(dom)
          except ValueError:
            dom = None
        if isinstance(dom, (int, float)) and dom >= 0:
          dom_values.append(float(dom))
      if not extracted_prices:
        logger.debug("No price fields found in Zillow listings; skipping snapshot")
        return None
      prices_sorted = sorted(extracted_prices)
      mid = len(prices_sorted) // 2
      median_price = (prices_sorted[mid - 1] + prices_sorted[mid]) / 2 if len(prices_sorted) % 2 == 0 else prices_sorted[mid]
      avg_dom = sum(dom_values) / len(dom_values) if dom_values else None
      return {
        "fetched_at": date.today().isoformat(),
        "median_listing_price": median_price,
        "inventory": len(listings),
        "avg_days_on_market": avg_dom,
        "raw_count": len(listings),
        "source": "zillow",
        "request_mode": request_mode,
        "request_location": request_location,
      }
  except Exception as exc:  # pragma: no cover
    logger.warning("Zillow fetch failed: %s", exc)
    return None


def fetch_wilmington_housing_data() -> Dict:
    """Return mocked Wilmington housing market snapshot plus optional real Zillow data.

    If a real Zillow snapshot is available (asynchronously fetched beforehand), caller can merge it.
    This function remains synchronous for compatibility with existing analysis code.
    """
    today = date.today()
    period_days: List[date] = [today - timedelta(days=i) for i in range(0, 30, 5)]

    # Mocked median listing prices (USD) over the last ~30 days
    median_prices = [389000, 391500, 392200, 394100, 395000, 397500]

    # Mocked inventory counts
    inventory_levels = [1250, 1240, 1235, 1220, 1210, 1205]

    # Mocked average days on market
    days_on_market = [42, 43, 41, 40, 39, 38]

    base = {
        "region": "Wilmington, NC",
        "period": f"Last {len(period_days)} days (sampled)",
        "dates": [d.isoformat() for d in period_days],
        "median_listing_price": median_prices,
        "inventory": inventory_levels,
        "avg_days_on_market": days_on_market,
        "sources": ["mock"],
        "mortgage_rate": None,
    }
    # Real-time Zillow snapshot could be merged by the route if available; keep interface flexible.
    return base


async def fetch_fred_mortgage_rate() -> Optional[float]:
  """Fetch latest MORTGAGE30US value from FRED API.

  Returns the most recent numeric rate (annual percentage) or None on failure.
  """
  api_key = _get_env("FRED_API_KEY")
  if not api_key:
    logger.debug("FRED API key missing; skipping mortgage rate fetch")
    return None
  params = {
    "series_id": "MORTGAGE30US",
    "api_key": api_key,
    "file_type": "json",
  }
  url = "https://api.stlouisfed.org/fred/series/observations"
  try:
    async with httpx.AsyncClient(timeout=10.0) as client:
      resp = await client.get(url, params=params)
      if resp.status_code != 200:
        logger.warning("FRED API non-200 (%s): %s", resp.status_code, resp.text[:200])
        return None
      payload = resp.json()
      observations = payload.get("observations", [])
      # Find last observation with a numeric value
      for item in reversed(observations):
        val = item.get("value")
        if val is None or val in (".", ""):
          continue
        try:
          return float(val)
        except ValueError:
          continue
      return None
  except Exception as exc:  # pragma: no cover
    logger.warning("FRED fetch failed: %s", exc)
    return None
