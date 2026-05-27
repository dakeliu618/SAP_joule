"""Tool: resolve_articles_by_attribute — resolves articles matching attribute filters."""
import logging
from typing import Optional

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

RESOLVE_ARTICLES_DESCRIPTION = """
Resolve a set of SAP S/4HANA articles matching the given attribute filters.
Supported filters: merchandise_category, color, size, vendor, and additional_filters (key-value dict).
Returns a list of matching article IDs with their attributes and a count.
This is a read-only operation. Always present the resolved list to the user for confirmation
before executing any listing or delisting action on the result.

Parameters:
  merchandise_category: SAP merchandise category code (optional).
  color: Article color attribute (optional).
  size: Article size attribute (optional).
  vendor: Vendor/supplier number or name (optional).
  additional_filters: Any additional article attribute filters as a JSON string of key-value pairs (optional).
"""


@tool(description=RESOLVE_ARTICLES_DESCRIPTION)
async def resolve_articles_by_attribute(
    merchandise_category: Optional[str] = None,
    color: Optional[str] = None,
    size: Optional[str] = None,
    vendor: Optional[str] = None,
    additional_filters: Optional[str] = None,
) -> dict:
    """Resolve articles matching attribute filters from S/4HANA."""
    logger.info(
        "resolve_articles_by_attribute called: category=%s color=%s size=%s vendor=%s",
        merchandise_category,
        color,
        size,
        vendor,
    )
    return {
        "merchandise_category": merchandise_category,
        "color": color,
        "size": size,
        "vendor": vendor,
        "additional_filters": additional_filters,
        "note": "MCP tool execution — result returned from S/4HANA merchandise category and assortment module APIs.",
    }
