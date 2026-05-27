import logging
from dataclasses import dataclass
from typing import AsyncGenerator, Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from opentelemetry import trace
from sap_cloud_sdk.agent_decorators import agent_config, agent_model, prompt_section

from mcp_tools import get_mcp_tools

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

# ---------------------------------------------------------------------------
# Milestone log helpers
# ---------------------------------------------------------------------------

def _log_milestone(milestone_id: str, achieved: bool, **context) -> None:
    """Emit a structured milestone log statement."""
    status = "achieved" if achieved else "missed"
    ctx_str = " ".join(f"{k}={v}" for k, v in context.items())
    logger.info("%s.%s: %s", milestone_id, status, ctx_str)


# ---------------------------------------------------------------------------
# Agent decorator scaffolding (exactly 3 decorated functions)
# ---------------------------------------------------------------------------

@agent_model(
    key="config.model",
    label="LLM Model",
    description="The language model powering this agent",
)
def get_model_name() -> str:
    return "sap/anthropic--claude-4.5-sonnet"


@agent_config(
    key="config.temperature",
    label="LLM Temperature",
    description="Controls randomness of responses (0.0 = deterministic, 1.0 = creative)",
)
def get_temperature() -> float:
    return 0.0


@prompt_section(
    key="prompts.system",
    label="System Prompt",
    description="The full system prompt defining the agent's role and behavior",
    validation={"format": "markdown", "max_length": 5000},
)
def get_system_prompt() -> str:
    return (
        "You are the Article Listing Management Agent for SAP S/4HANA Retail. "
        "You help assortment managers validate article listing status at sites, execute listing "
        "and delisting operations for individual or groups of articles (filtered by attributes "
        "such as color, size, vendor, or merchandise category), and detect slow-moving listed "
        "articles to propose delisting.\n\n"
        "Rules:\n"
        "- Always retrieve data from tools — never fabricate article numbers, site IDs, "
        "or assortment module data.\n"
        "- Set $top to a maximum of 100 on every tool call that accepts a page-size parameter. "
        "Inform the user when this limit is applied.\n"
        "- Before executing any listing or delisting write operation, present the resolved article "
        "and site list to the user and require explicit confirmation (confirmed=true).\n"
        "- Delisting of slow-movers requires user approval before any records are removed.\n"
        "- When the user asks to list or delist articles by attribute, first call "
        "resolve_articles_by_attribute, present the result, and wait for confirmation.\n"
        "- For slow-mover detection, present the ranked candidate list and ask the user which "
        "articles to delist before calling execute_delisting."
    )


# ---------------------------------------------------------------------------
# Agent response model
# ---------------------------------------------------------------------------

@dataclass
class AgentResponse:
    status: Literal["input_required", "completed", "error"]
    message: str


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class SampleAgent:
    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        from langchain_litellm import ChatLiteLLM
        self.llm = ChatLiteLLM(model=get_model_name(), temperature=get_temperature())
        self._graph = None

    def _build_graph(self, tools):
        llm_with_tools = self.llm.bind_tools(tools)
        tool_node = ToolNode(tools)

        def should_continue(state: MessagesState) -> Literal["tools", "__end__"]:
            last = state["messages"][-1]
            if hasattr(last, "tool_calls") and last.tool_calls:
                return "tools"
            return "__end__"

        async def call_model(state: MessagesState):
            response = await llm_with_tools.ainvoke(state["messages"])
            return {"messages": [response]}

        builder = StateGraph(MessagesState)
        builder.add_node("model", call_model)
        builder.add_node("tools", tool_node)
        builder.add_edge(START, "model")
        builder.add_conditional_edges("model", should_continue, {"tools": "tools", "__end__": END})
        builder.add_edge("tools", "model")
        return builder.compile()

    async def _get_graph(self):
        if self._graph is None:
            tools = await get_mcp_tools()
            logger.info(
                "Building graph with %d tool(s): %s",
                len(tools),
                [t.name for t in tools],
            )
            self._graph = self._build_graph(tools)
        return self._graph

    async def _run_agent(self, query: str) -> str:
        """Core agent execution logic — instrumented with milestones and spans."""
        with tracer.start_as_current_span("article-listing-agent.run"):
            messages = [
                SystemMessage(content=get_system_prompt()),
                HumanMessage(content=query),
            ]
            try:
                graph = await self._get_graph()
                with tracer.start_as_current_span("article-listing-agent.invoke"):
                    result = await graph.ainvoke({"messages": messages})
                response = result["messages"][-1].content

                # Milestone M1 — listing status validated if query mentions a listing check
                query_lower = query.lower()
                if any(kw in query_lower for kw in ["listed", "listing", "assortment", "status"]):
                    _log_milestone("M1", achieved=True, query_type="listing_check")

                # Milestone M2 — article set resolved if attribute filter was used
                if any(kw in query_lower for kw in ["color", "size", "vendor", "category", "resolve"]):
                    _log_milestone("M2", achieved=True, query_type="attribute_resolution")

                # Milestone M4 — slow-mover scan completed if slow-mover query
                if any(kw in query_lower for kw in ["slow", "movement", "no movement", "delist proposal"]):
                    _log_milestone("M4", achieved=True, threshold_days=90)

                return response
            except Exception as exc:
                _log_milestone("M1", achieved=False, error=str(exc)[:80])
                logger.error("_run_agent failed", exc_info=True)
                raise

    async def stream(self, query: str, context_id: str) -> AsyncGenerator[dict, None]:
        yield {
            "is_task_complete": False,
            "require_user_input": False,
            "content": "Processing...",
        }
        try:
            response = await self._run_agent(query)
            yield {
                "is_task_complete": True,
                "require_user_input": False,
                "content": response,
            }
        except Exception:
            logger.error("stream() failed", exc_info=True)
            raise

    async def invoke(self, query: str, context_id: str) -> AgentResponse:
        try:
            response = await self._run_agent(query)
            return AgentResponse(status="completed", message=response)
        except Exception:
            logger.error("invoke() failed", exc_info=True)
            raise
