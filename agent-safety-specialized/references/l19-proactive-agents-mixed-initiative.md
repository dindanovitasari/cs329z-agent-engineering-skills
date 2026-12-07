# L19: Proactive Agents, User Modeling & Mixed Initiative

Source: Stanford CS 329Z Lecture 19 (*Proactive Agents* — Diyi Yang).

## 1. Reactive vs. Proactive Loop Architecture

- **Reactive agent**: Waits for explicit prompt; user specifies everything; minimal user model.
- **Proactive agent**: Anticipates needs and acts asynchronously (`Perceive -> Model -> Predict -> Act`), enabled by stronger intent understanding, long-horizon execution, cheaper background inference, MCP/app access, and persistent memory.

**Four Core Stages & Runtime Components**:
1. **Perceive (Always-On Loop)**: Continuously observe events, timers/schedules, or screen/computer use.
2. **Model (General User Model — GUM, Shaikh et al., UIST 2025)**: Turn raw observations into structured user propositions with confidence scores (`Observe & Audit` -> `Retrieve` similar propositions -> `Propose` new -> `Revise` skip/merge/update).
3. **Predict (Next Action Prediction — NAP, Shaikh et al., COLM 2026)**: Predict future event sequences $\mathcal{E}_{t+1:t+h} \sim \pi_\theta(\cdot \mid \mathcal{E}_{t-k:t})$. Trained on **NAPsack** (`1,800h` screen use, `1.9M` screenshots, `360K` actions); **LongNAP** retrieves long-horizon behavioral context first ($\mathcal{z}_{\text{retrieve}} \to D \to \mathcal{z}_{\text{predict}} \to \mathcal{E}_{t+1:t+h}$), beating baselines by **`39.4%`** especially on habitual workflows.
4. **Act (Mixed-Initiative Interrupt Gate)**: Decide *whether*, *when*, and *how* to intervene (`Trigger` + `Interrupt gate` + `Feedback` updating memory).

### Always-On Agent Design Comparison

| Dimension | OpenClaw | Anthropic Always-On | General User Model (GUM / GUMBO) |
| :--- | :--- | :--- | :--- |
| **Wakes On** | Chat messages & scheduled cron automations | Event inbox and timers | What the user does on screen |
| **Remembers In** | Markdown files (`AGENTS.md`, `MEMORY.md`) | Memory files | Structured user propositions with confidence |
| **Acts Through** | Skills and MCP servers | Tools within explicit permissions | Proactive suggestions / drafted actions |

## 2. Mixed-Initiative Principles & Interrupt Gate Math

Horvitz's (1999) 12 mixed-initiative principles: value-added automation, modeling goal uncertainty, respecting user attention/timing, weighing expected costs/benefits, dialog for ambiguity, direct invocation/termination, minimizing poor-guess cost, scoping precision to uncertainty, collaborative refinement, socially appropriate behavior, recent-interaction memory, and learning by observing.

**GUMBO Interrupt Gate**: Let $P_\tau$ be confidence that a suggestion is useful, $B$ the benefit of a helpful suggestion, $C_{\text{FP}}$ the cost of an unhelpful interruption, and $C_{\text{FN}}$ the cost of missing a helpful one:
$$EU_{\text{interrupt}} = P_\tau \cdot B + (1 - P_\tau)(-C_{\text{FP}}), \qquad EU_{\neg\text{interrupt}} = P_\tau \cdot (-C_{\text{FN}})$$
Trigger **only when $EU_{\text{interrupt}} > EU_{\neg\text{interrupt}}$**; otherwise stay silent (`NO_REPLY`).

## 3. Dual-Agent Observer Pattern (`Coco`) & Evaluation

- **Architecture (Shao et al., *Deep Personalization*)**: Pair a lightweight, always-on **Observer Agent** (monitors continuous local context, detecting stuck/repetitive workflows and learning *when* to speak up) with an on-demand **Execution Agent** invoked only upon trigger or user request.
- **Observer Action Matrix**:

| | User Needs Help ($N_t = 1$) | User Does Not Need Help ($N_t = 0$) |
| :--- | :--- | :--- |
| **Agent Prompts ($P_t \ne \emptyset$)** | Correct Detection | False Detection (annoyance cost) |
| **Agent Silent ($P_t = \emptyset$)** | Missed Needed Help | Correct Non-Response |

- **Online Feedback & Gains**: Learn from thumb up/down, engage/dismiss, user prompt edits, and workflow repetition heuristics. In a 1-week study (`N=10`), personalization raised timing F1 **`2.59x`** (`0.199 -> 0.515`).
- **Four Evaluation Axes (Lu et al., 2024; Tang et al., 2026)**: (1) **Timing** ($B_t = f_{\text{when}}$ accuracy/precision/recall), (2) **Boundaries** (contextual integrity), (3) **Relevance** ($C_t = f_{\text{how}}$ intent accuracy & semantic fit), and (4) **Outcome** (task completion & acceptance rate; trained reward models hit `91.8%` F1 on human accept/reject judgments).

## 4. Privacy Threat Matrix & Local Compute Mitigations

| Privacy Risk | Mitigation |
| :--- | :--- |
| **Contextual privacy violation** | Run contextual integrity audit before storing or acting (`GUM` audit step) |
| **Always-on screen/message capture** | Minimal capture + **on-device/local inference** (e.g., `Qwen3.5-35B-A3B-FP8` on DGX Spark hit `2.8s` TTFT / `7.5s` latency, meeting Coco's real-time budget) |
| **Bystander data** (other people's emails/chats) | Third-party redaction before persisting propositions |
| **Sensitive inference** (health, finance) | Explicit opt-in exclusion rules for sensitive topics |
| **Unprompted external disclosure** | Require explicit user confirmation before any outbound message/action |
| **Indirect prompt injection** | Untrusted-content isolation (`Dual LLM` / strict action permissions) |
