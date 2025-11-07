"""PDF generation utility using WeasyPrint.

Converts an HTML template populated with market data into a PDF byte stream.
This implementation uses Jinja2 for templating and WeasyPrint for HTML->PDF.
"""
from __future__ import annotations
from pathlib import Path
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML

TEMPLATE_DIR = Path("app/templates")
TEMPLATE_NAME = "report_template.html"

_env: Environment | None = None


def _get_env() -> Environment:
    """Create (singleton) Jinja2 environment.

    Autoescape HTML. Extend filters (e.g., number formatting) as needed later.
    """
    global _env
    if _env is None:
        _env = Environment(
            loader=FileSystemLoader(str(TEMPLATE_DIR)),
            autoescape=select_autoescape(["html", "xml"]),
        )
    return _env


def render_html(context: Dict[str, Any]) -> str:
    """Render the HTML template with context via Jinja2."""
    env = _get_env()
    try:
        template = env.get_template(TEMPLATE_NAME)
    except Exception:
        return "<html><body><p>Template missing.</p></body></html>"
    return template.render(**context)


def generate_pdf(context: Dict[str, Any]) -> bytes:
    """Generate PDF bytes using WeasyPrint.

    Returns raw PDF bytes suitable for an HTTP response with media_type="application/pdf".
    """
    html_content = render_html(context)
    pdf_bytes = HTML(string=html_content, base_url=str(TEMPLATE_DIR)).write_pdf()
    return pdf_bytes
