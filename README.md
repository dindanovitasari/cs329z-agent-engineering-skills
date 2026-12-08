# Stanford CS 329Z: Engineering AI Agents — Skill Pack

A modular 6-skill engineering playbook synthesized directly from **Stanford CS 329Z: Engineering AI Agents (Fall 2026)** taught by **Diyi Yang**, **Michael Ryan**, and **John Yang** ([cs329z.stanford.edu](https://cs329z.stanford.edu/)).

Each skill keeps its top-level `SKILL.md` concise (~70–90 lines) and uses progressive disclosure to link deep lecture-specific references in `references/`, grounded in the 17 published slide decks and the course's 3 companion GitHub repositories (`lecture5-frameworks`, `assignment1-harness`, `assignment2-harness`).

## Skill Routing Table

| Skill | Use When | CS 329Z Sources |
| :--- | :--- | :--- |
| [`agent-architecture-context`](agent-architecture-context/SKILL.md) | Choosing workflows vs. agents, designing harnesses/tool loops, using DSPy/LangGraph/Temporal, or managing context budgets, masking, compaction, and KV cache | L01, L02, L05, L06, `lecture5-frameworks`, `assignment1-harness` |
| [`agent-rag-tools-mcp`](agent-rag-tools-mcp/SKILL.md) | Designing chunking/contextual retrieval, BM25/DPR/ColBERT/RRF/RAPTOR, bounded agentic RAG, tool registries, text protocols, or MCP servers with split auth | L03, L04, `assignment1-harness` |
| [`agent-memory-multiagent`](agent-memory-multiagent/SKILL.md) | Adding cross-session memory (CoALA, MemGPT, Mem0, sleep-time compute), deciding SAS vs. MAS, or designing task ledgers, A2A, handoffs, and worktree isolation | L07, L08, `assignment1-harness` |
| [`agent-data-optimization`](agent-data-optimization/SKILL.md) | Optimizing prompts (`GEPA`, `MIPROv2`, `TextGrad`) vs. weights (`SFT`, `GRPO`, on-policy distillation), building data flywheels, or filtering tasks/traces against reward hacking | L09, L11, L12 |
| [`agent-evals-benchmarks`](agent-evals-benchmarks/SKILL.md) | Building Harbor / Terminal-Bench tasks, writing isolated verifiers, debiasing LLM/Agent-as-a-Judge, or reporting `pass@k` vs. `pass^k` | L10, L13, L15, `assignment2-harness` |
| [`agent-safety-specialized`](agent-safety-specialized/SKILL.md) | Threat-modeling agents (STRIDE), defeating prompt injection (`CaMeL`, `deny_rules`, sandboxing), preventing collusion, or designing coding ACIs and proactive `GUM`/interrupt-gate agents | L17, L18, L19, `assignment1-harness` |

## Full 19-Lecture Coverage Map

| Lecture | Title | Mapped Skill & Reference |
| :--- | :--- | :--- |
| L01 | Introduction — What Are Agentic Systems? | `agent-architecture-context` -> [`l01-foundations-compound-ai.md`](agent-architecture-context/references/l01-foundations-compound-ai.md) |
| L02 | LLMs for Builders | `agent-architecture-context` -> [`l02-llm-internals-context-engineering.md`](agent-architecture-context/references/l02-llm-internals-context-engineering.md) |
| L03 | Retrieval-Augmented Generation (RAG) | `agent-rag-tools-mcp` -> [`l03-rag-pipelines-agentic-retrieval.md`](agent-rag-tools-mcp/references/l03-rag-pipelines-agentic-retrieval.md) |
| L04 | Tool Use & Function Calling | `agent-rag-tools-mcp` -> [`l04-tool-use-mcp-api-scaling.md`](agent-rag-tools-mcp/references/l04-tool-use-mcp-api-scaling.md) |
| L05 | Frameworks & Orchestration | `agent-architecture-context` -> [`l05-frameworks-orchestration-harnesses.md`](agent-architecture-context/references/l05-frameworks-orchestration-harnesses.md) |
| L06 | Agent Design Patterns & Scaffolds | `agent-architecture-context` -> [`l06-agent-patterns-context-management.md`](agent-architecture-context/references/l06-agent-patterns-context-management.md) |
| L07 | Agent Memory Architectures | `agent-memory-multiagent` -> [`l07-agent-memory-architectures.md`](agent-memory-multiagent/references/l07-agent-memory-architectures.md) |
| L08 | Multi-Agent Systems | `agent-memory-multiagent` -> [`l08-multi-agent-coordination-failures.md`](agent-memory-multiagent/references/l08-multi-agent-coordination-failures.md) |
| L09 | Optimization | `agent-data-optimization` -> [`l09-prompt-and-weight-optimization.md`](agent-data-optimization/references/l09-prompt-and-weight-optimization.md) |
| L10 | Guest Lecture: Terminal-Bench (Alex Shaw & Ryan Marten) | `agent-evals-benchmarks` -> [`l10-terminal-bench-task-design.md`](agent-evals-benchmarks/references/l10-terminal-bench-task-design.md) |
| L11 | What Data Do Agents Need? | `agent-data-optimization` -> [`l11-agent-data-flywheels-synthesis.md`](agent-data-optimization/references/l11-agent-data-flywheels-synthesis.md) |
| L12 | Data Selection & Quality | `agent-data-optimization` -> [`l12-data-selection-quality-traces.md`](agent-data-optimization/references/l12-data-selection-quality-traces.md) |
| L13 | Evaluation Fundamentals & Benchmark Design | `agent-evals-benchmarks` -> [`l13-eval-fundamentals-4tuple-benchmarks.md`](agent-evals-benchmarks/references/l13-eval-fundamentals-4tuple-benchmarks.md) |
| L14 | Fireside Chat with Andrew Ng *(video-only, no slide PDF)* | General agent engineering themes integrated across L01/L05/L13 |
| L15 | LLM-as-Judge & Evaluation Infrastructure | `agent-evals-benchmarks` -> [`l15-llm-as-judge-eval-infrastructure.md`](agent-evals-benchmarks/references/l15-llm-as-judge-eval-infrastructure.md) |
| L16 | Guest Lecture: SWE-bench (Carlos Jimenez & Alexander Wettig, *video-only*) | SWE-bench evaluation & verification themes covered in L12, L13, L18, and HW2 |
| L17 | Agent Safety & Guardrails | `agent-safety-specialized` -> [`l17-agent-safety-privacy-guardrails.md`](agent-safety-specialized/references/l17-agent-safety-privacy-guardrails.md) |
| L18 | Coding & Software Agents | `agent-safety-specialized` -> [`l18-coding-software-agent-harnesses.md`](agent-safety-specialized/references/l18-coding-software-agent-harnesses.md) |
| L19 | Proactive Agents | `agent-safety-specialized` -> [`l19-proactive-agents-mixed-initiative.md`](agent-safety-specialized/references/l19-proactive-agents-mixed-initiative.md) |

## Validation

Run the built-in validator to verify frontmatter, required sections, reference links, and pack cleanliness:

```bash
python validate_skills.py
```

## Installation

Clone this repository into your agent's skills directory:

- **Claude Code (global)**:
  ```bash
  git clone https://github.com/dindanovitasari/cs329z-agent-engineering-skills.git ~/.claude/skills/cs329z-agent-engineering
  ```
- **Antigravity (global)**:
  ```bash
  git clone https://github.com/dindanovitasari/cs329z-agent-engineering-skills.git ~/.gemini/config/skills/cs329z-agent-engineering
  ```
- **Workspace / Project-specific** (shared with a team via VCS):
  ```bash
  git submodule add https://github.com/dindanovitasari/cs329z-agent-engineering-skills.git .agents/skills/cs329z-agent-engineering
  ```

Teammates fetch the submodule with `git submodule update --init`.

## Attribution & Disclaimer

This repository is an **independent community skill pack** synthesized from the publicly available lecture slides and MIT-licensed companion repositories (`lecture5-frameworks`, `assignment1-harness`, `assignment2-harness`) of **Stanford CS 329Z: Engineering AI Agents (Fall 2026)** by Diyi Yang, Michael Ryan, and John Yang ([cs329z.stanford.edu](https://cs329z.stanford.edu/)). It is not affiliated with, sponsored by, or officially endorsed by Stanford University.

Released under the [MIT License](LICENSE).

