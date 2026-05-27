"""Unit tests for execute_listing_tool."""
import pytest


@pytest.mark.asyncio
async def test_execute_listing_requires_confirmation(add_agent_to_path):
    """execute_listing raises ValueError when confirmed=False."""
    from tools.execute_listing_tool import execute_listing

    with pytest.raises(ValueError, match="explicit user confirmation"):
        await execute_listing.ainvoke({
            "article_ids": "ART-1234",
            "site_ids": "STORE01",
            "valid_from": "2026-01-01",
            "confirmed": False,
        })


@pytest.mark.asyncio
async def test_execute_listing_default_not_confirmed(add_agent_to_path):
    """execute_listing default confirmed=False raises ValueError."""
    from tools.execute_listing_tool import execute_listing

    with pytest.raises(ValueError):
        await execute_listing.ainvoke({
            "article_ids": "ART-1234",
            "site_ids": "STORE01",
            "valid_from": "2026-01-01",
        })


@pytest.mark.asyncio
async def test_execute_listing_success_with_confirmation(add_agent_to_path):
    """execute_listing succeeds and returns correct article/site counts when confirmed."""
    from tools.execute_listing_tool import execute_listing

    result = await execute_listing.ainvoke({
        "article_ids": "ART-1234,ART-5678",
        "site_ids": "STORE01,STORE02",
        "valid_from": "2026-01-01",
        "confirmed": True,
    })
    assert result["action"] == "list"
    assert result["records_requested"] == 4  # 2 articles × 2 sites
    assert "ART-1234" in result["article_ids"]
    assert "STORE01" in result["site_ids"]


@pytest.mark.asyncio
async def test_execute_listing_with_valid_to(add_agent_to_path):
    """execute_listing accepts optional valid_to parameter."""
    from tools.execute_listing_tool import execute_listing

    result = await execute_listing.ainvoke({
        "article_ids": "ART-0001",
        "site_ids": "STORE01",
        "valid_from": "2026-01-01",
        "valid_to": "2026-12-31",
        "confirmed": True,
    })
    assert result["valid_to"] == "2026-12-31"
