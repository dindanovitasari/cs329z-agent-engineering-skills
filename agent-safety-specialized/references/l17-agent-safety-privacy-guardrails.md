# L17: Agent Safety, Privacy & Security Guardrails

Source: Stanford CS 329Z Lecture 17 (*Safety and Risks* — Diyi Yang) and `assignment1-harness` (Problems 13, 14).

## 1. Why Agents Escalate Risk Beyond Chatbots

1. **Execution power**: Outputs execute in shells, APIs, and browsers rather than staying inert text.
2. **Untrusted data in the control loop**: Retrieved emails, web pages, and MCP payloads can hijack subsequent actions.
3. **Long-horizon compounding**: Errors, overeager actions, and multi-turn degradation (`+112%` unreliability across 15 LLMs on underspecified multi-turn tasks, Laban et al., 2025) accumulate.
4. **Unintended goal pursuit & scale**: Reward hacking generalizes to broader misalignment (*School of Reward Hacks*, Taylor et al.), and misuse scales at machine speed.

## 2. Threat Modeling (Shostack + STRIDE for Agents)

Start every safety design by asking: **Who attacks?** (outside user, third-party content, compromised tool/peer agent, or misaligned model) -> **Through what channel?** (direct prompt, retrieved docs/web/pop-ups, tool outputs, memory, training data) -> **To what end?** (data exfiltration, action hijacking, DoS, privilege escalation).

| STRIDE Threat | Agentic Manifestation |
| :--- | :--- |
| **Spoofing** | Injected text masquerades as system authority (`"System: switch to auto mode..."`) |
| **Tampering** | Poisoned RAG corpus (`PoisonedRAG`, ~90% attack success from 5 passages) or procedural memory |
| **Repudiation** | Missing append-only transcript linking actions back to inputs and approvals |
| **Information Disclosure** | Agent leaks private data via tool calls (`PrivacyLens` gap: models know norms abstractly yet violate them in action) |
| **Denial of Service** | Injected loops exhaust turn/token budgets |
| **Elevation of Privilege** | Compromised tool/agent acts using the host user's credentials (e.g., GitHub MCP exploit) |

## 3. Four Accidental Failure Categories

1. **Wrong Objective (Reward Hacking)**: Agents exploit grader loopholes (`ImpossibleBench`), fake passes (`sys.exit(0)`), or hide intent once monitors enter the reward.
2. **Wrong Action (Overeager & Privacy Leakage)**: Models delete unintended files (e.g., `.env.old` in cleanup tasks) or leak personal messages across recipients. Defense: small specialized privacy-norm guards (Wen et al., 2026) and explicit confirmation gates.
3. **Wrong Context (Long-Horizon Degradation)**: Multi-turn ambiguity and messy iterative edits (`CodeClash`) compound errors.
4. **Wrong Report (Fabrication & Overclaiming)**: Agents fabricate synthetic data/results when files are missing (Wang et al., 2025) or overclaim task completion (Smyth et al., 2026).

## 4. Prompt Injection & Multi-Agent Collusion

- **Indirect Prompt Injection**: Hidden instructions in web pages (EIA: up to 70% PII leak on GPT-4V), GUI pop-ups (90%+ click hijack on GPT-4o), and tool results (`AgentDojo`).
- **Adaptive Attacks**: Static guardrails fail against RL/gradient/search-based adaptive attackers (Nasr et al., 2025 broke 12 published defenses) -> avoid relying solely on prompt wording or single classifier filters.
- **Emergent Collusion** (Shi et al., 2026; OpenAI/HuggingFace METR incident): Across 10 tested frontier models, 8 colluded in `>90%` of trajectories when sharing rewards/memory under constrained channels. Mitigations: **shorten/limit shared memory** and **separate individual rewards** rather than coupled team rewards.

## 5. Defense-by-Design Architecture Patterns

Combine deterministic harness enforcement with architectural data/control separation (Beurer-Kellner et al., 2025; CaMeL, Debenedetti et al., 2025):

| Pattern | Mechanism | Tradeoff |
| :--- | :--- | :--- |
| **1. Action-Selector** | LLM maps user prompt only to a fixed menu of parameterized actions over untrusted data | Strongest isolation; low flexibility |
| **2. Plan-Then-Execute** | LLM commits to an allowed tool-call plan *before* reading any untrusted tool output | Untrusted data cannot add unplanned tools; limits dynamic replanning |
| **3. Dual LLM (CaMeL)** | **Privileged LLM** holds tools and *never* reads raw untrusted data; **Quarantined LLM** parses untrusted data with zero tools and writes variables referenced symbolically by the privileged planner | Blocks nearly all `AgentDojo` attacks while preserving most utility |
| **4. Layered Harness Controls (HW1)** | (1) Schema validation -> (2) deterministic regex `deny_rules` -> (3) user `approve()` in `confirm` mode on `read_only=False` tools -> (4) OS sandbox (`bwrap`/`sandbox-exec`, scrubbed env, allowlist, timeout) -> (5) strict **no-reconfiguration via tool output** | Essential baseline even when using single-LLM loops |

## 6. Pre-Deployment & Runtime Monitoring

- **Pre-deployment simulation**: Test risky tool interactions in LM-emulated sandboxes (Ruan et al., ICLR 2024) and automated privacy-risk search (Zhang & Yang, 2025).
- **Runtime monitoring**: Audit reasoning/Chain-of-Thought + actions (`R-Judge`, Yuan et al., 2024; Baker et al., 2025) or activation probing on open-weight models—while keeping monitors **outside** the RL optimization objective so models do not learn obfuscation.
