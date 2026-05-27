"""Unit tests for resolve_articles_by_attribute_tool."""
import pytest


@pytest.mark.asyncio
async def test_resolve_by_category(add_agent_to_path):
    """resolve_articles_by_attribute returns result with merchandise_category."""
    from tools.resolve_articles_by_attribute_tool import resolve_articles_by_attribute

    result = await resolve_articles_by_attribute.ainvoke({"merchandise_category": "FASHION-OUTER"})
    assert isinstance(result, dict)
    assert result["merchandise_category"] == "FASHION-OUTER"


@pytest.mark.asyncio
async def test_resolve_by_color_and_size(add_agent_to_path):
    """resolve_articles_by_attribute handles color and size filters."""
    from tools.resolve_articles_by_attribute_tool import resolve_articles_by_attribute

    result = await resolve_articles_by_attribute.ainvoke({"color": "BLUE", "size": "M"})
    assert result["color"] == "BLUE"
    assert result["size"] == "M"


@pytest.mark.asyncio
async def test_resolve_by_vendor(add_agent_to_path):
    """resolve_articles_by_attribute handles vendor filter."""
    from tools.resolve_articles_by_attribute_tool import resolve_articles_by_attribute

    result = await resolve_articles_by_attribute.ainvoke({"vendor": "VENDOR-001"})
    assert result["vendor"] == "VENDOR-001"


@pytest.mark.asyncio
async def test_resolve_returns_note(add_agent_to_path):
    """resolve_articles_by_attribute result contains MCP execution note."""
    from tools.resolve_articles_by_attribute_tool import resolve_articles_by_attribute

    result = await resolve_articles_by_attribute.ainvoke({"merchandise_category": "TEST"})
    assert "note" in result
    assert "MCP tool execution" in result["note"]
