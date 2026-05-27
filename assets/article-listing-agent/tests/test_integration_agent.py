"""Integration test — end-to-end agent flow with real LLM, mock MCP tools."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.messages import AIMessage


@pytest.mark.asyncio
async def test_agent_listing_status_query(add_agent_to_path):
    """End-to-end: user asks listing status → agent returns structured response (mock LLM + mock MCP)."""
    mock_ai_response = AIMessage(
        content=(
            "Article ART-1234 is currently listed at site STORE01. "
            "It is part of assortment module ASSTMT-CORE-DE (Core Assortment Germany). "
            "The listing is valid from 2023-01-01 with no end date."
        )
    )

    mock_llm = AsyncMock()
    mock_llm.bind_tools = MagicMock(return_value=mock_llm)
    mock_llm.ainvoke = AsyncMock(return_value=mock_ai_response)

    with patch("langchain_litellm.ChatLiteLLM", return_value=mock_llm):
        from agent import SampleAgent

        agent = SampleAgent()
        response = await agent.invoke(
            query="Is article ART-1234 listed at site STORE01?",
            context_id="test-ctx-001",
        )

    assert response.status == "completed"
    assert response.message is not None
    assert len(response.message) > 0


@pytest.mark.asyncio
async def test_agent_slow_mover_detection_query(add_agent_to_path):
    """End-to-end: user asks for slow-movers → agent returns proposal (mock LLM + mock MCP)."""
    mock_ai_response = AIMessage(
        content=(
            "I found 2 articles with no movement in the last 90 days:\n"
            "1. ART-0099 at STORE03 — last movement: never recorded\n"
            "2. ART-0077 at STORE01 — last movement: 120 days ago\n"
            "Would you like me to delist these articles?"
        )
    )

    mock_llm = AsyncMock()
    mock_llm.bind_tools = MagicMock(return_value=mock_llm)
    mock_llm.ainvoke = AsyncMock(return_value=mock_ai_response)

    with patch("langchain_litellm.ChatLiteLLM", return_value=mock_llm):
        from agent import SampleAgent

        agent = SampleAgent()
        response = await agent.invoke(
            query="Show me articles with no movement in the last 90 days across all stores.",
            context_id="test-ctx-002",
        )

    assert response.status == "completed"
    assert response.message is not None


@pytest.mark.asyncio
async def test_agent_stream_returns_generator(add_agent_to_path):
    """stream() yields at least two chunks: processing and final response."""
    mock_ai_response = AIMessage(content="Article ART-1234 is listed at STORE01.")

    mock_llm = AsyncMock()
    mock_llm.bind_tools = MagicMock(return_value=mock_llm)
    mock_llm.ainvoke = AsyncMock(return_value=mock_ai_response)

    with patch("langchain_litellm.ChatLiteLLM", return_value=mock_llm):
        from agent import SampleAgent

        agent = SampleAgent()
        chunks = []
        async for chunk in agent.stream(
            query="Is ART-1234 listed at STORE01?",
            context_id="test-ctx-003",
        ):
            chunks.append(chunk)

    assert len(chunks) >= 2
    # First chunk is the "Processing..." acknowledgment
    assert chunks[0]["is_task_complete"] is False
    assert chunks[0]["content"] == "Processing..."
    # Last chunk is the final result
    assert chunks[-1]["is_task_complete"] is True
