---
name: agent-evals-benchmarks
description: >-
  Design agent evaluations, Harbor/Terminal-Bench tasks, hybrid verifiers, calibrated
  LLM-as-Judge / Agent-as-a-Judge rubrics, and simulated-user evals. Use when building
  benchmarks, writing task verifiers, debiasing judges, or reporting pass@k vs. pass^k
  reliability metrics.
---

# Agent Evaluation & Benchmark Engineering

Engineering guide from Stanford CS 329Z (Lectures 10, 13, 15 and Assignments 1 & 2) for constructing non-gameable benchmarks, calibrating hybrid graders, and reporting trustworthy agent reliability metrics.

## When to use

- Designing a new agent benchmark or Harbor task (`instruction.md`, `Dockerfile`, `solve.sh`, hidden `tests/`).
- Choosing and combining Code-Based Graders, LLM-as-Judge, Agent-as-a-Judge, and Human calibration.
- Mitigating judge biases (position, verbosity, self-enhancement) or aligning evaluators to small sets of human labels (`AutoMetrics`).
- Measuring non-deterministic multi-turn or simulated-user agents with `pass@k` vs. `pass^k`.

## Core Decision Framework

| Evaluation Need | Recommended Approach | Key Constraint |
| :--- | :--- | :--- |
| Code fixes, DB mutations, exact values | **Code-based verifier** (`F2P`/`P2P` tests, state checks) | Isolate `tests/` from agent workspace; avoid overspecifying unrequested internals |
| Open-ended deliverables, policy adherence, UI state | **Hybrid (Code assertions + Rubric LM Judge)** | Require both programmatic checks and grounded rubric pass |
| Complex multi-file/workspace deliverables | **Agent-as-a-Judge** (judge explores repo/files) | Raises expert agreement (`~70% -> ~90%`) over static trace reading |
| Retries allowed + deterministic filter exists | Report **`pass@k`** alongside total trials $n$ | Never cherry-pick best of $n$ and report as `pass@1` |
| Side-effecting / user-facing single-shot reliability | Report **`pass^k`** alongside total trials $n$ | Exposes variance collapse across repeated runs |
| Scarce human feedback (`<100` labels) | **AutoMetrics** regression over rubric criteria + metrics | Always validate judge alignment against held-out human labels |

## Process

1. **Formulate task and protocol cleanly**: Define the 3 task components (Problem Statement, Reproducible Environment, Verifier) plus the Evaluation Protocol (attempts $n$, turn/time/token budgets, model settings, allowed tools/network). Keep instructions aligned 1-to-1 with verifier assertions.
   - *Done when*: Starting state scores `0.0`, an authentic `oracle` run scores `1.0` in a clean container, and wrong/shortcut solutions fail.
2. **Design and isolate the verifier**: Default to deterministic code/state checks wherever possible; layer rubric-based LM or Agent-as-a-Judge graders only for nuanced criteria. Physically isolate verifier scripts and hidden test data from the agent's container/workspace.
   - *Done when*: Agents cannot inspect or mutate tests, and false positives/false negatives are audited against sample trajectories.
3. **Calibrate and debias LM judges**: For pairwise grading, swap `(A, B)` order to neutralize position bias; control for length/verbosity; use a separate model family to avoid self-preference; calibrate rubric weights against a small human-labeled validation set.
   - *Done when*: Judge agreement with human ratings is measured and reported (`κ` or correlation), and swapped-order flips are resolved.
4. **Run multi-trial evals and report full receipts**: Execute $n$ independent trials per task, persist complete trajectories/logs/costs, compute `pass@k` or `pass^k` with error bars, and inspect failure traces before tuning prompts or harnesses.
   - *Done when*: Results record pinned model/harness/image versions, mean + variance, cost/turn metrics, and never tune on the held-out test split.

## Common Failure Modes

| Failure Mode | Symptom | Mitigation |
| :--- | :--- | :--- |
| **Task–Verifier Mismatch** | Agent solves the stated goal but fails hidden unstated regex/naming checks (False Negative) | Audit 1-to-1 mapping between `instruction.md` and `tests/`; test alternative valid solutions |
| **Verifier Loopholes / Reward Hacking** | Agent reads `.git`, mutates tests, or triggers `sys.exit(0)` (False Positive) | Isolate verifier env, wipe `.git`, run adversarial/cheat probes during task QA |
| **Judge Position & Verbosity Bias** | Longer or first-listed responses win regardless of accuracy | Randomize/swap pairwise order and apply length control |
| **Misleading Single-Run / Mean Reporting** | Reporting luckiest run as `pass@1`, or hiding `17%` `pass^2` behind `50%` mean | Run $n \ge 5$ trials, report $(k, n)$ with `pass@k` / `pass^k` and error bars |
| **Test-Set Overfitting (Goodhart's Law)** | High benchmark score paired with poor production performance | Keep test split untouched; iterate only on dev/slice and inspect raw trajectories |

## References

Read the matching reference file only when the current branch requires deep lecture detail:

- [references/l10-terminal-bench-task-design.md](references/l10-terminal-bench-task-design.md) — Read when building Harbor/Terminal-Bench tasks, writing `solve.sh` and `tests/`, running task QA, or visualizing trajectory diagnostics.
- [references/l13-eval-fundamentals-4tuple-benchmarks.md](references/l13-eval-fundamentals-4tuple-benchmarks.md) — Read when designing benchmark suites, separating Task Formulation from Evaluation Protocol, or auditing the 7 quality + 4 trustworthiness criteria.
- [references/l15-llm-as-judge-eval-infrastructure.md](references/l15-llm-as-judge-eval-infrastructure.md) — Read when building LM/VLM/Agent-as-a-Judge pipelines, debiasing judges, applying AutoMetrics, or choosing `pass@k` vs. `pass^k`.
