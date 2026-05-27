# Article Listing Management Agent

Retail Assortment Intelligence — AI agent for managing article listings across sites in SAP S/4HANA Retail.

## Business challenge

Assortment managers and category managers need to efficiently manage article listings at retail sites. Currently, checking whether an article is listed at a site, in which assortment module, and for how long requires navigating multiple S/4HANA transactions. Executing bulk listing or delisting actions based on article attributes (color, size, vendor, etc.) or site groups is manual and error-prone. There is also no proactive alerting when listed articles stop moving — leading to dead stock and wasted shelf space.

## Key Milestones

1. **Article Listing Validated** — agent confirms listing status, assortment module membership, and listing duration for the requested article/site combination.
2. **Target Article Set Resolved** — agent identifies all articles matching the user's attribute criteria (size, color, vendor, merchandise category, etc.) from S/4HANA.
3. **Listing/Delisting Executed** — agent creates or removes listing condition records in S/4HANA for the resolved article set and target site(s).
4. **Slow-Mover Detection Complete** — agent scans all actively listed articles and flags those with no sales movement over a configurable period.
5. **Delisting Proposal Confirmed** — agent presents the slow-mover list with supporting data and, upon user approval, executes delisting.

## Business Architecture (RBA)

### End-to-End Process

Assortment and Product Lifecycle Management (retail)

### Process Hierarchy

```
Assortment and Product Lifecycle Management (retail)
└── Plan to Optimize General Assortment
    └── Develop general assortment (BPS-317_002)
        └── Manage assortment strategy
        └── Manage general assortment
```

### Summary

Article listing management maps to the "Develop general assortment" sub-process within the Retail Assortment E2E, with industry variants in Retail Integrated Planning and B2C Omnichannel Commerce. The agent extends standard S/4HANA assortment capabilities with natural language interaction and proactive intelligence.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | Gap? | Notes / assumptions |
| ---------------------- | ----------------------- | ---------- | ----------------- | ---- | ------------------- |
| Validate article listing status at a site, assortment, and duration | SAP CARAB – Assortment Definition (SC3386) | `sap.s4:apiResource:CE_API_RFM_ASSORTMENT_MODULE_0002:v2` | — | Yes | No MCP server; standard CARAB covers definition but not conversational query |
| Sales material listing/exclusion condition records | SAP S/4HANA – Condition Record for Sales Material Listing and Exclusion (A2X) | `sap.s4:apiResource:CE_SLSMATLLSTGOREXCLSNRECORD_0001:v1` | — | Yes | API exists; no MCP; agent must manage listing creation/deletion via OData |
| Article attribute-based filtering (size, color, vendor, category) | SAP S/4HANA – Merchandise Category (A2X) | `sap.s4:apiResource:CE_MERCHANDISECATEGORY_0002:v2` | — | Yes | Attribute resolution needs custom agent tool; no MCP available |
| Bulk listing/delisting across site groups | SAP CARAB – Assortment Definition (SC3386) | `sap.s4:apiResource:CE_API_RFM_ASSORTMENT_MODULE_0002:v2` | — | Yes | Bulk operation requires agent orchestration across multiple condition records |
| Detect slow-moving or non-moving listed articles | SAP CARAB – Assortment Analytics (SC3641) | — | — | Yes | Analytics capability exists in CARAB but no API/MCP exposed; agent must query inventory/sales movement data via S/4HANA APIs or data products |
| Propose and execute delisting of slow-movers | No standard automated proposal found | — | — | Yes | Custom agent reasoning required; delisting execution via listing condition record API |

### Key findings

- SAP S/4HANA exposes dedicated OData APIs for assortment modules and sales material listing/exclusion condition records — these are the primary write channels for listing/delisting operations.
- No MCP servers are available for any of the relevant APIs; the agent must call OData endpoints directly via tool implementations.
- SAP CARAB covers assortment analytics and strategy management but is not conversationally accessible — the agent bridges this gap.
- Article attribute-based bulk targeting (filter by color, size, vendor) requires a custom resolution tool that queries S/4HANA product master data.
- Slow-mover detection requires joining listing status data with sales movement — achievable via S/4HANA inventory/sales APIs or BDC data products.
- The solution requires no UI; the agent operates as a conversational interface over existing S/4HANA data.

## Recommendations

### Article Listing Management AI Agent

#### Executive Summary

Pro-code Python AI agent over S/4HANA assortment and listing APIs.

#### Recommended Solution

A Python-based AI agent (A2A protocol) deployed on SAP BTP that provides three core capabilities: (1) listing validation via the Assortment Module and Sales Material Listing/Exclusion OData APIs; (2) listing/delisting execution with attribute-based article resolution using S/4HANA product master and merchandise category APIs; (3) proactive slow-mover detection by correlating listing status with sales movement data, with a confirmation-gated delisting workflow. All S/4HANA interactions are implemented as structured agent tools calling OData APIs directly.

#### Recommended solution category

AI Agent

#### Intent fit
92%
