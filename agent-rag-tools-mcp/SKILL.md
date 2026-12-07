---
name: agent-rag-tools-mcp
description: >-
  Design RAG pipelines, hybrid retrieval, agentic search loops, function-calling schemas,
  tool registries, and MCP servers. Use when building indexing/chunking/reranking pipelines,
  exposing tools or MCP endpoints, scaling to large API catalogs, or debugging retrieval and
  tool-call failures.
---

# Agent RAG, Tool Use & MCP Design

Engineering guide from Stanford CS 329Z (Lectures 3, 4 and HW1) for building retrieval pipelines, agentic RAG loops, validated tool registries, and Model Context Protocol (MCP) integrations.

## When to use

- Designing document chunking, indexing, sparse/dense/late-interaction retrieval, or reranking for an agent.
- Wrapping retrieval as agent tools (`search_docs` + `read_doc`) or building multi-hop agentic RAG with bounded hops.
- Defining tool schemas, text/JSON tool-call protocols, `jsonschema` validation, or sandboxed terminal tools.
- Exposing external APIs via MCP (`tools/list`, `tools/call`) with separated inbound/outbound auth, or scaling tool selection to hundreds/thousands of APIs.

## Core Decision Framework

| Need | Recommended Design | Notes / Tradeoffs |
| :--- | :--- | :--- |
| Exact IDs, error codes, names | **BM25** on inverted index ($k_1=1.5, b=0.75$) | Fast (`<5 ms`), zero GPU cost; misses paraphrases |
| Semantic search + rare literals | **Hybrid (BM25 + Dense)** fused with **RRF** ($k=60$) | Needs no per-corpus score tuning |
| Chunks lose doc/entity context | **Contextual Retrieval** or **Late Chunking** | Prepend doc context before indexing, or pool long-context token embeddings |
| Cross-doc / thematic synthesis | **RAPTOR** tree summaries or **GraphRAG** | Leaf nodes answer details; summary nodes answer themes |
| High precision on top-20 shortlist | **Cross-encoder** reranker or **ColBERT** MaxSim | Cross-encoder is slow (`~10s/1k docs`)—restrict to shortlist |
| Agent reading large corpora | Two-tier tools: **snippet search (`<=150` tok) + windowed read (`<=1,500` tok)** | Prevents blowing `context_budget` on raw doc dumps |
| Multi-hop / ambiguous retrieval | **Agentic RAG** (Self-RAG / CRAG critic / `max_hops=3`) | Enforce explicit stopping criteria and hop budget |
| Cross-host reusable tool integration | **MCP server** (`FastMCP.from_openapi` + split auth) | Keeps upstream API secrets out of model context |

## Process

1. **Design the indexing and retrieval tier**: Pick chunking (structural or fixed 100–500 tokens + 10–20% overlap) and prepend document context (Contextual Retrieval or Late Chunking) when chunks reference implicit entities. Pair BM25 with dense retrieval via RRF ($k=60$) and add cross-encoder reranking only on the top shortlist.
   - *Done when*: Retriever meets target `Hit@k`, `Recall@k`, `MRR@k`, and `nDCG@k` on labeled queries, and search returns bounded snippets (`<= 150` tokens) plus windowed reads (`<= 1,500` tokens).
2. **Build bounded agentic retrieval**: Expose retrieval as a tool or controlled loop with a hard hop cap (e.g., `max_hops=3`), explicit source ID tracking (`support`), and conflict resolution preferring newer superseding documents over stale ones.
   - *Done when*: Multi-hop queries resolve without exceeding hop or context budgets, and every claimed fact maps to a returned doc/email ID.
3. **Define typed tool contracts and registry validation**: Specify minimal, unambiguous tool descriptions (including syntax constraints like disallowing heredocs) and strict JSON Schemas. Separate `validate(name, args)` (using `jsonschema.Draft202012Validator`) from `execute(name, args)` so invalid calls never trigger user approval or execution.
   - *Done when*: Unknown tools, invalid argument types, cut-off calls, and internal tool exceptions all return structured `ToolResult` errors (`unknown_tool`, `invalid_args`, `tool_error`) without raising.
4. **Expose ecosystem tools safely (MCP & large APIs)**: Wrap REST/OpenAPI backends behind MCP (`tools/list`, `tools/call`) with distinct inbound (`AGENT_TOKEN`) and outbound (`UPSTREAM_TOKEN`) credentials. If tool count exceeds prompt budget, retrieve top-$K$ candidate tool schemas per turn rather than stuffing all schemas into the system prompt.
   - *Done when*: Upstream credentials never enter model context, and BFCL-style relevance checks confirm the agent refuses to call tools when none fit.

## Common Failure Modes

| Failure Mode | Symptom | Mitigation |
| :--- | :--- | :--- |
| **Lost in the Middle / Context Saturation** | Accuracy plateaus or drops once >10–20 passages are stuffed into prompt | Return fewer, reranked passages (`top-5` to `top-10`) or use two-tier `search` + windowed `read` |
| **Hallucinated Citations & Stale Policies** | Plausible answers citing wrong IDs or superseded rules | Require verifiable `support` IDs from tool outputs and surface document timestamps |
| **Tool-Schema Bloat & Argument Fabrication** | Model invents parameters, picks wrong units, or calls unnecessary tools | Prune redundant tools, tighten JSON Schema `enum`/`required` fields, and test irrelevance cases |
| **Infinite Retry Loop** | Agent repeats the identical failing tool call until `max_turns` | Return actionable error messages, track repeated `(tool, args, error)` signatures, and abort/reroute after repeats |
| **Indirect Prompt Injection via Retrieved Text** | Retrieved emails/docs contain instructions hijacking tool calls | Treat retrieved text strictly as untrusted data; enforce deterministic deny rules and approval gates |

## References

Read the matching reference file only when the current branch requires deep lecture detail:

- [references/l03-rag-pipelines-agentic-retrieval.md](references/l03-rag-pipelines-agentic-retrieval.md) — Read when choosing chunking/contextualization strategies, implementing BM25/DPR/ColBERT/RRF/RAPTOR, computing IR metrics (`Hit@k`, `nDCG@k`), or designing agentic RAG loops.
- [references/l04-tool-use-mcp-api-scaling.md](references/l04-tool-use-mcp-api-scaling.md) — Read when designing tool-call parsing protocols, scaling to 1k+ APIs (Gorilla/RAT/ToolBench), implementing MCP servers with split auth, or benchmarking with BFCL and $\tau$-bench (`pass^k`).
