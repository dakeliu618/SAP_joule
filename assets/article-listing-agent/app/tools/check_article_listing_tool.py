"""Tool: check_article_listing — validates article listing status at a site."""
import logging
from typing import Optional

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

CHECK_ARTICLE_LISTING_DESCRIPTION = """
Check whether a specific article is listed at a site in SAP S/4HANA.
Returns: listing status (listed/not listed), assortment module name, listing start date,
listing end date, and the site(s) where the article is active.
This is a read-only operation — no data is modified.

Parameters:
  article_id: The S/4HANA article/product number to check.
  site_id: (Optional) The site/plant ID to scope the check. If omitted, returns all sites.
"""


@tool(description=CHECK_ARTICLE_LISTING_DESCRIPTION)
async def check_article_listing(article_id: str, site_id: Optional[str] = None) -> dict:
    """Check whether an article is listed at a site."""
    logger.info("check_article_listing called: article_id=%s site_id=%s", article_id, site_id)
    # Executed via MCP tools at runtime — this stub is replaced by get_mcp_tools() wiring.
    # The agent calls the MCP-exposed tools (assortment module + listing condition records)
    # to retrieve live data from S/4HANA.
    return {
        "article_id": article_id,
        "site_id": site_id,
        "note": "MCP tool execution — result returned from S/4HANA assortment module and listing condition record APIs.",
    }
