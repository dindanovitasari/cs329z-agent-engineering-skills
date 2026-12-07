# L06: Agent Design Patterns & Context Management

Source: Stanford CS 329Z Lecture 6 (*Agent Design Patterns and Scaffolds* — Diyi Yang, Michael Ryan, John Yang).

> *"Patterns are half-baked—meaning you always have to finish them yourself and adapt them to your own environment."* — Martin Fowler

## 1. Five Composable Workflow Patterns (Anthropic Taxonomy)

When control flow can live in code, compose these five building blocks (e.g., STORM combines Chaining, Parallelization, Orchestrator-Workers, and Evaluator-Optimizer; Archon searches over inference-time compositions):

| Pattern | Mechanism | Tradeoff / Precondition |
| :--- | :--- | :--- |
| **Prompt Chaining** | Sequential LLM steps with programmatic checks/gates between calls | Trades higher latency for higher step-level accuracy |
| **Routing** | Classifier/router sends input to specialized prompt or model tier | Saves cost/latency (weak model for easy cases) and isolates domain prompts |
| **Parallelization** | *Sectioning* (independent subtasks in parallel, e.g., answer + safety guard) or *Voting* (sample $N$ times and aggregate) | Trades parallel compute for accuracy or lower wall-clock latency |
| **Orchestrator-Workers** | Lead LLM dynamically decomposes task and dispatches worker LLMs | Use when subtask count/shape cannot be known upfront |
| **Evaluator-Optimizer** | Generator produces output; Evaluator critiques in a loop | Requires (1) clear articulable rubric/feedback and (2) generator actually improves from that feedback |

## 2. Reasoning & Acting Patterns for Agents

| Pattern | Core Idea | Current Engineering Practice |
| :--- | :--- | :--- |
| **ReAct** (Yao et al., 2023) | Interleave `Thought` before `Action` and condition on `Observation` | Standard baseline; modern post-trained models reason naturally before tool calls |
| **Reflexion** (Shinn et al., 2023) + **CRITIC** (2024) | Convert external environment feedback into verbal self-reflections stored in context | Pure LLM self-critique without external feedback *hurts* performance (Huang et al., 2023); always ground reflection in **external tools/verifiers** (tests, linters, compilers) |
| **CodeAct** (Wang et al., 2024) | Express actions as executable Python/code instead of rigid JSON tool schemas | Higher success rate and fewer turns on multi-step data/logic tasks because code naturally handles loops, variables, and composition; requires sandboxing |
| **ReWOO** (2023) & **LLMCompiler** (2024) | Plan a DAG of tool calls upfront (`ReWOO`), execute in parallel with dynamic replanning (`LLMCompiler`) | Cuts token usage and latency on multi-tool queries; today largely realized via native parallel tool calling + explicit planning steps |

## 3. Five Context Management Patterns

Real production harnesses combine multiple compatible patterns to keep context focused while preserving continuity and KV cache hits:

1. **Persistent Event Log (OpenHands)**:
   - Store every turn, tool call, observation, and error in an **immutable, append-only event log** on disk.
   - Reconstruct the LLM's `messages` list fresh from the event log before every call, allowing non-destructive masking, compaction, and external observer hooks.
2. **Memory Offloading (MemGPT)**:
   - Move durable facts, notes, or intermediate artifacts out of working context into external memory/files (`remember`/`recall` or Markdown files), freeing tokens for active reasoning.
3. **Observation Masking (JetBrains / Lindenbauer et al., 2025)**:
   - Replace verbose old tool outputs (long terminal logs, file dumps) with compact placeholders or head/tail truncations while keeping recent observations verbatim.
   - **Rule from HW1**: Always show the latest tool result verbatim on the immediate next model call; mask or drop it only on subsequent turns.
   - Cheap and zero-LLM-cost; surprisingly competitive with LLM summarization on coding agents.
4. **Compaction (LLM Summarization)**:
   - When token count approaches `context_budget`, call `aux_lm` to summarize older reasoning/action/observation spans into a concise state summary.
   - **Critical invariant**: Never compact away active user constraints, goals, or unresolved errors; preserve the current user message verbatim.
   - *Threshold tuning*: Compacting too aggressively forces repeated re-discovery; compacting too gently triggers rapid back-to-back compactions.
5. **Context Isolation**:
   - **Sub-agents**: Delegate noisy sub-tasks (e.g., codebase search, log triage) to an isolated context window that returns only a distilled answer to the parent agent.
   - **Progressive Disclosure (Skills)**: Keep only compact skill names/pointers in the always-loaded system prompt; load detailed procedures and reference files on demand only when triggered.

## 4. Minimalist Case Study: Pi Harness Design Choices

- **Tools**: Only 4 (`read`, `write`, `edit`, `bash`) to minimize schema bloat; all specialized CLI tasks go through `bash`.
- **System prompt**: `< 1,000` tokens; extensions load via progressive disclosure skill files.
- **History**: Tree-structured event log allowing branching/rewinding without polluting linear context.
- **Context strategy**: Event-log-to-messages rendering + progressive disclosure + compaction.
- **Deliberate omissions**: No sub-agent tool, no plan mode, no todo tool, no permission popups (assumes user/OS-level trust boundary — treat as `auto` mode).
