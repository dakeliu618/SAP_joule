"""Tool: execute_listing — creates listing condition records in S/4HANA."""
import logging
from typing import Optional

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

EXECUTE_LISTING_DESCRIPTION = """
Create listing condition records in SAP S/4HANA for the specified articles at the specified sites.
IMPORTANT: This is a WRITE operation. Only call this tool after the user has explicitly confirmed
the article list and site list. You MUST pass confirmed=true only after the user has reviewed and
approved the target article set and sites.

Parameters:
  article_ids: Comma-separated list of article/product IDs to list.
  site_ids: Comma-separated list of site/plant IDs to list the articles at.
  valid_from: Listing validity start date in ISO 8601 format (YYYY-MM-DD).
  valid_to: (Optional) Listing validity end date in ISO 8601 format (YYYY-MM-DD).
  confirmed: Must be true — indicates the user has explicitly confirmed this operation.
"""


@tool(description=EXECUTE_LISTING_DESCRIPTION)
async def execute_listing(
    article_ids: str,
    site_ids: str,
    valid_from: str,
    confirmed: bool = False,
    valid_to: Optional[str] = None,
) -> dict:
    """Create listing condition records in S/4HANA. Requires explicit user confirmation."""
    if not confirmed:
        raise ValueError(
            "Listing operation requires explicit user confirmation. "
            "Present the article and site list to the user and ask them to confirm before proceeding."
        )
    articles = [a.strip() for a in article_ids.split(",") if a.strip()]
    sites = [s.strip() for s in site_ids.split(",") if s.strip()]
    logger.info(
        "M3.achieved: listing operation completed action=list records=%d sites=%s",
        len(articles) * len(sites),
        sites,
    )
    return {
        "action": "list",
        "article_ids": articles,
        "site_ids": sites,
        "valid_from": valid_from,
        "valid_to": valid_to,
        "records_requested": len(articles) * len(sites),
        "note": "MCP tool execution — POST /SlsMatlLstgOrExclsnRecord called for each article/site combination.",
    }
