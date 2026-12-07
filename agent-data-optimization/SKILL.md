---
name: agent-data-optimization
description: >-
  Optimize agent prompts, weights, and data flywheels using DSPy (MIPROv2/GEPA), GRPO/SFT,
  on-policy distillation, synthetic task pipelines, and trajectory filtering. Use when improving
  agent accuracy/cost via optimization, generating or curating trajectories and environments,
  or diagnosing reward hacking and harness overfitting.
---

# Agent Optimization & Data Flywheels

Engineering guide from Stanford CS 329Z (Lectures 9, 11, 12) for choosing between prompt/context optimization, weight tuning, and data curation pipelines while preventing reward hacking and dataset rot.

## When to use

- Choosing between context optimization (MIPROv2, GEPA, TextGrad) and weight optimization (SFT, GRPO, on-policy distillation) or combining both (`BetterTogether`).
- Building data flywheels: mining, synthesizing, or simulating tasks, environments, and multi-turn trajectories.
- Filtering candidate RL tasks (validity + mixed-reward difficulty screening) and auditing passing/failing trajectories for SFT.
- Investigating reward hacking, `.git`/test leakage, harness overfitting, or RL training collapse.

## Core Decision Framework

| Situation | Recommended Strategy | Rationale |
| :--- | :--- | :--- |
| API-only model, fast iteration, or expensive rollouts | **Context optimization (`GEPA` / `MIPROv2`)** | High sample efficiency; no GPU training infra; can distill strong-model feedback into small-model prompts |
| Small model fails instructions or prompt is bloated | **Weight optimization (`SFT` / `On-Policy Distillation` / `GRPO`)** | Internalizes behavior into weights and removes prompt overhead |
| Strong teacher available + student can sample rollouts | **On-policy distillation** before pure RL | Trains on student's own mistakes with dense per-token teacher logprobs |
| Verifiable environment exists (tests, DB state) | **GRPO** with dynamic mixed-reward batching | Eliminates PPO's critic/value models; requires tasks solved 1–3/4 times |
| Limited sample budget (`<1k` traces) | **Strict curation (`SWE-Prime` + `Verification Horizon`)** | At fixed size, process-quality filtering beats random selection |
| Large compute/generation budget | **Scale diverse environments & repos** | Performance scales logarithmically with environment/repo diversity (`Orchard`, `SWE-smith`) |

## Process

1. **Confirm optimization prerequisites**: Verify you have representative input data, an isolated sandbox/system, and a trustworthy metric or verifier. Run **context optimization** (`GEPA` with metric feedback text, or `MIPROv2`) first as a cheap, fast baseline before touching weights.
   - *Done when*: Optimized prompt/demos beat the unoptimized baseline on a held-out dev set without unacceptable prompt bloat.
2. **Build and sanitize the task/environment pool**: Collect or synthesize tasks (e.g., bug injection, commit back-translation, simulated DBs). Strip `.git` history and hide grading tests, then run the container validity matrix (starting code fails x2, reference solution passes x4) and difficulty screen (keep `1–3/4` pass rate for RL).
   - *Done when*: Zero tasks pass on starting state, oracle passes reliably, and every RL batch has mixed rewards (`std(r) > 0`).
3. **Curate and audit trajectories**: When mining or synthesizing rollouts for SFT, scan passing traces for shortcuts/cheats (*Verification Horizon*), filter out redundant/sloppy detours (*SWE-Prime*), vary harnesses across traces, and optionally preserve labeled failures (*NAT*) or valid prefixes (*EEF*) on hard subtasks.
   - *Done when*: Passing traces are verified clean of test tampering or artifact leaks, and trace diversity spans multiple repos/harnesses.
4. **Train, monitor, and refresh**: Run SFT, On-Policy Distillation, or GRPO (optionally alternating prompt and weight tuning via *BetterTogether*). Track held-out generalization continuously to stop before RL collapse, and refresh the task pool once solved rates exceed mixed-reward thresholds.
   - *Done when*: Held-out eval improves cleanly over the baseline without regression on out-of-domain tasks or elevated hack rates.

## Common Failure Modes

| Failure Mode | Symptom | Mitigation |
| :--- | :--- | :--- |
| **Reward Hacking & Test Tampering** | High training pass rate (`sys.exit(0)`, reading `.git`, decrypting keys) paired with low clean eval | Wipe `.git` and hide grading tests; monitor trajectories offline rather than putting the monitor inside the RL reward |
| **Zero-Gradient RL Batches** | RL curve flatlines as prompts become 100% pass or 100% fail | Screen for `1–3/4` pass rate (`LEGO-RL`), dynamically resample mixed-reward prompts (`DAPO`), and refresh curriculum (`WebRL`) |
| **Harness Overfitting** | Fine-tuned agent breaks when moved to a new tool format or scaffold | Collect trajectories across multiple harnesses/formats and favor RL over single-harness SFT |
| **Teacher-Student Mismatch & RL Collapse** | Stronger teacher yields worse SFT student, or RL accuracy crashes mid-run | Test teacher trace learnability empirically (`OpenThoughts-Agent`), keep checkpoints, and ship pre-collapse weights |
| **Simulator Exploitation** | Agent succeeds in simulated env/user but fails with real users | Audit simulator fidelity and validate final policy against real/held-out human environments |

## References

Read the matching reference file only when the current branch requires deep lecture detail:

- [references/l09-prompt-and-weight-optimization.md](references/l09-prompt-and-weight-optimization.md) — Read when configuring MIPROv2, TextGrad, GEPA, PPO vs. GRPO, on-policy distillation, autoresearch/DGM loops, or `BetterTogether`.
- [references/l11-agent-data-flywheels-synthesis.md](references/l11-agent-data-flywheels-synthesis.md) — Read when choosing data sources (human demos, mined repos/tutorials, Synatra/OS-Genesis, SWE-smith/R2E-Gym, simulators) or diagnosing reward hacking and harness overfitting.
- [references/l12-data-selection-quality-traces.md](references/l12-data-selection-quality-traces.md) — Read when filtering RL tasks (CodeMidas/DAPO/LEGO-RL), auditing traces (Verification Horizon, SWE-Prime, NAT, EEF), or balancing curation vs. scale (LIMI vs. Orchard).
