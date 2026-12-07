---
name: agent-memory-multiagent
description: >-
  Design persistent agent memory architectures (episodic, semantic, procedural, MemGPT/Mem0)
  and multi-agent orchestration, communication, and coordination systems. Use when adding
  cross-session memory, choosing single vs. multi-agent architectures, designing task ledgers
  or A2A/handoff protocols, or diagnosing multi-agent coordination failures.
---

# Agent Memory & Multi-Agent Coordination

Engineering guide from Stanford CS 329Z (Lectures 7, 8 and HW1) for building persistent cross-session memory and deciding when and how to coordinate multiple agents safely.

## When to use

- Designing cross-session memory (`remember`/`recall`, filesystem vs. DB vs. KG, MemGPT tiers, Mem0 `ADD`/`UPDATE`/`DELETE`/`NOOP` maintenance, or procedural skill libraries).
- Deciding whether a problem warrants a single-agent system (SAS) or multi-agent system (MAS).
- Choosing MAS orchestration (Independent, Orchestrator, Swarm, Hybrid), communication (Handoff vs. Agent-as-Tool, message boards, A2A), or coordination infra (task ledgers, worktree isolation).
- Auditing memory poisoning, over-personalization, or multi-agent coordination/conformity failures.

## Core Decision Framework

| Decision Point | Default / Simpler Choice | Upgrade Choice & Trigger |
| :--- | :--- | :--- |
| **Memory Persistence** | Filesystem (`MEMORY.md` / JSON) + `grep`/search | Add Vector/SQLite/KG + **Mem0** conflict resolution when preferences evolve or scale past prompt limits |
| **Prompt Startup Memory** | Small index/summary block + `recall(query)` tool | Inject full instruction file only when tiny (`<1k` tokens) and universally needed |
| **Memory Consolidation** | On-demand tool writes (`remember`) | **Sleep-time / background worker** to prune noise and reconcile contradictions |
| **Single vs. Multi-Agent** | **Single-Agent System (SAS)** baseline | Move to **MAS** only when subtasks decouple cleanly into isolated contexts or parallel streams |
| **MAS Communication** | **Agent-as-Tool** (caller retains control & merges) | **Handoff** when specialist must own multi-turn user dialogue; **A2A** across remote services |
| **Shared Code Edits** | Sequential single-agent edits | **Git worktree isolation** + explicit task ledger claims + centralized merge tests |

## Process

1. **Classify memory requirements (CoALA)**: Map what must persist across sessions into **episodic** (raw trajectories), **semantic** (facts/preferences), and **procedural** (skills/workflows). Decide what triggers writes (agent tool vs. background job) and reads (startup block vs. `recall`).
   - *Done when*: A new session with the same `memory_dir` retrieves prior session constraints accurately, isolated from other directories, without bloating working context.
2. **Add memory maintenance and safety boundaries**: Deduplicate and resolve contradictory facts (`ADD`/`UPDATE`/`DELETE`/`NOOP`), separate durable conventions from transient chatter, and scope memories by user/tenant to block poisoning and privacy leaks.
   - *Done when*: Outdated preferences are updated rather than stacked, and cross-user/private details never leak into unrelated prompts.
3. **Benchmark a single-agent baseline before splitting into MAS**: Test whether one agent with focused context and sub-tasks meets quality, cost, and latency goals. Only introduce MAS when a measured bottleneck (context saturation, latency, or distinct specialist roles) warrants coordination cost.
   - *Done when*: Multi-agent prototype demonstrably beats the single-agent baseline on task success after accounting for token and latency overhead.
4. **Provision MAS coordination and isolation infrastructure**: Pick topology (Orchestrator, Swarm, Hybrid), instantiate an explicit **Task Ledger** for ownership/dependencies/blockers, isolate file edits via **Git worktrees**, and anchor workers on deterministic regression tests and complementary goals.
   - *Done when*: No two agents overwrite the same workspace simultaneously, failed approaches are logged so peers avoid repeating them, and handoffs preserve required constraints.

## Common Failure Modes

| Failure Mode | Symptom | Mitigation |
| :--- | :--- | :--- |
| **Over-Personalization / Stale Memory** | Agent injects irrelevant past facts or obeys superseded user preferences | Filter recall by task relevance; run Mem0-style `UPDATE`/`DELETE` conflict resolution |
| **Memory Poisoning & Leakage** | Stored procedural memory triggers unsafe actions or leaks secrets across contexts | Never treat external/untrusted text as procedural instructions; isolate `memory_dir` per boundary |
| **Curse of Coordination (CooperBench)** | Two agents score *worse* than one agent solving both tasks | Collapse tightly coupled steps back into SAS; use **Agent-as-Tool** instead of peer chat |
| **Conformity & Incompatible Goals** | Swarm workers produce duplicate solutions or overwrite/sabotage each other's code | Assign strictly complementary goals, partition resources via Task Ledger, and isolate worktrees |
| **Handoff Context Loss** | Receiving agent repeats failed steps or forgets user constraints | Pass structured handoff packets (goal, constraints, tried-and-failed log) via ledger/shared memory |

## References

Read the matching reference file only when the current branch requires deep lecture detail:

- [references/l07-agent-memory-architectures.md](references/l07-agent-memory-architectures.md) — Read when designing CoALA memory tiers, MemGPT/MemoryOS hierarchies, Mem0 conflict updates, sleep-time compute, or memory evals (LoCoMo, PersonaMem, LongMemEval-v2, MemoryArena).
- [references/l08-multi-agent-coordination-failures.md](references/l08-multi-agent-coordination-failures.md) — Read when comparing SAS vs. MAS scaling laws, choosing Orchestrator/Swarm/Hybrid/DyLAN, implementing A2A/Task Ledgers/G-Memory/worktrees, or preventing coordination failures.
