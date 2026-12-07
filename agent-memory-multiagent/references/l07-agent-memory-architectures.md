# L07: Agent Memory Architectures

Source: Stanford CS 329Z Lecture 7 (*Agent Memory Architectures* — Diyi Yang, Michael Ryan, John Yang) and `assignment1-harness` (Problem 12).

## 1. Why Memory & The Four Memory Types (CoALA Taxonomy)

Without persistent memory, agents suffer three failures: **loss of procedure** (re-teaching workflows every session), **loss of knowledge** (forgetting user facts/rules across sessions), and **loss of progress** (losing earlier goals over long horizons).

Following CoALA (Sumers et al., 2024), separate memory into four types across **parametric** (weights) vs. **context** (external/retrieved):

| Memory Type | What It Holds | Parametric Form | Context / External Form |
| :--- | :--- | :--- | :--- |
| **Working Memory** | Active observations, goals, user input, internal reasoning | N/A | Current LLM context window |
| **Episodic Memory** | Sequences of past behaviors / trajectories / raw chat logs | N/A | Append-only logs, retrieved past runs (Generative Agents) |
| **Semantic Memory** | Facts about the world, user preferences, domain knowledge | Pre-trained weights | Retrieved facts, user profile files, knowledge graphs |
| **Procedural Memory** | Rules and reusable *how-to* skills governing behavior | Instruction-following weights | Skill files, code libraries (Voyager), induced workflows (AWM) |

## 2. Design Axes & Storage Backends

Design every memory system around three questions:
- **What** gets stored/retrieved: facts, preferences, skills/workflows, or conversation progression.
- **When** storage/retrieval triggers: agent-invoked tools (`remember`/`recall`), background workers, or session-boundary hooks.
- **How** it is backed on disk:
  1. **Filesystem** (Markdown/JSON hierarchy): Agents manage via `grep`, `ls`, `read`/`edit`; adds natural hierarchy. *In LongMemEval-v2, filesystem memory outperformed pure retrieval when paired with strong reasoning models.*
  2. **Database**: Vector DB (semantic similarity), SQLite (structured metadata filtering), and BM25 (exact IDs/terms).
  3. **Knowledge Graph** (e.g., Zep / Rasmussen et al., 2025): Models entities, relations, and temporal validity as preferences evolve.

## 3. Four Architectural Patterns

### Pattern 1: Learning Procedures from Experience
- **Voyager Skill Library** (Wang et al., 2023): Stores verified executable code skills indexed by embedding descriptions; enabled crafting diamond tools in 102 iterations vs. never without it.
- **Agent Workflow Memory (AWM)** (Wang et al., 2024): Induces reusable step-by-step sub-routines from past successful trajectories and injects them into the system prompt.
- **Skill Files** (progressive disclosure): Markdown skill packages loaded only when triggered.
- *Limitation*: Procedural memories can become brittle in dynamic environments when UIs/APIs change (Cao et al., 2026).

### Pattern 2: Tiered Memory Hierarchy
- **MemGPT / Letta** (Packer et al., 2023/2024): Gives the LLM explicit tools to manage its own memory tiers—a small, size-bounded **working context** (`write`/`replace`) kept in the prompt, backed by **recall storage** (searchable FIFO conversation logs) and **archival storage** (vector/string-indexed long-term store).
- **MemoryOS** (Kang et al., 2025): Splits storage into Short-Term, Medium-Term, and Long-Term Persona Memory.
- **Prompt-Startup Policy Tradeoff (HW1 Problem 12)**: Loading a whole `MEMORY.md` at session start guarantees discovery but wastes tokens if large; keeping only a compact summary/index in prompt and relying on `recall(query)` saves budget—if the prompt signals *what* exists to recall.

### Pattern 3: Reflective Memory Consolidation
- **Reflexion** (Shinn et al., 2023) & **Generative Agents** (Park et al., 2023): Periodically reflect on raw episodic streams (scored by recency, importance, relevance) to synthesize higher-level semantic insights before saving.

### Pattern 4: Background Memory Maintenance
- **Sleep-Time Compute** (Lin et al., 2025 / Letta): Run offline reflection during idle time (or nightly cron, e.g., OpenClaw 3 AM job) to reorganize raw traces into clean memories before the next user turn.
- **A-Mem** (Xu et al., 2025): Dedicates an agent solely to indexing, linking, and updating memories.
- **Mem0** (Chhikara et al., 2025): Background conflict-resolution workflow outputs four explicit actions—**`ADD`**, **`UPDATE`**, **`DELETE`**, or **`NOOP`**—to keep evolving user preferences consistent instead of accumulating contradictory facts.

## 4. Evaluating Agent Memory

Good memory benchmarks must satisfy four criteria: **Realistic**, **Long-Context**, **Challenging**, and **Verifiable**:
- **LoCoMo** (Maharana et al., 2024): 16.6k-token multi-turn QA; showed models often fail to *use* memories even when retrieved.
- **PersonaMem** (Jiang et al., 2025): Up to ~1M tokens tracking evolving user preferences; Mem0-style conflict updates improve accuracy on recent preference shifts.
- **LongMemEval-v2** (Wu et al., 2026): Hundreds of millions of trajectory tokens across 100–500 distractor haystacks.
- **MemoryArena** (He et al., 2026): Real multi-step verifiable tasks with progressively accumulating constraints across long horizons (exposes memory-controller weaknesses).

## 5. Open Risks & Pitfalls

1. **What to Remember vs. Forget**: Relevance at write time is uncertain; keeping everything spikes retrieval noise and cost, while aggressive deletion drops unresolved commitments (Ma et al., 2026). Distinguish durable facts/conventions from jokes or one-off noise.
2. **Memory Poisoning & Privacy**: Poisoned procedural memories can trigger unsafe behaviors (Chen et al., 2024), and cross-context memory recall can leak private user details to unintended third parties (Shao et al., 2025).
3. **Over-Personalization**: LLMs eagerly force retrieved memories into unrelated tasks (Hu et al., 2026); filter relevance strictly and respect user preference boundaries.
