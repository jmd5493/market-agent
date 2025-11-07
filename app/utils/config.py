"""Centralized configuration loading for environment variables.

Loads API keys and region from the process environment. The .env file is used
in local development (docker-compose passes it in) but not committed to source.

Provides a `settings` object with attributes accessed by other modules.
"""
from __future__ import annotations
import os
from dataclasses import dataclass


def _get(name: str, default: str | None = None) -> str | None:
    val = os.getenv(name)
    if val is None or val.strip() == "":
        return default
    return val.strip()


@dataclass(slots=True)
class Settings:
    openai_api_key: str | None
    zillow_api_key: str | None
    zillow_api_host: str | None
    zillow_polygon: str | None
    fred_api_key: str | None
    region: str
    log_level: str

    def has_zillow(self) -> bool:
        return bool(self.zillow_api_key and self.zillow_api_host)

    def has_fred(self) -> bool:
        return bool(self.fred_api_key)

    def has_openai(self) -> bool:
        return bool(self.openai_api_key)


def load_settings() -> Settings:
    return Settings(
        openai_api_key=_get("OPENAI_API_KEY"),
        zillow_api_key=_get("ZILLOW_API_KEY"),
        zillow_api_host=_get("ZILLOW_API_HOST"),
        zillow_polygon=_get("ZILLOW_POLYGON"),
        fred_api_key=_get("FRED_API_KEY"),
        region=_get("REGION", "Wilmington, NC") or "Wilmington, NC",
        log_level=_get("LOG_LEVEL", "INFO") or "INFO",
    )


settings = load_settings()
