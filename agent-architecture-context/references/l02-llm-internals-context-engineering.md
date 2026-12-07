# L02: LLM Internals & Context Engineering for Builders

Source: Stanford CS 329Z Lecture 2 (*LLMs for Builders* — Diyi Yang, Michael Ryan, John Yang).

## 1. Decoding & Sampling Tradeoffs

Language models are **generative** distributions over token sequences:
$$P(t_1, \dots, t_n) = \prod_{i=1}^n P(t_i \mid t_{<i})$$
(computed in practice as sums of log-probabilities).

| Strategy / Knob | Mechanism | Agent Engineering Use Case |
| :--- | :--- | :--- |
| **Greedy / Low Temperature ($T \to 0$)** | Sharpens distribution toward highest-probability tokens | Tool calls, JSON/structured I/O, code generation, deterministic parsing |
| **Top-$p$ (Nucleus) / Top-$k$ + Higher $T$** | Samples from probability mass tail | Diverse ideation, synthetic data generation, best-of-$N$ candidate sampling |
| **Beam Search** | Tracks top-$B$ partial sequences | Higher time/memory cost; rarely used in multi-turn agent loops |
| **Speculative Decoding** | Draft model proposes tokens verified in parallel by target model (Leviathan et al., 2023) | Cuts decode latency for predictable formats (code, JSON schemas) |

## 2. Architecture & Context Length Mechanics

- **Standard Decoder-Only Transformer**: Self-attention is $O(1)$ sequential ops during training (parallelizable on GPUs) but $O(n^2)$ in sequence length $n$, making long contexts compute- and memory-expensive.
- **Linear & Hybrid Attention**: Reformulates attention as an RNN-like state update (Katharopoulos et al., 2020; DeltaNet) for faster inference and smaller memory footprint, **but struggles on long-range exact recall** (RULER benchmark). Hybrid architectures mix full and linear layers to balance throughput and recall.
- **Positional Embeddings Bound Context**: Architecture does not hard-code context length; models are bounded by the positional embedding range seen during training.

## 3. Training Pipeline Relevance for Agent Builders

| Stage | Objective & Data | Why Builders Care |
| :--- | :--- | :--- |
| **Pretraining** | Next-token prediction over deduplicated, quality-filtered web/code/math corpora (DataComp-LM, Nemotron-CC-Math, Olmix mixing) | Sets base world knowledge and reasoning priors |
| **Midtraining** | Shift data mix toward target domains (code, math, long context) | Bridges pretraining and post-training distributions (*The Finetuner's Fallacy*) |
| **Post-training (SFT / RLHF / DPO)** | Instruction following and preference alignment | Human preference data is noisy and can incentivize **sycophancy** and false authoritativeness |
| **RLVR & Agentic Training** | RL with **Verifiable Rewards** (unit tests, Lean proofs) and synthetic agent rollouts (e.g., SWE-smith) | Produces reasoning models capable of multi-step verification; requires bullet-proof verifiers |

## 4. Inference Mechanics & Test-Time Scaling

- **Prefill vs. Decode (Roofline Model)**:
  - *Prefill* processes all prompt tokens in parallel -> **compute-bound**; builds the initial **KV cache**.
  - *Decode* generates one token per step reading the KV cache -> **memory-bandwidth-bound**.
- **Test-Time Scaling Options**:
  1. **Internal reasoning effort** (Chain-of-Thought, low/medium/high reasoning budgets; watch out for `OutputTruncated` when hidden reasoning tokens exhaust `max_tokens`).
  2. **Repeated sampling + Verifier** (*Large Language Monkeys*, Brown et al., 2024): sample $k$ attempts and pick any passing solution (`pass@k`).
  3. **Repeated sampling without Verifier**: Self-Consistency majority voting across reasoning paths.

## 5. Structured I/O & System Contracts

Compound AI systems require reliable contracts between components:
1. **Constrained Decoding (FSMs)**: Force token sampling to obey a grammar/regex/JSON Schema (e.g., SGLang finite-state machines). Eliminates syntax errors, though semantic quality can still drop if schemas are overly rigid.
2. **Declarative Signatures (DSPy)**: Render typed input/output contracts (`[[ ## field ## ]]` markers with Python types like `Literal[...]` or `Union[str, None]`) into prompts and parse fields deterministically.
3. **Lightweight Classifiers / "System 1" Models**: Train small embedding heads or contrastive routers for high-volume classification/routing instead of invoking full reasoning models.

## 6. Context Engineering Principles

Every call's context holds: **System Prompt + Message History + Memories + Tool Results + Attached Files**. Simply dumping everything causes **Context Rot** (OOLONG benchmark: reasoning and aggregation degrade long before the nominal context limit).

Follow two core principles (Anthropic, 2025; CS329Z L02):
1. **Focus the Context (Avoid Bloat)**:
   - Keep tool count minimal (e.g., Pi uses only `read`, `write`, `edit`, `bash`).
   - Use retrieval (BM25/RAG/memory recall) to pull only relevant snippets instead of injecting entire corpora.
   - Offload large outputs to files and return pointers/windows.
2. **Preserve Continuity & KV Cache**:
   - **Append sequentially**: Keep the system prompt and tool schemas invariant at the prefix; never mutate or reorder earlier messages. Changing a prefix token or inserting dynamic timestamps/workspace paths invalidates provider **KV/prompt caching**, increasing both latency and cost.
   - **Compact deliberately**: When approaching budget, summarize/mask older turns without losing active user constraints.
   - **Alternative paradigm — Recursive Language Models (RLMs)**: Store massive inputs (e.g., entire inboxes) in an external Python/REPL environment variable and let the model write code/sub-queries to inspect slices recursively instead of stuffing them into the prompt.
