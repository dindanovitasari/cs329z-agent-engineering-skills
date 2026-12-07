# L18: Coding & Software Agent Harnesses

Source: Stanford CS 329Z Lecture 18 (*Coding & Software Agents* — Diyi Yang, Michael Ryan, John Yang).

## 1. Formal Definition & Historical Arc

A **coding agent** is a ReAct instantiation where the **environment is a terminal** and the **action space is bash / code execution** (`InterCode`, Yang et al., 2023; `SWE-agent`, Yang et al., 2024).

- **1950s–1980s (Symbolic)**: Compilers ("automatic programming"), inductive synthesis (from I/O examples), deductive synthesis (formal specs -> proofs).
- **2010s–2020 (Early Neural)**: Natural language as specification; token/AST embeddings (`code2vec`, `CodeBERT`), seq2seq (`NL2Bash`, `CodeXGLUE`, `CodeT5`), and text-similarity metrics (`CodeBLEU`).

**Three Paradigm Shifts in Code Evaluation**:
1. **Text Similarity -> Execution (`HumanEval`, Chen et al., 2021)**: Code similarity fails because functionally identical programs look syntactically different; evaluate via 164 unit-tested Python functions instead.
2. **One-Shot Generation -> Interactive Terminal Loop (`InterCode`)**: Humans code in a write -> execute -> revise loop; every tested model improves unilaterally when given terminal execution feedback.
3. **Isolated Functions -> Repository-Scale Engineering (`SWE-bench`, Jimenez et al., 2024)**: Real repos introduce long contexts, complex dependency graphs, code style constraints, and cross-file side effects mined from real GitHub issue-PR pairs.

## 2. Why Raw Terminals Fail LMs & How ACIs Help

Directly plugging an LLM into `bash`/`vim` fails because LMs differ from human developers:
- Take discrete turn-by-turn steps (cannot continuously watch interactive GUIs or TUIs like `vim`).
- Highly sensitive to noisy/flooded `stdout` and malformed partial edits.
- Suffer **cascading failures** where one bad command pollutes subsequent context—pruning errant/failed actions from history and building clean **Agent-Computer Interfaces (ACIs)** dramatically improves performance.

### ACI / Scaffold Design Spectrum

| System | Control Model | Key Design Choice | Tradeoff / Lesson |
| :--- | :--- | :--- | :--- |
| **RAG + Patch (SWE-Llama)** | Fixed workflow | Sparse retrieval selects files -> LoRA model outputs patch | Struggles when bug spans unretrieved files or needs interactive debugging |
| **SWE-agent** (Yang et al., 2024) | ReAct + custom ACI | Linter-checked file editor, windowed viewer, error-pruning history | Clean ACI prevents cascading edit/terminal errors on mid-strength models |
| **OpenHands** (Wang et al., 2024) | Generalist ACI | Event-sourced history + persistent `tmux` + browser/editor/bash | Generalizes beyond coding repos |
| **Agentless** (Xia et al., 2024) | 3-stage workflow (`localize -> repair -> validate`) | Removes open-ended agent decisions | Competitive at a fraction of agent token cost; less flexible on novel tasks |
| **SWE-search** (Antoniades et al., 2024) | Tree search + backtracking | Explores multiple trajectories instead of committing to one | Higher accuracy at higher test-time compute cost |
| **mini-SWE-agent** (Lieret et al., 2025) | Minimal bash-only ReAct | ~100-line scaffold with single `bash` tool | Once base models are strong enough, minimal scaffolding matches heavy ACIs |
| **live-SWE-agent** (Xia et al., 2025) | Self-extending bash agent | Synthesizes custom helper scripts/tools on the fly | Shows frontier models thrive with simple primitives + freedom to script |

**Co-evolution principle**: As models improve and are post-trained on agent trajectories, they need less prompt/tool babysitting—shifting design toward simpler, cleaner harnesses with deterministic test feedback and context hygiene.

## 3. Symbiotic Evolution & Frontier Coding Benchmarks

Evaluations and model capabilities evolve symbiotically: *identify hard tasks -> build scaled environments -> post-train models -> repeat*:

| Frontier Category | Benchmarks | What They Test |
| :--- | :--- | :--- |
| **Repo & Language Scale** | `SWE-bench Multilingual`, `SWE-bench Pro`, `DeepSWE` | Cross-language, multi-file, industrial-scale fixes |
| **General CLI / Environments** | `Terminal-Bench` (70–100 hand-curated tasks) | DevOps, systems, scientific computing, data pipelines in containers |
| **From-Scratch Repo Synthesis** | `Commit0`, `NL2Repo`, `ProgramBench` | Building complete repositories/CLIs from specs or binary behavior |
| **ML & Research Engineering** | `MLE-bench`, `PaperBench`, `PostTrainBench` | End-to-end model training, paper reproduction, post-training |
| **Cybersecurity** | `CyBench`, `CyberGym` | Capture-the-flag (CTF), exploit reproduction, vulnerability patching |
| **Proactive Bug Discovery** | `SWE-sweep`, `SWEeper-bench` | Finding latent bugs without an issue prompt, then fixing them |

## 4. Coding Harness Engineering Checklist (L18 Takeaways)

- **Start simple before adding custom ACI tools**: Benchmark `mini-SWE-agent` (bash-only ReAct) against any custom editor/linter wrapper; keep custom tools only if ablations prove higher resolve rate or lower token cost.
- **Prune errant context early**: Strip or mask noisy failed command outputs and stale trace errors so they do not trigger cascading failures.
- **Inspect trajectories alongside scores**: Trace *where* the agent fails (file localization vs. edit application vs. test interpretation) rather than guessing from pass rates.
- **Prefer execution feedback over static retrieval alone**: `SWE-Llama` (CodeLlama-Python 7B/13B LoRA fine-tuned up to 30k tokens on 19,000 issue-PR pairs across 37 repos) and `AutoCodeRover` show static/constrained RAG baselines lose whenever multi-turn debugging is required.

