# L13: Evaluation Fundamentals & Benchmark Design

Source: Stanford CS 329Z Lecture 13 (*Evaluation Fundamentals & Benchmark Design* — Diyi Yang, Michael Ryan, John Yang).

## 1. Agent Benchmarks vs. Static LM Benchmarks

Static LM benchmarks (`response = LM(prompt)`) span exam (`MMLU`, `MMLU-Pro`, `GPQA`, `Humanity's Last Exam`), chat (`AlpacaEval`, `ChatbotArena`), and safety (`HarmBench`, `AIR-Bench`) suites. An **agent benchmark** differs fundamentally:
- **Input**: Task + environment (not just a text prompt).
- **Interaction**: Multi-turn `action <-> observation` loop over time.
- **Output**: Full trajectory + modified environment state.

**Why benchmarks matter**: (1) **Measurement** for empirical iteration over prompts/scaffolds/models, (2) **Direction** uniting research around shared problems, and (3) **Communication** via common yardsticks.

**Goodhart's Law warning**: *"When a measure becomes a target, it ceases to be a good measure."* ("Grade essays by length and you'll get long essays, not necessarily good ones.") Always pair benchmark scores with trajectory audits and domain-specific evals.

## 2. Two-Part Decomposition: Task Formulation + Evaluation Protocol

| Component | Sub-Elements | Design Questions |
| :--- | :--- | :--- |
| **1. Task Formulation** | **Problem Statement**, **Environment**, **Verification (Scorer)** | What deliverable is expected? What starting workspace/assets exist? How is final state/trajectory scored? |
| **2. Evaluation Protocol** | Attempts ($n$), **Termination / Stopping Criteria** (turns, wall-clock, token/cost budget), LM settings (reasoning effort, temperature), Allowed harness/tools/network, Aggregation dimensions | Are results compared fairly across models using identical harness, budgets, and settings? |

### Representative Agent Benchmarks
- **Text / Simulators**: `TextWorld` (procedural text quests), `ALFWorld` (3D household tasks as text games).
- **Coding & Terminal**: `SWE-bench` (real Python repo issues + unit tests), `Terminal-Bench` (89 container CLI workflows), `CodeClash` (multi-round head-to-head repo tournaments given goals rather than instructions).
- **Web & Desktop (CUA)**: `WebShop` (e-commerce match), `WebArena` (self-hosted GitLab/shopping/forums/maps), `OSWorld` (desktop OS screenshots + final system state), `BrowseComp` (obscure web facts: hard to find, easy to verify).
- **Policy & Long-Horizon**: `$\tau$-bench` (LLM-simulated user + final DB state), `VendingBench` (multi-day business sim scored by net worth), `AIRS-bench` (20 ML research tasks from idea to experiments vs. human SOTA).

## 3. Seven Properties & Verification Tradeoffs

Benchmarks follow a lifecycle of **Propose -> Adapt -> Saturate -> Replace**:
- *Exams*: `MMLU -> MMLU-Pro -> GPQA -> HLE`
- *Math*: `GSM8K -> MATH -> AIME -> FrontierMath`
- *Chat*: `MT-Bench -> AlpacaEval (length-controlled) -> Arena-Hard`
- *Coding*: `SWE-bench Verified -> Multilingual -> Pro -> DeepSWE`
- *CUA / Web*: `WebShop -> WebArena -> OSWorld -> BrowseComp`
- *Terminal*: `Terminal-Bench 1.0 -> 2.1 -> 4.0`
- *Tool Use*: `ToolEmu -> tau-bench -> tau^2-bench`

**Verification Tradeoffs on Natural Open-Ended Tasks** (e.g., "Write a great TV show", Slide 58):

| Approach | How It Grades | Failure / Tradeoff |
| :--- | :--- | :--- |
| **LM-as-a-Judge** | Rubric scoring by LM | Favors length and own style; gameable; varies by prompt/judge |
| **Live Evaluation** | Release and measure real ratings/retention | Confounded by marketing; 1 sample per release; months per data point |
| **Heuristics / Proxies** | Awards or critic scores | Subjective, small juries, sparse winners, lagging signal |

### Good Benchmark Checklist (7 Properties)
- [ ] **Challenging**: Meaningful headroom for current frontier models?
- [ ] **Natural**: Reflects real work rather than contrived difficulty?
- [ ] **Discriminative**: Separates strong vs. weak systems with fine-grained signal?
- [ ] **Easy to Run**: Single setup script, explicit system requirements, CLI flags (no code edits)?
- [ ] **Easy to Verify**: Automated, reliable, non-gameable verification?
- [ ] **Interpretable**: Preserves trajectories/logs so engineers can diagnose failures?
- [ ] **Durable**: Resistant to training contamination, memorization, and reward hacking?

## 4. Four Pillars of a Trustworthy Score

- [ ] **Fair**: Matched official harness/tools, turn/time/cost budgets, model settings, attempts, and network rules (or explicitly documented every deviation).
- [ ] **Reproducible**: Pinned and recorded exact model snapshots, harness commits, dataset versions, and container image hashes.
- [ ] **Transparent**: Reported run counts, error bars/variance, token/dollar costs, and any excluded tasks (`70%` vs. `67%` may sit inside error bars while costing `3x` more per task).
- [ ] **Honest**: Never tuned prompts/harnesses on the held-out test set, never cherry-picked the luckiest of 10 runs as `pass@1`, and shipped the exact evaluated system.
