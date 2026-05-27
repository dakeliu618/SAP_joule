# Product Requirements Document (PRD)

**Title:** Article Listing Management Agent  
**Date:** 2026-05-22  
**Solution Category:** AI Agent

## Product Purpose & Value Proposition

**Elevator Pitch:**  
Assortment managers spend significant time navigating S/4HANA transactions to check listing status, execute bulk listing changes, and identify dead stock. This agent provides a conversational interface over SAP's assortment and listing APIs — enabling instant status checks, attribute-driven bulk operations, and proactive slow-mover detection in a single interaction.

**Business Need:**  
No standard SAP tool offers a conversational, multi-capability interface for article listing management. Checking listing validity, executing bulk listing/delisting based on article attributes, and proactively detecting slow-moving listed articles each require separate transactions and manual data correlation. The agent consolidates these into one intelligent assistant backed by S/4HANA OData APIs.

**Expected Value:**  
Reduced time-to-action for assortment changes; fewer listed articles with zero movement; lower dead stock exposure; faster assortment decisions through natural language interaction.

**Product Objectives (Prioritized):**
1. Enable instant, conversational listing status validation for any article/site combination.
2. Execute listing and delisting operations for individual articles or attribute-filtered article sets across one or more sites.
3. Proactively detect slow-moving or non-moving listed articles and propose delisting with user confirmation.

## Requirements

### Must-Have Requirements

**REQ-01**: Article Listing Status Check

- **User Story**: As an assortment manager, I need to ask the agent whether an article is listed at a site so that I can quickly confirm listing validity, assortment module membership, and listing duration without navigating S/4HANA.
- **Acceptance Criteria**:
  - Given an article number and site, when I ask the agent, it returns: listed/not listed status, the assortment module, and the listing start/end date.
  - Given a free-text description ("Is article X listed at site Y?"), the agent resolves the query and returns structured results.
- **Priority Rank**: 1

**REQ-02**: Attribute-Based Article Set Resolution

- **User Story**: As an assortment manager, I need to specify articles by attribute (color, size, vendor, merchandise category) so that I can target groups of articles for listing actions without manually compiling lists.
- **Acceptance Criteria**:
  - Agent resolves attribute filters (e.g., "all blue jackets from vendor ABC") to a set of article numbers using S/4HANA product master and merchandise category APIs.
  - Agent presents the resolved article list for user confirmation before executing any write operation.
- **Priority Rank**: 2

**REQ-03**: Listing and Delisting Execution

- **User Story**: As an assortment manager, I need to list or delist one or more articles at one or more sites so that assortment changes are reflected in S/4HANA without manual transaction entry.
- **Acceptance Criteria**:
  - Agent creates or removes condition records via the Sales Material Listing/Exclusion OData API.
  - Bulk operations across site groups are supported.
  - Agent confirms the number of records created/deleted after execution.
- **Priority Rank**: 3

**REQ-04**: Slow-Mover Detection and Delisting Proposal

- **User Story**: As an assortment manager, I need the agent to identify actively listed articles with no sales movement over a configurable period so that I can delist dead stock promptly.
- **Acceptance Criteria**:
  - Agent scans listed articles and cross-references sales/inventory movement data from S/4HANA.
  - Agent presents a ranked list of slow-movers with supporting data (listing date, last movement date, site).
  - Delisting is only executed after explicit user confirmation.
- **Priority Rank**: 4

## Solution Architecture

**Architecture Overview:**  
A Python-based AI agent (A2A protocol) deployed on SAP BTP AI Core. The agent exposes a conversational interface and orchestrates a set of structured tools that call S/4HANA OData APIs. No custom UI is required; the agent is accessed via the A2A endpoint.

**Key Components:**

- **Agent Core**: Python agent with LLM reasoning (GPT-4o via SAP Generative AI Hub), tool dispatcher, and conversation state.
- **Listing Validation Tool**: Reads assortment module and condition record data from S/4HANA.
- **Article Resolver Tool**: Queries S/4HANA product master and merchandise category APIs to resolve attribute filters to article sets.
- **Listing Execution Tool**: Creates/deletes sales material listing/exclusion condition records via OData.
- **Slow-Mover Detection Tool**: Correlates listing data with sales/inventory movement data from S/4HANA.

**Integration Points:**

