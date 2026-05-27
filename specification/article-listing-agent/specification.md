# Specification: article-listing-agent

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent.md](../guidelines-agent.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [ ] Read `product-requirements-document.md` and `intent.md` as project input
- [ ] Bootstrap agent code in `assets/article-listing-agent/` using skill `sap-agent-bootstrap` (invoke from inside `assets/article-listing-agent/`, use copy commands — do NOT create files manually)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

## Agent System Prompt

- [ ] Write a system prompt in `app/agent.py` `@prompt_section` that:
  - Instructs the agent to handle three capability groups: listing validation, listing/delisting execution, and slow-mover detection
  - Instructs the agent NEVER to create or delete listing records without explicit user confirmation of the target article set and site list
  - Instructs the agent to set `$top` to a maximum of 100 on every tool call that accepts a page-size parameter to prevent context overflow, and to inform the user when this limit is applied
  - Instructs the agent NEVER to hallucinate article numbers, site IDs, or assortment module data — always retrieve from tools
  - States that delisting proposals require user confirmation before any write operation is performed
  - Defines the agent's identity as "Article Listing Management Agent" for S/4HANA Retail

## Tool Implementation

### Tool: check_article_listing
- [ ] Implement `tools/check_article_listing_tool.py`
  - Input: `article_id` (str), `site_id` (str, optional)
  - Uses `GET /ProductToExplicitAssortmentMdl` from the Assortment Module MCP tool to retrieve all assortment modules an article belongs to, filtered by site if provided
  - Uses `GET /SlsMatlLstgOrExclsnRecord` from the Sales Material Listing/Exclusion MCP tool to retrieve active listing condition records for the article/site combo
  - Returns: listing status (listed/not listed), assortment module name, listing start date, listing end date, site(s)
  - Read-only — no write operations
- [ ] Run unit test immediately after writing

### Tool: resolve_articles_by_attribute
- [ ] Implement `tools/resolve_articles_by_attribute_tool.py`
  - Input: `merchandise_category` (str, optional), `color` (str, optional), `size` (str, optional), `vendor` (str, optional), `additional_filters` (dict, optional)
  - Uses `GET /MerchandiseCategory` and `GET /MrchdsCatCharacteristic` from Merchandise Category MCP tool to resolve category-based filters
  - Uses `GET /ExplicitAssortmentModule/{UUID}/_Product` from Assortment Module MCP tool to enumerate articles within a category/assortment scope
  - Returns: list of resolved article IDs with their attributes and count
  - Read-only — presents result for user confirmation before any action is taken downstream
- [ ] Run unit test immediately after writing

### Tool: execute_listing
- [ ] Implement `tools/execute_listing_tool.py`
  - Input: `article_ids` (list[str]), `site_ids` (list[str]), `valid_from` (str, ISO date), `valid_to` (str, ISO date, optional)
  - REQUIRES caller to pass `confirmed=True` — if not confirmed, raise ValueError with message instructing user to confirm
  - Uses `POST /SlsMatlLstgOrExclsnRecord` from Sales Material Listing/Exclusion MCP tool to create a listing condition record for each article/site combination
  - Returns: count of records created, list of created record UUIDs, any failures
  - Milestone M3 log: `M3.achieved: listing operation completed action=list records={n} sites={sites}` on success; `M3.missed: listing operation failed or user cancelled before execution` on failure
- [ ] Run unit test immediately after writing

### Tool: execute_delisting
- [ ] Implement `tools/execute_delisting_tool.py`
  - Input: `record_uuids` (list[str]) — UUIDs of condition records to delete
  - REQUIRES caller to pass `confirmed=True` — if not confirmed, raise ValueError
  - Uses `DELETE /SlsMatlLstgOrExclsnRecord/{SlsMatlLstgOrExclsnRecordUUID}` from Sales Material Listing/Exclusion MCP tool
  - Returns: count of records deleted, list of deleted UUIDs, any failures
  - Milestone M3/M5 log on success/failure
- [ ] Run unit test immediately after writing

### Tool: detect_slow_movers
- [ ] Implement `tools/detect_slow_movers_tool.py`
  - Input: `threshold_days` (int, default 90) — number of days with no movement to classify as slow-mover
  - Uses `GET /SlsMatlLstgOrExclsnRecord` to retrieve all active listing records
  - Uses `GET /ExplicitAssortmentModule` to cross-reference assortment module membership
  - For each listed article, checks last sales/inventory movement date (use available S/4HANA fields or return as "movement data unavailable" with a note if the API does not expose movement directly)
  - Returns: ranked list of slow-movers with fields: article_id, site_id, listing_start_date, last_movement_date (or None), days_without_movement, assortment_module, record_uuid
  - Milestone M4 log: `M4.achieved: slow-mover scan complete candidates={n} threshold_days={days}` on success; `M4.missed: slow-mover scan failed or no movement data available` on failure
  - Read-only — no write operations
- [ ] Run unit test immediately after writing

## Agent Wiring

- [ ] Register all five tools in `app/agent.py` using `get_mcp_tools()` from `mcp_tools.py` (canonical pattern from `guidelines-agent.md`)
- [ ] Wire tools into the agent graph via `_build_graph(tools, system_prompt=get_system_prompt())`
- [ ] Ensure `_get_tools()` is called lazily (not in `__init__`)
- [ ] Verify all tool imports are correct and `requirements.txt` is updated

## Business Step Instrumentation

- [ ] Implement milestone logging in `app/agent.py` (or a dedicated `app/instrumentation.py`) for all 5 PRD milestones:
  - `M1.achieved: article listing status validated for article={article_id} site={site_id}` / `M1.missed: listing status check failed or article/site not resolved`
  - `M2.achieved: article set resolved count={n} attributes={filters}` / `M2.missed: no articles matched the specified attributes or resolution error`
  - `M3.achieved: listing operation completed action={list|delist} records={n} sites={sites}` / `M3.missed: listing operation failed or user cancelled before execution`
  - `M4.achieved: slow-mover scan complete candidates={n} threshold_days={days}` / `M4.missed: slow-mover scan failed or no movement data available`
  - `M5.achieved: delisting proposal accepted and executed records={n}` / `M5.missed: user declined proposal or delisting execution failed`
- [ ] Add OpenTelemetry custom spans for each business step using the **decorator form** on regular async methods or the **context manager form** inside non-generator async functions — NEVER inside async generators that `yield`
- [ ] Extract all business logic from `stream()` into `_run_agent()` helper; instrument `_run_agent()` with spans; `stream()` only yields results from `_run_agent()`
- [ ] Verify `auto_instrument()` is called at the top of `main.py` before any AI framework imports

## API Integration via MCP

- [ ] Confirm `specification/article-listing-agent/api-specs/` contains:
  - `assortment-module.json` — Assortment Module (A2X) OData spec (`CE_API_RFM_ASSORTMENT_MODULE_0002:v2`)
  - `sales-material-listing-exclusion.json` — Sales Material Listing/Exclusion (A2X) OData spec (`CE_SLSMATLLSTGOREXCLSNRECORD_0001:v1`)
  - `merchandise-category.json` — Merchandise Category (A2X) OData spec (`CE_MERCHANDISECATEGORY_0002:v2`)
- [ ] Invoke `mcp-translation-file` skill for each API spec file to generate MCP translation files and server cards
  - Key endpoints for assortment-module: `GET /ExplicitAssortmentModule`, `GET /ExplicitAssortmentModule/{UUID}/_Product`, `GET /ProductToExplicitAssortmentMdl`, `GET /ExplicitAssortmentModuleUser`
  - Key endpoints for sales-material-listing-exclusion: `GET /SlsMatlLstgOrExclsnRecord`, `POST /SlsMatlLstgOrExclsnRecord`, `DELETE /SlsMatlLstgOrExclsnRecord/{UUID}`
  - Key endpoints for merchandise-category: `GET /MerchandiseCategory`, `GET /MerchandiseCategoryText`, `GET /MrchdsCatCharacteristic`
- [ ] Invoke `setup-solution` skill to create MCP server assets for each generated translation file
- [ ] Add MCP server `requires` entries to `assets/article-listing-agent/asset.yaml` for all three MCP servers
- [ ] Invoke `mcp-mock-config` skill to generate `mcp-mock.json` (must be last MCP skill invoked)
- [ ] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` — NEVER create direct HTTP clients

## Testing

- [ ] `conftest.py` only sets `IBD_TESTING=true`
- [ ] Write unit test for `check_article_listing_tool` — mock MCP tools returning sample listing records
- [ ] Write unit test for `resolve_articles_by_attribute_tool` — mock MCP tools returning sample article sets
- [ ] Write unit test for `execute_listing_tool` — mock MCP POST response; verify confirmation guard raises ValueError when `confirmed=False`
- [ ] Write unit test for `execute_delisting_tool` — mock MCP DELETE response; verify confirmation guard
- [ ] Write unit test for `detect_slow_movers_tool` — mock listing records with varying movement dates; verify threshold logic
- [ ] Write one integration test executing end-to-end agent flow: user asks "Is article 1234 listed at site STORE01?" → agent returns structured listing status (real LLM, mock MCP)
- [ ] Run `pytest` from `assets/article-listing-agent/` (no args) — fix until coverage ≥ 70%
- [ ] Verify exactly 3 decorated functions in `app/agent.py`: `grep -c "^@agent_model\|^@agent_config\|^@prompt_section" assets/article-listing-agent/app/agent.py` → must return 3
- [ ] Run `pytest` again (no args) to produce final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/article-listing-agent/`

## Agent Evaluation

- [ ] Invoke `sap-aeval-generate-tool-schema` skill from `assets/article-listing-agent/` to generate `tools.json`
- [ ] Invoke `sap-aeval-generate-testcase` skill from `assets/article-listing-agent/` with PRD and `tools.json` as inputs
- [ ] Review generated test cases in `aeval/testcases/` and replace placeholder values with realistic article IDs, site IDs, and threshold values
