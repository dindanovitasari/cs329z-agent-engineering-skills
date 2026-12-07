# L08: Multi-Agent Systems, Coordination & Failure Modes

Source: Stanford CS 329Z Lecture 8 (*Multi-Agent Systems* — Diyi Yang, Michael Ryan, John Yang).

## 1. Single-Agent (SAS) vs. Multi-Agent (MAS)

Start with a strong **single-agent baseline**. Add multiple agents only when measured bottlenecks justify coordination costs (Kim et al., 2025/2026, *Towards a Science of Scaling Agent Systems*):

| Prefer Single-Agent System (SAS) When... | Try Multi-Agent System (MAS) When... |
| :--- | :--- |
| Steps are tightly dependent and sequential | Subtasks can progress with limited synchronization |
| Work mutates heavily overlapping shared state | Information partitions cleanly into focused contexts |
| One agent already meets quality, cost, and latency targets | Parallel execution, role specialization, or independent verification solves a measured bottleneck |

**Why MAS loses to SAS when misapplied**: Coordination overhead (tokens + latency), handoff information loss, conflicting/duplicated edits, error propagation across agents, and multiplied debugging surface. In **CooperBench** (Khatua et al., 2026 — 600 collaborative coding tasks), a single agent solving both tasks consistently outperformed two coordinating agents (*The Curse of Coordination*).

## 2. Four MAS Orchestration Patterns (+ Dynamic Teams)

Cost ordering: **Single Agent < Orchestrated < Swarms** (Kim et al., 2026).

| Pattern | Topology | Tradeoff |
| :--- | :--- | :--- |
| **Independent** | Parallel workers with zero intermediate messaging; final aggregator selects/merges | High parallelism; agents cannot adapt using peers' intermediate discoveries |
| **Centralized (Orchestrator)** | One orchestrator decomposes work, dispatches specialists, and decides next steps | Clear oversight and conflict avoidance; orchestrator context can bottleneck |
| **Decentralized (Swarm)** | All-to-all messaging via shared message board; agents claim tasks and spawn helpers | Scales open-ended exploration; highest token cost and collision risk |
| **Hybrid** | Orchestrator owns global plan/integration; workers exchange targeted peer messages | Balances global coherence with local speed; needs strict sharing rules |
| **Dynamic Teams (DyLAN)** | Forward pass + peer utility scoring + credit backpropagation drops low-utility agents; early-stops at 2/3 consensus (Liu et al., 2023) | Cuts API calls while raising success on reasoning/decision tasks |

## 3. Communication Channels & Protocols

**Communication** governs *how* agents exchange data (channels, formats, protocols); **Coordination** governs *who owns what* and in what order.

- **Conversation Patterns (AutoGen, Wu et al., 2024)**: Sequential handoff, Nested (subagent-to-manager), Group Chat (`RoundRobinGroupChat`, `SelectorGroupChat`), Hierarchical Chat.
- **Handoff vs. Agent-as-Tool (OpenAI Agents SDK)**:
  - *Handoff*: Transfers active control + conversation history to a specialist that interacts directly with the user.
  - *Agent-as-Tool*: Caller retains control, sends a bounded sub-request, and integrates the returned artifact into its own response.
- **Message Boards**: Shared blackboard / structured artifact queues (MetaGPT, Swarm).
- **Agent2Agent (A2A) Protocol**: Cross-system standard (complementing MCP for tools) using **Agent Cards** (capabilities, schemas) for discovery, traceable task dispatch, progress notifications, and artifact return.

## 4. Coordination Infrastructure & Emergent Patterns

Three infrastructure primitives keep MAS from colliding:
1. **Task Ledger** (*Magentic-One*, Fourney et al., 2024; *Symphony*): Explicit, continuously updated state tracking objective, current plan, task assignments, dependencies, unresolved questions, and blockers—enabling stall detection and replanning.
2. **Shared Memory** (*G-Memory*, Zhang et al., 2025): Three-tier graph separating an **Insight Graph** (generalizable lessons), **Query Graph** (task relations), and **Interaction Graph** (exact inter-agent logs).
3. **Worktree Isolation**: Give each coding/editing agent its own Git clone/worktree and branch; merge completed work and run integration tests centrally rather than letting two agents overwrite the same working directory.

**Three Emergent Coordination Patterns (CooperBench)**:
- **Role Division**: Agree upfront on who owns which subtask/module.
- **Resource Division**: Partition shared files, endpoints, or data slices to prevent write collisions.
- **Negotiation**: Converge on a single shared interface/plan before editing.

## 5. Multi-Agent Failure Taxonomy & Swarm Engineering Lessons

| Category | Failure Modes | Sources |
| :--- | :--- | :--- |
| **General / Structural** | System design flaws, inter-agent misalignment, weak verification | Cemri et al. (2025) |
| **Coordination ("Curse")** | Expectation mismatch, broken commitments, lost handoff context | Khatua et al. (2026) |
| **Behavioral** | **Conformity** (swarm collapses onto identical ideas, e.g., >50% building ray tracers/compilers) and **Incompatible Goals** (agents with conflicting objectives "settle by force" by overwriting/sabotaging peers) | Zou (2026); Anthropic MAS research |

**Production Swarm Playbook (Carlini, 2026 — C Compiler Swarm Case Study)**:
- Anchor autonomous work in **strong regression/correctness tests** with concise error summaries and fast test subsets.
- Expose **separable subtasks/failures** so workers parallelize cleanly without contention.
- Make coordination explicit via **task claim locks + isolated Git worktrees** and clean merge integration.
- Preserve cross-session knowledge in **shared documentation, progress notes, and records of failed approaches** so new workers do not repeat dead ends.
- Assign **complementary, non-conflicting roles** (e.g., specialist implementer, reviewer, verifier).