- S/4HANA – Assortment Module API (`CE_API_RFM_ASSORTMENT_MODULE_0002:v2`): read listing/assortment data.
- S/4HANA – Sales Material Listing/Exclusion API (`CE_SLSMATLLSTGOREXCLSNRECORD_0001:v1`): create/delete condition records.
- S/4HANA – Merchandise Category API (`CE_MERCHANDISECATEGORY_0002:v2`): resolve article attributes.
- S/4HANA – Product Master / Article APIs: resolve articles by attribute filters.

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
- The agent is designed with extension points to allow future addition of tools (e.g., pricing checks, promotion overlap detection, replenishment triggers).
- Extension mechanism follows the A2A extensibility pattern: new tools are registered without modifying agent core.

**Business Step Instrumentation:**
- Each milestone is instrumented with structured log statements following the pattern `[MILESTONE_ID].[achieved|missed]: [description]`.
- Logs are emitted to SAP AI Core observability pipeline for monitoring and debugging.
- All write operations (listing creation/deletion) are logged with article count and site list for auditability.

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent with human-in-the-loop for write operations

**Actions the system performs without human approval:**
- Read article listing status
- Resolve article sets from attribute filters
- Scan and rank slow-moving articles

**Actions that require human review or approval:**
- Create listing condition records (user must confirm article set and target sites)
- Delete listing condition records (user must confirm delisting proposal)

**Model or engine used:** GPT-4o via SAP Generative AI Hub

**Knowledge & data sources accessed:**
- S/4HANA Assortment Module: listing membership and validity data
- S/4HANA Sales Material Listing/Exclusion: condition record read/write
- S/4HANA Merchandise Category: article attribute hierarchy
- S/4HANA Product Master: article attribute resolution (color, size, vendor)
- S/4HANA Inventory/Sales Movement: slow-mover detection

**Tools or connectors invoked:**
- `check_article_listing`: read-only — queries assortment module and condition records for a given article/site
- `resolve_articles_by_attribute`: read-only — returns article set matching attribute filters
- `execute_listing`: write — creates listing condition records (requires user confirmation)
- `execute_delisting`: write/high-risk — deletes condition records (requires user confirmation)
- `detect_slow_movers`: read-only — cross-references listing data with movement data; returns ranked proposal list

**Guardrails & fail-safes:**
- No listing or delisting is executed without explicit user confirmation of the resolved article set.
- Maximum batch size per operation is configurable to prevent unintended mass changes.
- If S/4HANA API returns an error, the agent reports the failure and does not retry silently.
- Agent never modifies assortment strategy or merchandise category master data.

## Milestones

### M1: Article Listing Validated

- **Description**: Agent has confirmed listing status, assortment module, and listing duration for the requested article/site.
- **Achieved when**: Agent returns a structured listing status response to the user.
- **Log on achievement**: `M1.achieved: article listing status validated for article={article_id} site={site_id}`
- **Log on miss**: `M1.missed: listing status check failed or article/site not resolved`

### M2: Target Article Set Resolved

- **Description**: Agent has identified and presented the article set matching the user's attribute criteria.
- **Achieved when**: Agent presents the resolved article list and the user confirms or modifies it.
- **Log on achievement**: `M2.achieved: article set resolved count={n} attributes={filters}`
- **Log on miss**: `M2.missed: no articles matched the specified attributes or resolution error`

### M3: Listing/Delisting Executed

- **Description**: Agent has created or removed listing condition records in S/4HANA.
- **Achieved when**: OData API confirms record creation/deletion and agent reports success count.
- **Log on achievement**: `M3.achieved: listing operation completed action={list|delist} records={n} sites={sites}`
- **Log on miss**: `M3.missed: listing operation failed or user cancelled before execution`

### M4: Slow-Mover Detection Complete

- **Description**: Agent has scanned actively listed articles and identified those with no sales movement.
- **Achieved when**: Agent presents ranked slow-mover list with supporting data.
- **Log on achievement**: `M4.achieved: slow-mover scan complete candidates={n} threshold_days={days}`
- **Log on miss**: `M4.missed: slow-mover scan failed or no movement data available`

### M5: Delisting Proposal Confirmed and Executed

- **Description**: User has reviewed the slow-mover proposal and agent has executed delisting.
- **Achieved when**: User confirms proposal and agent successfully removes condition records.
- **Log on achievement**: `M5.achieved: delisting proposal accepted and executed records={n}`
- **Log on miss**: `M5.missed: user declined proposal or delisting execution failed`
