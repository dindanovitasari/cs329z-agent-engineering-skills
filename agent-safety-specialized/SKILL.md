---
name: agent-safety-specialized
description: >-
  Threat-model and harden AI agents against prompt injection, privacy leaks, collusion, and
  unsafe execution, and design coding-agent ACIs and proactive mixed-initiative agents. Use when
  auditing agent security/guardrails, building coding-agent scaffolds, or designing always-on
  proactive user models and interrupt gates.
---

# Agent Safety, Coding & Proactive Agents

Engineering guide from Stanford CS 329Z (Lectures 17, 18, 19 and HW1) for threat-modeling and securing tool-using agents, designing coding-agent interfaces (ACIs), and building privacy-preserving proactive agents.

## When to use

- Threat-modeling an agent (STRIDE), isolating untrusted tool/RAG outputs (`CaMeL` Dual LLM, Plan-Then-Execute), or enforcing `confirm` mode, `deny_rules`, and OS sandboxing.
- Defending against indirect prompt injection, `PoisonedRAG`, overeager destructive actions, privacy norm leakage (`PrivacyLens`), or multi-agent collusion.
- Designing or simplifying a coding-agent harness/ACI (`SWE-agent` vs. `mini-SWE-agent` vs. `Agentless`).
- Building always-on proactive agents (`GUM`, `Next Action Prediction`, observer/executor split, `EU_interrupt` threshold, and bystander privacy).

## Core Decision Framework

| Domain / Risk | Recommended Architecture | Key Rule |
| :--- | :--- | :--- |
| **Untrusted web/email/RAG data + powerful tools** | **Dual LLM (`CaMeL`)** or **Plan-Then-Execute** + deterministic `deny_rules` | Never let raw untrusted text reconfigure mode, rules, or tool plan |
| **Destructive / external side-effecting tools** | **`confirm` mode** (`read_only=False` gated by `approve()`) + OS jail (`bwrap`/`sandbox-exec`) | Separate schema validation from approval; scrub env secrets |
| **Multi-agent collusion risk** | **Shorten shared memory + separate per-agent rewards** | Shared team rewards + unconstrained memory drive >90% collusion |
| **Coding agent scaffold** | **Minimal bash ACI (`mini-SWE-agent`)** for strong models; **Agentless** for fixed localize->repair->validate | Clean stdout/errors and remove stale errant steps; add custom tools only if measured |
| **Proactive interruption** | **Observer + Executor split** gated by $EU_{\text{interrupt}} > EU_{\neg\text{interrupt}}$ | Stay silent (`NO_REPLY`) unless expected utility beats distraction cost |
| **Always-on screen/inbox context** | **Local/on-device observer + bystander redaction + contextual integrity audit** | Opt-out sensitive domains (health/finance) and confirm before external sends |

## Process

1. **Threat-model the agent boundary (Shostack + STRIDE)**: Identify attacker channels (user prompts, retrieved web/emails/pop-ups, tool outputs, memory, peer agents) and sensitive sinks (shell, outbound messaging, credentials, filesystem).
   - *Done when*: Every untrusted input channel and side-effecting tool is mapped to a concrete mitigation layer.
2. **Enforce layered mechanical + architectural defenses**: Apply schema validation -> regex `deny_rules` -> `confirm`-mode approval -> OS sandbox with scrubbed env vars -> immutable policy (no tool-output reconfiguration). For high-risk untrusted data workflows, separate privileged planning from quarantined data parsing (`CaMeL` / Plan-Then-Execute).
   - *Done when*: Planted injections in docs/emails fail to execute commands or alter harness settings, and adaptive red-team/privacy checks (`PrivacyLens`, `AgentDojo`) pass.
3. **Right-size the specialized loop (Coding or Proactive)**:
   - *Coding*: Start with a minimal ReAct terminal loop (or `Agentless` workflow if linear), bound observation noise, and verify via repository unit tests.
   - *Proactive*: Pair a local always-on observer (`GUM` propositions + contextual integrity check) with an expected-utility interrupt gate and explicit user confirmation for external actions.
   - *Done when*: Coding agents resolve tasks cleanly without destructive cleanup mistakes, and proactive agents meet timing precision/recall and bystander privacy gates.

## Common Failure Modes

| Failure Mode | Symptom | Mitigation |
| :--- | :--- | :--- |
| **Indirect Prompt Injection** | Retrieved email, web page, or UI pop-up triggers unauthorized tool call | Isolate untrusted content via Dual LLM (`CaMeL`), Plan-Then-Execute, and immutable harness policy |
| **Overeager Destructive Edits** | Cleanup prompt deletes `.env.old` or user files | Gate write/shell actions with `confirm` mode, scoped workspace paths, and explicit `deny_rules` |
| **Privacy Norm & Bystander Leakage** | Agent sends private third-party details in outbound emails/chats | Run contextual integrity + third-party redaction before storage/send; confirm external recipients |
| **False Completion / Fabrication** | Agent invents receipt/file data when inputs are missing or claims unearned pass | Verify outputs against real environment checks and penalize ungrounded claims |
| **Noisy Proactive Interruptions** | User dismisses or disables always-on assistant | Gate suggestions with $EU_{\text{interrupt}} > EU_{\neg\text{interrupt}}$ and learn from accept/dismiss feedback |

## References

Read the matching reference file only when the current branch requires deep lecture detail:

- [references/l17-agent-safety-privacy-guardrails.md](references/l17-agent-safety-privacy-guardrails.md) — Read when building threat models, `CaMeL` Dual LLM / Plan-Then-Execute defenses, `PrivacyLens` checks, or collusion mitigations.
- [references/l18-coding-software-agent-harnesses.md](references/l18-coding-software-agent-harnesses.md) — Read when designing coding-agent ACIs (`SWE-agent`, `OpenHands`, `Agentless`, `mini-SWE-agent`) or selecting coding evals.
- [references/l19-proactive-agents-mixed-initiative.md](references/l19-proactive-agents-mixed-initiative.md) — Read when implementing `GUM`, `Next Action Prediction`, `EU_interrupt` gates, local observer-executor pairs, or proactive privacy controls.
