---
name: agent-architecture-context
description: >-
  Architect compound AI systems, agent loops, workflows, frameworks (DSPy, LangGraph, Temporal),
  and context management policies (compaction, observation masking, KV-cache hygiene). Use when
  choosing between workflows and agents, designing a harness or tool loop, selecting a framework,
  or preventing context rot and budget overflow.
---

# Agent Architecture & Context Engineering

Engineering guide from Stanford CS 329Z (Lectures 1, 2, 5, 6) for designing compound AI systems, selecting control-flow architectures, building reliable harnesses, and managing finite context budgets.

## When to use

- Deciding whether a task belongs in a single LLM call, deterministic workflow, or autonomous agent loop.
- Selecting and composing workflow patterns (chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer) or agent reasoning loops (ReAct, CodeAct, CRITIC, LLMCompiler).
- Choosing between or debugging frameworks and harnesses (DSPy, LangGraph, Temporal, mini-SWE-agent, OpenHands, Pi, custom loops).
- Designing context budgets, observation masking, LLM compaction, KV-cache preservation, or progressive disclosure.

## Core Decision Framework

| Task Signal | Recommended Architecture | Why |
| :--- | :--- | :--- |
| Repeatable steps, fixed branches, strict SLA/cost | **Workflow** (code owns control flow) | Reproducible, cheaper, cacheable, easy to test deterministically |
| Open-ended exploration, dynamic recovery from tool observations | **Agent loop** (LLM owns control flow) | Adapts to unexpected environment state; pair with strict turn/token budgets |
| Complex logic, loops, or data transformation over retrieved files | **CodeAct** inside sandboxed terminal | Fewer turns and higher accuracy than multi-turn JSON calls |
| Multi-step independent tool calls with known structure | **Parallel tool calls / LLMCompiler** | Cuts wall-clock latency and context overhead |
| Long-running (>minutes), flaky APIs, crash recovery required | **Temporal** workflow + retryable activities | Durable state replay without re-running completed LLM/API calls |
| Context exceeding budget or degrading from bloat ("Context Rot") | **Observation masking -> Memory offload -> Compaction** | Cheapest deterministic pruning first; LLM summarization only when needed |

## Process

1. **Map control flow to the agency spectrum**: Classify the problem as a single call, composable workflow, or autonomous agent. Keep control flow in code wherever branches can be specified statically; isolate LLM autonomy to sub-steps that genuinely depend on runtime observations.
   - *Done when*: Every step has an explicit owner (code vs. model) and hard stopping conditions (`max_turns`, `token_budget`, `max_malformed`).
2. **Define structured I/O and harness boundaries**: Specify typed contracts (JSON Schema, Pydantic, DSPy Signatures, or constrained decoding) and separate an append-only audit event log from the active `messages` array sent to the model.
   - *Done when*: Schema validation runs before side-effect execution, malformed outputs feed clear error text back to the model, and auxiliary calls (`aux_lm`) are isolated from the main loop.
3. **Select framework or minimalist harness**: Choose DSPy for prompt/program optimization, LangGraph for explicit stateful graphs, Temporal for durable multi-minute execution, or a minimal custom harness (3–5 core tools, `<1k`-token system prompt) when debugging overhead outweighs framework features.
   - *Done when*: Every model call, tool execution, latency, and dollar cost is traced in a persistent ledger with deterministic replay tests (`ScriptedLM`).
4. **Engineer the context and caching policy**: Keep the system prompt and tool schemas fixed at the prefix to preserve KV/prompt caching. Enforce token limits on tool outputs at the source, offload large artifacts to files/memory, mask stale observations after one turn, and trigger `aux_lm` compaction while pinning active user constraints.
   - *Done when*: `count_message_tokens(messages) <= context_budget` holds on every turn and stated user constraints survive compaction across long sessions.

## Common Failure Modes

| Failure Mode | Symptom | Mitigation |
| :--- | :--- | :--- |
| **Over-agentification** | High cost, erratic paths, or infinite loops on predictable tasks | Replace open agent loop with Prompt Chaining, Routing, or StateGraph |
| **KV-Cache Invalidation** | Sudden latency/cost spikes on every turn | Keep system prompt and tool list immutable at prefix; append events sequentially without inserting dynamic paths/timestamps upfront |
| **Context Rot & Output Truncation** | Model forgets early constraints or hits `max_tokens` mid-tool-call (empty `.text` on reasoning models) | Enforce per-tool token caps, apply observation masking before LLM compaction, and size `max_tokens` for reasoning + payload |
| **Unchecked Self-Reflection** | Agent talks itself out of correct answers | Pair reflection with external verifiers (unit tests, linters, schema checks) per CRITIC/Reflexion |
| **Framework Opacity** | Silent prompt drift or unexplainable failures | Inspect raw rendered prompts (`inspect_history`) and full event traces rather than trusting summary metrics |

## References

Read the matching reference file only when the current branch requires deep lecture detail:

- [references/l01-foundations-compound-ai.md](references/l01-foundations-compound-ai.md) — Read when justifying workflows vs. agents, defining agent anatomy, or assessing compound AI reliability dimensions.
- [references/l02-llm-internals-context-engineering.md](references/l02-llm-internals-context-engineering.md) — Read when tuning sampling/decoding, reasoning effort, KV caching, constrained decoding, or RLM-style out-of-context processing.
- [references/l05-frameworks-orchestration-harnesses.md](references/l05-frameworks-orchestration-harnesses.md) — Read when choosing or implementing DSPy, LangGraph, Temporal durable workflows, or comparing production harnesses (mini-SWE-agent, OpenHands, Pi, OpenClaw, HW1).
- [references/l06-agent-patterns-context-management.md](references/l06-agent-patterns-context-management.md) — Read when designing workflow compositions, ReAct/CodeAct/LLMCompiler loops, or event-log/masking/compaction pipelines.
