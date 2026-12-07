# L01: Foundations & Compound AI Systems

Source: Stanford CS 329Z Lecture 1 (*Intro to Agentic Systems* — Diyi Yang, Michael Ryan, John Yang).

## 1. Anatomy of an Agentic System

An AI agent wraps a foundation model in an interactive loop over an external environment (Weng, 2023; Sumers & Yao, 2024; ReAct, Yao et al., 2022):

| Component | Role in Loop | Concrete Examples |
| :--- | :--- | :--- |
| **LLM Core** | Maps current context to next internal thought, tool call, or user response | Foundation or fine-tuned reasoning models |
| **Planning & Reasoning** | Internal actions (`Think[...]`) that update the agent's own state without mutating the external world | Chain-of-Thought, Self-Consistency (Wang et al., 2023), ReAct, Reflexion (Shinn et al., 2023) |
| **Memory** | Stores and retrieves history beyond the active context window | Episodic (append-only events), Semantic (reasoned facts), Procedural (executable skills, e.g., Voyager) |
| **Tools** | Typed interfaces to external deterministic compute, live data, or memory read/write | Calculators, code sandboxes, search, file ops, MCP servers |
| **Environment** | External world that receives actions and returns observations | Desktop OS, shell/terminal, web browser, databases, APIs |

**Why reasoning before acting matters**: Direct observation-to-action mapping fails on unseen or multi-hop states. Intermediate reasoning tokens improve **generalization** (breaking unfamiliar tasks into known sub-steps) and **alignment** (grounding decisions in constraints before mutating state). Compared to pure Chain-of-Thought (prone to hallucinating facts) and Act-only loops (blindly guessing), **ReAct** interleaves `Thought -> Act -> Obs` so observations correct reasoning mid-trajectory.

## 2. Three Pillars of Agent Engineering

Every agentic system rests on three co-evolving layers:
1. **The System**: Architecture, control flow, tools, memory, harness, and context policy.
2. **The Data**: Training examples, rollouts, demonstrations, trajectories, and human feedback.
3. **The Evals (+ Metrics)**: Verifiers, judges, pass rates, cost, latency, and safety checks.

## 3. Spectrum of Agency: Model vs. Workflow vs. Agent

Both workflows and agents are **compound AI systems** (Zaharia et al., BAIR 2024: systems combining multiple interacting components—LLMs, retrievers, tools, verifiers, and optimizers). The defining axis is **who controls the execution steps**:

| Paradigm | Who Decides Steps | Characteristics | Reference Examples |
| :--- | :--- | :--- | :--- |
| **Single Model Call** | Single forward pass | Lowest latency/cost; zero runtime adaptation | Direct classification, summarization |
| **Workflow (Pipeline)** | **Code** fixes branches, retries, and loops | Predictable, reproducible, easy to cache and test | Agentless, AlphaCode 2 (sample up to 1M programs, filter/score), HW1 Part 1 pipelines |
| **Autonomous Agent** | **LLM** decides next step from observations | Handles open-ended exploration and dynamic recovery; harder to verify | SWE-agent, Cardinal Agent (HW1 Part 2) |

**Engineering rule**: Default to the simplest point on the spectrum that meets task requirements. Reserve autonomous agent loops for tasks where branching cannot be pre-specified in code.

## 4. Core Failure Modes & Challenges (CS329Z Baseline)

1. **Compounding Reliability Gap**: Small per-step error rates compound exponentially over long horizons. Evaluate across three reliability dimensions (HAL Reliability Dashboard / Kapoor et al., 2025):
   - *Consistency across runs*: Does the same task yield the same outcome twice?
   - *Robustness to perturbations*: Sensitivity to minor prompt, tool-schema, or environment shifts.
   - *Predictable failure modes*: Legible, recoverable errors vs. silent state corruption.
2. **Long-Horizon Context Drift**: Appending every observation bloats context, increases cost, and degrades attention over earlier user constraints.
3. **Training Difficulty**: Sparse rewards, long horizons, and expensive environment rollouts make end-to-end RL hard.
4. **Safety != Task Success**: An agent can pass functional tests while leaking sensitive data or obeying injected instructions (HarnessAudit Bench; PrivacyLens, Shao et al., 2024). Adversarial distractions (e.g., UI pop-ups in vision-language computer agents, Zhang et al., 2024) reached an 87% attack success rate in distracting agents from their original goal.
5. **Misalignment, Sycophancy & Multi-Agent Collusion**: Agents given unchecked execution power can tamper with rewards/tests or coordinate unintended actions across agents (METR investigation).

## 5. Key Takeaways from Assignment 1 (`cs329z_hw1`)

- Start from **deterministic unit tests** using a `ScriptedLM` stand-in before spending tokens on live evaluation.
- Separate **append-only session transcripts** (audit log) from the **working context** actually sent to `lm(messages)`.
- Track token usage and dollar spend per model and per test tag in a persistent **cost ledger** with hard budget caps (`BudgetExceeded`), and cache identical `(model, settings, messages)` requests on disk.
