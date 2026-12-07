# L03: RAG Pipelines, Retrieval Algorithms & Agentic RAG

Source: Stanford CS 329Z Lecture 3 (*RAG + Agents* — Diyi Yang) and `assignment1-harness` (Problems 3, 4, 9).

## 1. End-to-End RAG Architecture

RAG connects LLMs to dynamic, verifiable external knowledge just-in-time (Lewis et al., 2020):
1. **Indexing**: Chunk documents, attach context/hierarchy, build sparse inverted index and/or dense ANN index.
2. **Retrieval**: Score query against index (`top-k` passages).
3. **Reranking / Fusion** *(optional)*: Merge sparse + dense rankings (RRF) and rescore shortlist with cross-encoder or late interaction.
4. **Generation / Agentic Loop**: Condition LLM answer on retrieved evidence with explicit source IDs/citations.

**Two-tier retrieval for agents (HW1 Pattern)**: Expose `search_docs(query, k)` returning **pointers + short snippets (`<= 150` tokens)** and `read_doc(doc_id, start_line)` returning **bounded windows (`<= 1,500` tokens + `total_lines`)**, rather than dumping whole documents into context.

## 2. Indexing & Chunking Strategies

| Strategy | How It Works | When to Use |
| :--- | :--- | :--- |
| **Fixed-size + 10–20% Overlap** | Split every 100–500 tokens with overlap | Homogeneous prose; avoids cutting sentences across boundaries |
| **Structure / Semantic Chunking** | Split on Markdown headings, sections, or LLM-detected breakpoints | Manuals, policies, code docs where structure carries scope |
| **Contextual Retrieval** (Anthropic, 2024) | Prepend a short LLM-generated situation summary (`WHOLE_DOCUMENT` + `CHUNK_CONTENT`) before embedding and BM25 indexing | Resolves pronoun/entity ambiguity ("The company's revenue grew 3%" -> "From ACME Corp Q2 2023 SEC filing..."); cuts retrieval failure rates sharply |
| **Late Chunking** (Günther et al., 2024) | Encode the full document with a long-context embedding model, then mean-pool token vectors per chunk span | Same contextualization benefit *without* per-chunk LLM calls or added chunk tokens |
| **RAPTOR** (Sarthi et al., 2024/2025) | Bottom-up tree: embed chunks -> cluster -> LLM-summarize clusters -> embed summaries -> repeat | Thematic/cross-document questions (matches high-level tree nodes) alongside detail questions (leaves) |
| **GraphRAG** (Edge et al., 2024) | Extract entity/relation graph + community summaries | Global sensemaking queries over an entire corpus |

## 3. Vector ANN & Retrieval Models

- **ANN Tradeoffs**: Exact search is $O(N \cdot d)$. Use **IVF** (cluster centroids), **PQ** (compressed vector codes), or **HNSW** (multi-layer proximity graph: greedy descent from coarse top layer to full layer 0 in $\sim \log N$ hops).
- **BM25 (Sparse Word-Overlap)** (Robertson et al., 1995; Lucene IDF variant in HW1):
  $$\text{score}(q, d) = \sum_{t \in q} \text{IDF}(t) \cdot \frac{f(t, d)(k_1 + 1)}{f(t, d) + k_1\left(1 - b + b\frac{|d|}{\text{avgdl}}\right)}, \quad \text{IDF}(t) = \ln\left(\frac{N - n_t + 0.5}{n_t + 0.5} + 1\right)$$
  Typical defaults: $k_1 = 1.5$, $b = 0.75$. Use an **inverted index** so queries touch only posting lists of query terms ($< 2\text{ ms}$ for rare terms).
- **DPR (Bi-Encoder)** (Karpukhin et al., 2020): Separate BERT encoders for query and passage scored by inner product via MIPS; trained with in-batch + BM25 hard negatives (1,000 QA pairs can beat BM25).
- **ColBERT (Late Interaction)** (Khattab & Zaharia, 2020): Stores one vector per token; computes MaxSim $S_{q,d} = \sum_{i \in q} \max_j \mathbf{q}_i \cdot \mathbf{d}_j$ at query time. Token-level precision at corpus scale; larger index footprint.
- **Cross-Encoder (Reranking)** (Humeau et al., 2020): Joint full attention over `(query, passage)` on a shortlist (`top-20` to `top-100`). Highest precision, too slow for full-corpus scan.

| Retriever | Precomputed | Query Latency | Wins On | Breaks On |
| :--- | :--- | :--- | :--- | :--- |
| **BM25** | Inverted index | ~62 ms (ms scale) | Exact IDs, names, error codes | Synonyms, paraphrases |
| **DPR (bi-encoder)** | 1 vector / passage | Tens of ms | Semantic similarity | Rare literals; out-of-domain pairs |
| **ColBERT** | 1 vector / token | ~458 ms end-to-end | Token-level evidence at scale | Index storage size (tokens vs. docs) |
| **Cross-encoder** | Nothing | ~10,700 ms / 1k docs | Shortlist reranking accuracy | Cannot scan full corpus |

- **Hybrid Search + Reciprocal Rank Fusion (RRF)**: Combine BM25 + dense retrieval without score calibration:
  $$\text{RRF}(d) = \sum_{r \in R} \frac{1}{k + \text{rank}_r(d)}, \quad k = 60$$

## 4. Retriever Evaluation Metrics

- **$\text{Hit}@k$**: Fraction of queries with at least 1 relevant passage in top-$k$ (inverse: $\text{Failed}@k = 1 - \text{Hit}@k$).
- **$\text{Recall}@k$**: Fraction of all relevant passages $R_q$ captured in top-$k$.
- **$\text{MRR}@k$**: Mean of $1 / \text{rank}_q$ of the first relevant passage ($0$ if absent).
- **$\text{nDCG}@k$**: $\text{DCG}_q@k / \text{IDCG}_q@k$ where $\text{DCG}_q@k = \sum_{i=1}^k \text{rel}_{q,i} / \log_2(i + 1)$.

## 5. Agentic RAG & Failure Modes

Static single-shot RAG fails when a query requires multiple hops (HW1 `email_qa` where hop 1 reveals an entity needed for hop 2) or when initial retrieval misses. **Agentic RAG** makes retrieval an explicit decision:
- **3 Core Decisions**: (1) Retrieve or answer directly? (2) What query to issue? (3) Is the retrieved evidence sufficient?
- **Self-RAG** (Asai et al., 2024): Model emits reflection tokens to decide retrieval need, relevance, support, and utility.
- **CRAG** (Yan et al., 2024): Lightweight critic grades retrieved docs and triggers corrective actions (query rewrite / web fallback) when confidence is low.
- **Search-R1** (Jin et al., 2025): Trains multi-turn search + reasoning trajectories end-to-end with RL.

**Failure Mode Checklist (L03 + L04)**:
- *Retrieval-side*: **Recall ceiling** (cannot answer what wasn't retrieved), **stale index**, **permission leak** (returning unauthorized docs).
- *Reader-side*: **Lost in the middle** (Liu et al., 2023: RAG accuracy saturates after 10–20 docs; position bias drops middle facts), **distraction** by near-miss passages, **evidence conflict** (e.g., superseded company policies—always check dates!), **hallucinated citations**.
- *Loop-side*: **Compounding hop errors**, **no stopping rule / missing hop budget** (enforce hard hop caps, e.g., `max_hops=3`), **indirect prompt injection** embedded inside retrieved documents.
