"""Unit tests for detect_slow_movers_tool."""
import pytest


@pytest.mark.asyncio
async def test_detect_slow_movers_default_threshold(add_agent_to_path):
    """detect_slow_movers uses default threshold of 90 days."""
    from tools.detect_slow_movers_tool import detect_slow_movers

    result = await detect_slow_movers.ainvoke({})
    assert isinstance(result, dict)
    assert result["threshold_days"] == 90


@pytest.mark.asyncio
async def test_detect_slow_movers_custom_threshold(add_agent_to_path):
    """detect_slow_movers accepts a custom threshold."""
    from tools.detect_slow_movers_tool import detect_slow_movers

    result = await detect_slow_movers.ainvoke({"threshold_days": 30})
    assert result["threshold_days"] == 30


@pytest.mark.asyncio
async def test_detect_slow_movers_with_site_filter(add_agent_to_path):
    """detect_slow_movers scopes scan to a specific site when provided."""
    from tools.detect_slow_movers_tool import detect_slow_movers

    result = await detect_slow_movers.ainvoke({"threshold_days": 60, "site_id": "STORE01"})
    assert result["site_id"] == "STORE01"
    assert result["threshold_days"] == 60


@pytest.mark.asyncio
async def test_detect_slow_movers_is_readonly(add_agent_to_path):
    """detect_slow_movers is a read-only operation — no write side effects."""
    from tools.detect_slow_movers_tool import detect_slow_movers

    result = await detect_slow_movers.ainvoke({"threshold_days": 90})
    # Result must not contain any action key indicating a write
    assert "action" not in result
    assert "note" in result
    assert "MCP tool execution" in result["note"]
