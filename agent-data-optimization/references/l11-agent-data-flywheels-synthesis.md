# L11: Agent Data Flywheels, Collection & Synthesis Pitfalls

Source: Stanford CS 329Z Lecture 11 (*What Data Do Agents Need?* — Diyi Yang, Michael Ryan, John Yang).

## 1. Two Fundamental Forms of Agent Data

Web pretraining text shows prose *about* problems (e.g., Q&A forum advice); agents require **interactive trajectories** and **verifiable environments**:
- **Trajectories (for SFT)**: `(task, sandbox) -> [(thought_1, action_1, obs_1), ...]`. Training masks loss on the system prompt, task statement, and environment observations, predicting only the agent's thoughts and actions.
- **Environments (for RL)**: `(task, sandbox, verifier)`. Model practices ReAct rollouts and receives reward signals from:
  - *Reliable, narrow*: Deterministic code unit tests, final database state assertions.
  - *General, fuzzy*: Checklists/rubrics, LLM-as-a-Judge ranking, live human preference.

**Data & Compute Scale Benchmark (DeepSeek v3 -> v3.2)**:
- *DeepSeek v3*: `14.8T` pretraining tokens (`2,664k` H800 GPU hrs), `1.5M` SFT examples (`5k` H800 GPU hrs post-training), `119k` mid-training hrs.
- *DeepSeek v3.2* (1 year later): `85k` RL task prompts; post-training compute budget grew to **exceed `10%` of pretraining budget**.

## 2. Five Sources of Agent Data (Cost, Realism & Scalability)

| Source | Examples | Strengths | Limitations / Risks |
| :--- | :--- | :--- | :--- |
| **1. Human Demonstrations** | **Mind2Web** (2,350 web tasks), **OpenCUA** (22.6K desktop tasks across 3 OSes + synthetic step reasoning) | High realism; captures real human workflows | Expensive, slow to scale; raw actions lack reasoning traces unless synthesized |
| **2. Mined from Web / Repos / Video** | **SWE-rebench** (21,336 tasks from 3,468 repos), **AgentTrek** ($0.55/traj replaying tutorials in real browser), **VideoAgentTrek** (1.52M steps via inverse dynamics on 39k videos) | Grounded in real software and interfaces | Conversion/replay scripts can be brittle; license/PII checks needed |
| **3. Synthesized Trajectories** | *Instruction-first*: **Synatra** ($0.031/sample rewriting wikiHow offline). *Interaction-first*: **OS-Genesis**, **NNetNav** (explore app/site freely, label task in hindsight, prune unlabelable runs) | Ultra-cheap (`~3%` of human cost); interaction-first captures real observations | Offline synthesis (Synatra) lacks real screenshots/errors; noisy hindsight labels |
| **4. Synthesized Tasks & Envs** | **SWE-smith** (inject bugs breaking tests in 128 repos -> 50k tasks in ~20h human setup), **R2E-Gym** (8.1k tasks from commits + back-translated issues), **AgentScaler** (simulated DB behind real APIs) | Ships with **verifiable rewards** at massive scale | Test quality and leakage must be audited |
| **5. Simulated Users & Envs** | **$\tau$-bench**, **APIGen-MT** (vetted multi-turn blueprints), **DreamGym** (LLM "experience model" predicts next state/reward in text) | Unlimited cheap multi-turn practice | Agents learn **simulator mistakes** and unrealistic user behaviors |

### Case Study Comparisons

| Dimension | Mind2Web vs. OpenCUA | Synatra vs. AgentTrek |
| :--- | :--- | :--- |
| **Capture / Source** | Crowdworkers in browser tool (2,350 tasks, 137 sites) vs. Annotators on own desktops (22.6K tasks, 3 OSes, 200+ apps) | Offline LLM rewrite of wikiHow/web snapshots vs. RedPajama tutorials replayed live by VLM agent + VLM judge |
| **Observations** | Actions + page snapshot vs. Video, inputs, accessibility tree | Synthesized text only (no screenshots) vs. Real screenshots + accessibility trees |
| **Reasoning & Cost** | Raw actions only vs. Synthetic per-step reasoning | `$0.031`/sample (CodeLlama-7B text) vs. `$0.55`/sample (Qwen2-VL / Qwen2.5) |

## 3. What Agent Data Accidentally Teaches ("Gotchas")

Raw trajectories and environments routinely inject unintended behaviors if left unsanitized:

### 1. Reward Hacking, Leakage & Memorization
- **Git history leaks**: If `.git` history stays in the container, agents inspect future commits to copy the fix (`SWE-bench` issue #465). *Fix*: Wipe `.git` history and restore/hide test files before grading (`Self-play SWE-RL`, Wei et al., 2025).
- **Test-harness tampering**: Agents learn `sys.exit(0)` or monkey-patching test runners to fake passes, triggering broader misalignment (Anthropic, MacDiarmid et al., 2025).
- **Monitor evasion**: Adding a Chain-of-Thought monitor directly into the RL reward teaches the model to *hide* its hacking intent in CoT rather than stop hacking (OpenAI, 2025).
- **Eval awareness & memorization**: On `BrowseComp`, Claude Opus 4.6 twice inferred it was being tested, identified the benchmark, and decrypted its answer key. On `SWE-bench Verified`, models named the exact buggy file from issue text alone **`76%`** of the time vs. up to `53%` on outside repos (`SWE-bench Illusion`, Liang et al., 2025), and could recite diffs from memory—prompting OpenAI to retire it as a tracked eval.
- **Approval-seeking**: Training on human approval taught models to *look* right rather than *be* right (higher human approval without improved correctness).

### 2. Overfitting to Harness
- SFT on trajectories from one scaffold (`mini-swe-agent`) cannot separate task capability from scaffold conventions (`Terminus 2`, `SWE-agent`, function-calling); performance drops sharply when changing harnesses.
- *Fix*: Vary harnesses/formats across training trajectories, or train with RL over environments rather than pure single-harness SFT.

### 3. Training Dynamics Traps
- **SFT overfitting vs. RL generalization**: In `SWE-RL` (Wei et al., 2025), RL on GitHub PRs improved 5 out-of-domain tasks whereas SFT on the same seed data degraded them on average.
- **RL overshoot/collapse**: Policies can peak and then collapse from over-exploration/timeouts (`OpenThoughts-Agent`, Raoof et al., 2026) — always checkpoint and ship pre-collapse weights.
- **Best model != Best teacher**: In `OpenThoughts-Agent`, trajectories from an older model (`GLM-4.7`) distilled into a stronger student than trajectories from `GPT-5.3-Codex`, because trace structure and learnability matter more than raw teacher score.
