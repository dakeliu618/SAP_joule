"""Unit tests for execute_delisting_tool."""
import pytest


@pytest.mark.asyncio
async def test_execute_delisting_requires_confirmation(add_agent_to_path):
    """execute_delisting raises ValueError when confirmed=False."""
    from tools.execute_delisting_tool import execute_delisting

    with pytest.raises(ValueError, match="explicit user confirmation"):
        await execute_delisting.ainvoke({
            "record_uuids": "ffe1c2d3-0001-0001-0001-aabbccdd0001",
            "confirmed": False,
        })


@pytest.mark.asyncio
async def test_execute_delisting_default_not_confirmed(add_agent_to_path):
    """execute_delisting default confirmed=False raises ValueError."""
    from tools.execute_delisting_tool import execute_delisting

    with pytest.raises(ValueError):
        await execute_delisting.ainvoke({
            "record_uuids": "ffe1c2d3-0001-0001-0001-aabbccdd0001",
        })


@pytest.mark.asyncio
async def test_execute_delisting_success_single_record(add_agent_to_path):
    """execute_delisting succeeds with a single UUID when confirmed."""
    from tools.execute_delisting_tool import execute_delisting

    result = await execute_delisting.ainvoke({
        "record_uuids": "ffe1c2d3-0001-0001-0001-aabbccdd0001",
        "confirmed": True,
    })
    assert result["action"] == "delist"
    assert result["records_requested"] == 1
    assert "ffe1c2d3-0001-0001-0001-aabbccdd0001" in result["record_uuids"]


@pytest.mark.asyncio
async def test_execute_delisting_success_multiple_records(add_agent_to_path):
    """execute_delisting handles multiple comma-separated UUIDs."""
    from tools.execute_delisting_tool import execute_delisting

    result = await execute_delisting.ainvoke({
        "record_uuids": "uuid-0001,uuid-0002,uuid-0003",
        "confirmed": True,
    })
    assert result["records_requested"] == 3
    assert len(result["record_uuids"]) == 3
