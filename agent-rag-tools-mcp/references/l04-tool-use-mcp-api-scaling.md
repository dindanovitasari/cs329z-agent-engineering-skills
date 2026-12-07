# L04: Tool Use, Function Calling, MCP & API Scaling

Source: Stanford CS 329Z Lecture 4 (*Tool Use* — Diyi Yang) and `assignment1-harness` (Problems 5, 6, 10).

## 1. Why Agents Need Tools

LLMs struggle as problem complexity grows (Dziri et al., 2023) and fail across three boundaries (Wang et al., 2024):
1. **What LLMs cannot compute**: Exact arithmetic at scale, multi-step deduction, deterministic verification -> *Calculators, code interpreters, symbolic solvers*.
2. **What LLMs never saw in training**: Long-tail, post-cutoff, or private/proprietary facts -> *Web search, internal RAG, live feeds*.
3. **What LLMs cannot reach**: Non-language APIs, databases, physical/UI state, live clocks/sensors -> *Function calling, MCP, browsers, OS terminals*.

**Anatomy of a single tool call**: `Select tool (from schemas in context)` -> `Fill typed arguments` -> `Validate (JSON Schema / constrained decoding)` -> `Execute (sandboxed)` -> `Return result to context`.

## 2. How Models Learn to Call Tools & Scale to Thousands of APIs

| Approach | Mechanism | Scope / Limitation |
| :--- | :--- | :--- |
| **Toolformer** (Schick et al., 2023) | Self-supervised: sample candidate `[API(args)]` calls, execute them, keep only calls that reduce cross-entropy loss on subsequent tokens beyond threshold $\tau_f$, fine-tune LM | Teaches *when* and *what* to call for ~5 fixed tools; requires retraining per new tool |
| **ToolkenGPT** (Hao et al., 2024) | Learn one special embedding token ("toolken") per tool; predicting a toolken triggers an in-context argument-filling mode | Scales to ~234 tools without full LM weight updates |
| **Gorilla** (Patil et al., 2023/2024) | Fine-tune on 1,645 structured API docs with **Retrieval-Aware Training (RAT)** (mix correct + noisy retrieved API docs during training); measure hallucination via **AST sub-tree matching** | Robust to imperfect API retrieval across ~1.6k APIs |
| **ToolLLM / ToolBench** (Qin et al., 2023) | Neural API retriever + DFS/ReAct-style trace fine-tuning over 16k+ RapidAPI endpoints | Scales discovery to massive API catalogs via two-stage retrieve-then-call |

## 3. Three Generations of Tool Interfaces

Moving from model-specific training to runtime schema contracts lets any model use new tools without retraining:

| Generation | Contract | Discovery & Dispatch | Auth & Reuse Limitation |
| :--- | :--- | :--- | :--- |
| **1. Human-facing REST APIs** | HTTP endpoints + prose docs | LLM must read docs and hand-write URLs/query params | Auth per service; brittle parameter formatting |
| **2. Model-facing Function Calling** | JSON Schema (`name`, `description`, `parameters`) in prompt/API | Model emits `{name, arguments}`; harness validates and dispatches | Schemas are coupled to one host codebase |
| **3. Ecosystem-facing MCP** | JSON-RPC 2.0 (`tools/list`, `tools/call`, resources, prompts) | Runtime discovery via `tools/list` (`inputSchema`, `ttlMs`); execution via `tools/call` returning `content` array | Host/Client/Server decoupling; wrap OpenAPI specs via `FastMCP.from_openapi(...)` |

### MCP Auth & Security Pattern (L04 Slide 56)
Keep **inbound** and **outbound** credentials strictly separated:
- **Inbound** (Agent -> MCP Server): Short-lived or scoped client token verified by server (`StaticTokenVerifier` / JWT `AGENT_TOKEN`).
- **Outbound** (MCP Server -> Upstream REST API): Upstream secret (`LMS_TOKEN`) stays inside the MCP server and is **never exposed to the LLM context**.

## 4. Harness Tool Registry & Text-Protocol Engineering (`cs329z_hw1`)

When building on raw completion APIs or custom harnesses:
1. **Strict Registry Separation**:
   - `schemas()`: returns only `{name, description, parameters}` in deterministic registration order.
   - `validate(name, args)`: uses `jsonschema.Draft202012Validator`; returns `unknown_tool` or `invalid_args` **without** calling the function or prompting user approval.
   - `execute(name, args)`: validates first, catches all tool exceptions into `ToolResult(status="tool_error", content=...)`, never raises uncaught exceptions.
2. **Cut-off & Injection-Safe Parsing**:
   - Limit replies to one tool call (or explicitly support structured multi-call arrays). Reject ambiguous/multiple calls or partial cut-offs (`error` set, `tool_call=None`).
   - Escape or uniquely delimit calls so string arguments containing example tool-call text cannot spoof the parser.
3. **Terminal Observation Policy**:
   - Always include `stdout`, `stderr`, and `exit_code`; treat non-zero exit, timeout, and sandbox rejection as recoverable `tool_error` results.
   - For huge outputs (`> context_budget`), write full output to disk and show head/tail + file path, or summarize via `aux_lm`.
   - Document sandbox syntax rules explicitly in the tool description (e.g., forbidding heredocs `<<EOF` if the sandbox disallows them).

## 5. Evaluating Tool Use & Failure Modes

| Benchmark | What It Tests | Key Metric / Insight |
| :--- | :--- | :--- |
| **BFCL** (Berkeley Function-Calling Leaderboard) | AST offline match, live execution, multi-turn/multi-step state, parallel calls, and **relevance/irrelevance detection** (refusing when no tool fits) | Catches schema hallucination and unnecessary tool calls |
| **ToolBench** | Multi-API planning across 6,000+ / 16k real RapidAPI tools | Evaluates API retrieval + multi-step recovery |
| **$\tau$-bench** (Yao et al., 2024) | Multi-turn Tool-Agent-User interaction against domain policies & DB state | Introduces **`pass^k`** $= P(\text{all } k \text{ trials succeed})$ alongside `pass@k` to expose reliability collapse |

**Common Tool-Use Failure Modes**:
- *Single call*: Wrong tool selected, calling a tool when none is needed, hallucinated non-existent API, fabricated argument fields or wrong types/units.
- *Multi-step chain*: Skipping prerequisite calls, wrong execution order, infinite retry of the exact same failing call without changing arguments or backing off.
- *Conversational*: Violating policy rules, guessing ambiguous parameters instead of calling `ask_user`, non-deterministic flakiness (`pass@1` high, `pass^5` low).
