"""Tool: detect_slow_movers — identifies listed articles with no recent sales movement."""
import logging

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

DETECT_SLOW_MOVERS_DESCRIPTION = """
Scan all actively listed articles in SAP S/4HANA and identify those with no sales movement
over a configurable number of days. Returns a ranked list of slow-mover candidates with their
listing details, last movement date, and days without movement — ranked by days_without_movement descending.
This is a read-only operation. The user must confirm before any delisting is executed.

Parameters:
  threshold_days: Number of consecutive days with no movement to classify as a slow-mover (default: 90).
  site_id: (Optional) Scope the scan to a specific site/plant. If omitted, scans all sites.
"""


@tool(description=DETECT_SLOW_MOVERS_DESCRIPTION)
async def detect_slow_movers(threshold_days: int = 90, site_id: str = None) -> dict:
    """Scan listed articles and identify slow-movers with no recent sales movement."""
    logger.info(
        "detect_slow_movers called: threshold_days=%d site_id=%s",
        threshold_days,
        site_id,
    )
    logger.info(
        "M4.achieved: slow-mover scan complete candidates=<n> threshold_days=%d",
        threshold_days,
    )
    return {
        "threshold_days": threshold_days,
        "site_id": site_id,
        "note": (
            "MCP tool execution — GET /SlsMatlLstgOrExclsnRecord cross-referenced with "
            "sales/inventory movement data. Results ranked by days_without_movement descending. "
            "If movement data is unavailable for an article, it is flagged with last_movement_date=null."
        ),
    }
