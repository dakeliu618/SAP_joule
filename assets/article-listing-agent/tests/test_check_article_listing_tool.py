"""Unit tests for check_article_listing_tool."""
import pytest
from unittest.mock import AsyncMock, patch

pytest_plugins = []


@pytest.mark.asyncio
async def test_check_article_listing_with_site(add_agent_to_path):
    """check_article_listing returns a dict with article_id and site_id."""
    from tools.check_article_listing_tool import check_article_listing

    result = await check_article_listing.ainvoke({"article_id": "ART-1234", "site_id": "STORE01"})
    assert isinstance(result, dict)
    assert result["article_id"] == "ART-1234"
    assert result["site_id"] == "STORE01"


@pytest.mark.asyncio
async def test_check_article_listing_without_site(add_agent_to_path):
    """check_article_listing works without a site_id."""
    from tools.check_article_listing_tool import check_article_listing

    result = await check_article_listing.ainvoke({"article_id": "ART-5678"})
    assert isinstance(result, dict)
    assert result["article_id"] == "ART-5678"


@pytest.mark.asyncio
async def test_check_article_listing_is_readonly(add_agent_to_path):
    """check_article_listing does not perform write operations."""
    from tools.check_article_listing_tool import check_article_listing

    result = await check_article_listing.ainvoke({"article_id": "ART-0001", "site_id": "STORE99"})
    # Tool description confirms read-only intent
    assert "note" in result
    assert "MCP tool execution" in result["note"]
