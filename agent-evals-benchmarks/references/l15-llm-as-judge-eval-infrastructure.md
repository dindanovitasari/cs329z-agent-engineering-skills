# L15: LLM-as-Judge, Simulated Users & Evaluation Infrastructure

Source: Stanford CS 329Z Lecture 15 (*LLM-as-Judge & Evaluation Infrastructure* — Diyi Yang, Michael Ryan, John Yang) and `assignment1-harness` (Problem 15).

## 1. Three Grader Types & Hybrid Aggregation

| Grader Type | Cost / Speed | Reliability & Nuance | Best Target |
| :--- | :--- | :--- | :--- |
| **Code-Based** | Cheap, fast | Deterministic (`F2P`/`P2P` unit tests, DB state checks, tool-call assertions); low nuance—prescriptive, static, reductive (passes anything untested) | Exact outcomes, code tests, DB invariants |
| **LM-as-Judge** | Moderate, fast | High scale & nuance; non-deterministic, biased, requires human calibration | Open-ended quality, rubrics, UI screenshots, trajectory audits |
| **Human** | Expensive, slow | Gold-standard fidelity (`Chatbot Arena` crowd Elo, `GDPval` occupational experts, `Co-Gym` collaborative users); suffers inter-rater disagreement & non-replayability | Calibration anchor, final acceptance testing |

**Hybrid Aggregation**: Combine code checks + LM judge (`all must pass`, `weighted threshold`, and periodic **human calibration spot-checks**). In HW1 `sim_eval`, a simulated-user conversation passes *only* when (1) zero exceptions occur, (2) all programmatic assertions pass, *and* (3) an LLM judge passes the rubric (checking that every stated number/name is grounded in tool outputs).

## 2. Evolution of LM-as-Judge (3 Phases)

1. **Phase 1 — NLP Text Metrics**:
   - *G-Eval* (Liu et al., 2023): Chain-of-thought criteria reasoning + probability-weighted 1–5 score (`0.514` Spearman with humans).
   - *GPTScore* (Fu et al., 2024): Continuation probability under aspect-specific prompt instructions.
   - *Questionnaire mimicry* (Chiang & Lee, 2023): Same rubric as human raters (though more lenient on unnatural text).
2. **Phase 2 — Human Preferences**:
   - *Learned Reward Models* (Stiennon et al., 2020; *InstructGPT*, Ouyang et al., 2022).
   - *Prompted Preference Judges* (*MT-Bench*, Zheng et al., 2023): GPT-4 reached `>80%` agreement with humans (matching human-human agreement) via pointwise 1–10 scoring, pairwise comparison, and reference-guided grading.
   - *Fine-tuned Open Rubric Judges* (*Prometheus*, Kim et al., 2024): 13B model trained on 1K rubrics reached `0.897` Pearson with humans (matching GPT-4's `0.882`).
3. **Phase 3 — Judging Agent Actions & Environments**:
   - *WebVoyager* (He et al., 2024): VLM grades navigation screenshots + final answer (`85.3%` human agreement, $\kappa = 0.70$).
   - *Autonomous Eval* (Pan et al., 2024): `74.4–92.9%` oracle agreement; also works as a training signal (`+29%` WebArena).
   - *Agent-as-a-Judge* (Zhuge et al., ICML 2025): Give the judge tools to inspect the workspace (`locate`, `read`, `search`, check trace). Raised expert agreement from `~70%` (static LLM judge) to **`~90%`** at `~97%` lower cost/time than 3 experts.

## 3. Judge Biases & Calibration

Because systematic biases lean in one direction, **more samples do not cancel them out**:
- **Position Bias** (Wang et al., 2024): Pairwise judges favor A or B slot -> *Mitigation*: Run both `(A, B)` and `(B, A)` orders and require consistency / average scores.
- **Length / Verbosity Bias**: Judges favor longer outputs -> *Mitigation*: **Length-Controlled AlpacaEval** (Dubois et al., 2024) fits a regression controlling for length difference (`0.94 -> 0.98` Chatbot Arena correlation).
- **Self-Enhancement Bias**: Models score their own outputs higher -> *Mitigation*: Use a distinct judge family or blind/calibrated panel.
- **Automated Alignment with Scarce Human Labels**: **AutoMetrics** (Ryan et al., ICLR 2026) combines 48 MetricBank metrics + auto-generated LLM judge criteria and fits regression weights on `<100` human labels (`+33.4%` Kendall correlation over raw LLM-as-a-Judge). **AutoLibra** (Zhu et al., 2026) induces concrete agent metrics from open-ended human feedback.

## 4. Handling Non-Determinism: `pass@k` vs. `pass^k`

Reporting only mean accuracy hides whether an agent is flaky (`50%` mean could be `pass@2=83%, pass^2=17%`) vs. consistently capable on a fixed subset (`pass@2=50%, pass^2=50%`):

| Metric | Definition | Use When... |
| :--- | :--- | :--- |
| **`pass@k`** (HumanEval, Chen et al., 2021) | $P(\ge 1 \text{ of } k \text{ independent trials succeeds})$ | You can sample $k$ attempts and a deterministic verifier picks the winner (code + unit tests, search) |
| **`pass^k`** ($\tau$-bench, Yao et al., 2024) | Fraction of $k$-trial subsets out of $n$ trials where **all $k$** succeed | Every attempt has real-world side effects or reaches a user on the first try (customer support, purchases, emails) |

**Always report $k$ alongside total trials $n$**—a `pass@k` or `pass^k` number without $(k, n)$ is uninterpretable.

## 5. Anthropic's 8-Step Roadmap (Summary Pattern)

Start early with small representative task slices, combine deterministic code graders with calibrated rubric judges, read raw failure transcripts before changing metrics, maintain a regression suite alongside capability evals, and isolate test sets from prompt/harness tuning.
