# Article Listing Agent

An AI agent for managing article listings at retail sites in SAP S/4HANA â validates listing status, executes listing and delisting operations by article attributes, and detects slow-moving articles to propose delisting.

## Overview

Uses A2A Protocol, LangGraph, LiteLLM, and SAP Cloud SDK.

## Structure

- `app/main.py` - A2A server entry
- `app/agent_executor.py` - Request handling
- `app/agent.py` - Agent logic
