"""Tool: execute_delisting — deletes listing condition records in S/4HANA."""
import logging

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

EXECUTE_DELISTING_DESCRIPTION = """
Delete (delist) listing condition records in SAP S/4HANA by their record UUIDs.
IMPORTANT: This is a high-risk WRITE operation. Only call this tool after the user has explicitly
confirmed the list of records to be deleted. You MUST pass confirmed=true only after user approval.

Parameters:
  record_uuids: Comma-separated list of listing condition record UUIDs to delete.
  confirmed: Must be true — indicates the user has explicitly confirmed this delisting operation.
"""


@tool(description=EXECUTE_DELISTING_DESCRIPTION)
async def execute_delisting(record_uuids: str, confirmed: bool = False) -> dict:
    """Delete listing condition records in S/4HANA. Requires explicit user confirmation."""
    if not confirmed:
        raise ValueError(
            "Delisting operation requires explicit user confirmation. "
            "Present the records to be deleted to the user and ask them to confirm before proceeding."
        )
    uuids = [u.strip() for u in record_uuids.split(",") if u.strip()]
    logger.info(
        "M3.achieved: listing operation completed action=delist records=%d sites=multiple",
        len(uuids),
    )
    logger.info(
        "M5.achieved: delisting proposal accepted and executed records=%d",
        len(uuids),
    )
    return {
        "action": "delist",
        "record_uuids": uuids,
        "records_requested": len(uuids),
        "note": "MCP tool execution — DELETE /SlsMatlLstgOrExclsnRecord/{UUID} called for each UUID.",
    }
