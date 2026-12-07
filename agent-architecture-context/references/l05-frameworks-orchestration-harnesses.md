# L05: Frameworks, Agent Harnesses & Durable Orchestration

Source: Stanford CS 329Z Lecture 5 (*Frameworks & Orchestration*), `lecture5-frameworks` repo, and `assignment1-harness` repo.

## 1. Framework Abstractions Across the Agency Spectrum

Frameworks trade low-level control for reusable abstractions. Understanding the underlying loop (from-scratch harness) is required to debug framework failures.

### DSPy (Declarative Self-Improving Programs)
- **Signatures**: Declare the *what* (`"email -> event_name, date, start, duration_minutes"` or `class ExtractEvent(dspy.Signature)` with `InputField`/`OutputField` type annotations and `Literal` constraints).
- **Modules**: Declare the *how* (`dspy.Predict`, `dspy.ChainOfThought`, `dspy.BestOfN`, `dspy.ReAct`, `dspy.RLM`) composed with ordinary Python control flow (`if/else` guards between LLM calls).
- **Optimizers**: Compile modules against a dataset and metric (`dspy.GEPA`, `MIPROv2`) so a stronger reflection model can rewrite instructions/demos for a smaller, cheaper execution model (`small_lm`).
- **Telemetry**: `lm.inspect_history(n=...)` exposes exact rendered prompts and raw completions; built-in disk caching makes re-runs deterministic and cheap.

### LangGraph (Explicit State Machine / Graph Control Flow)
- **State**: Typed shared workspace (`TypedDict` or Pydantic schema, often holding message lists or extracted artifacts).
- **Nodes**: Python functions (sync or async) that read State and return partial State updates.
- **Edges & Conditional Edges**: Explicit deterministic transitions (`START -> node -> END`) or router functions deciding the next node from State.
- **Agents**: `create_agent(llm, tools=...)` provides a standard ReAct loop graph; best used when a sub-node genuinely needs open-ended iteration inside a broader deterministic graph.

## 2. Production Agent Harnesses Compared

The harness—tools, history representation, shell model, and compaction—dramatically shifts task success even with the same LLM (*HarnessTax*, Arena.ai 2026; *Meta-Harness*):

| Harness | Toolset | History & State Model | Shell / Execution | Safeguards & Loops |
| :--- | :--- | :--- | :--- | :--- |
| **mini-SWE-agent** | Single `bash` tool | Flat linear message list | Stateless `subprocess.run` per action | Minimal overhead; ideal baseline for evals |
| **OpenHands** | Bash, file editor, browser, etc. | Immutable append-only JSON event log on disk; rebuilds LLM messages each step | Persistent `tmux` session (preserves `cd`, env vars, venvs) | Stuck-loop detector stops after 4 identical action-result repeats |
| **Pi Agent** | 4 tools (`read`, `write`, `edit`, `bash`), `<1k` token system prompt | Tree-structured history (can branch/rewind to earlier turns) + progressive skill files | Process-level bash | Deliberately minimal: no permission checks, no plan mode, no sub-agents |
| **OpenClaw** | Gateway + channel/personal tools | Markdown identity/memory files (`AGENTS.md`, `SOUL.md`, `MEMORY.md`) | Long-lived gateway + cron/heartbeat | Nightly memory consolidation; `NO_REPLY` silent heartbeat |
| **Cardinal Agent (HW1)** | 10 typed tools (`search_emails`, `read_email`, `email_qa`, `daily_digest`, `search_docs`, `read_doc`, `run_terminal`, `remember`, `recall`, `ask_user`) | Append-only event transcript separate from compacted LLM context | Sandboxed `run_terminal` (allowlist, scrubbed env, timeout, OS jail where available) | `confirm`/`auto` mode, regex `deny_rules`, non-reconfigurable policy via tool output |

## 3. Durable Orchestration & Observability

Agents run on human timescales (minutes to hours; METR time-horizons) and call flaky external APIs/LLMs. Production orchestration borrows distributed-systems reliability:

### Temporal Execution Model
- **Activities (`@activity.defn`)**: Side-effecting or non-deterministic units that can fail (LLM calls, API requests, DB writes). Attach explicit `RetryPolicy(initial_interval=..., maximum_attempts=...)`.
- **Workflows (`@workflow.defn`)**: Deterministic orchestration code linking activities via `workflow.execute_activity(...)` and durable `workflow.sleep(...)`. Workflows must contain **no direct LLM calls or random I/O**, because Temporal replays execution history to recover state after worker crashes.
- **Workers & Task Queues**: Decoupled Workflow Workers and Activity Workers poll server queues, preserving execution history and durable timers across restarts.

### Observability & Tracing
- Log every LLM call, token count, latency, tool input/output, state transition, and error (`MLflow`, `LangSmith`, `LangFuse`, or local JSONL ledgers).
- **Never trust aggregate scores alone**: Always inspect raw trajectories/traces (*Hamel Husain*), because high-level abstractions hide prompt formatting bugs, silent truncation, and tool retry loops.
- Separate **system evals** from **public coding benchmarks**: build custom domain evals for your target workflow rather than hill-climbing SWE-bench unless you are building a general coding harness.

## 4. From-Scratch Harness Implementation Rules (from `assignment1-harness`)

1. **Separate validation from execution**: `registry.validate(name, args)` (using `jsonschema.Draft202012Validator`) must reject `unknown_tool` or `invalid_args` *before* asking user approval or executing. Never let a tool raise an uncaught exception out of `registry.execute()`.
2. **Harden text tool-call parsing**: Guard against truncated outputs (`OutputTruncated`), multiple tool calls when one is expected, and nested tool-call markers appearing inside string arguments.
3. **Isolate auxiliary calls (`aux_lm`)**: Route compaction summaries and inner pipeline LLM calls through `aux_lm` so they do not pollute or desynchronize the main agent loop's state/testing script.
4. **Control tool-result size at the source**: Enforce strict token bounds on search snippets (e.g., `<= 150` tokens) and document read windows (e.g., `<= 1,500` tokens), and persist giant terminal outputs to files with head/tail previews.
