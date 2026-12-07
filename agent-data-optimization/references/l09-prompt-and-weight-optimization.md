# L09: Context, Weight & Agentic Optimization

Source: Stanford CS 329Z Lecture 9 (*Optimization* — Diyi Yang, Michael Ryan, John Yang) and `lecture5-frameworks`.

## 1. Prerequisites for Optimization

Optimization translates domain intent into system improvements for **last-mile adaptation**, reliability, and cost/latency reduction—but requires all three pillars: **Data** (examples/rollouts), **System/Model**, and **Evaluation + Metric**.

## 2. Context (Prompt & Few-Shot) Optimization

Context optimization tunes instructions and demonstrations while keeping model weights frozen:

| Method | Mechanism | Key Insight |
| :--- | :--- | :--- |
| **Prompt Ordering Entropy** (Lu et al., 2022) | Measure global & local prediction entropy on an unlabeled probing set across demo permutations | Low-entropy orderings approach oracle accuracy without needing dev labels |
| **Bootstrapped Reasoning** (STaR, Zelikman et al., 2022; DSPy, Khattab et al., 2023) | Run LM to generate Chain-of-Thought + output; rejection-sample traces that pass the metric; search devset combinations | Bootstrapped reasoning traces often beat human-written few-shot rationales |
| **OPRO** (Yang et al., 2024) | Feed past instructions + scores to an optimizer LLM to propose improved prompts | Automates iterative prompt discovery |
| **MIPROv2** (Opsahl-Ong et al., 2024) | (1) Bootstrap successful CoT demos -> (2) Grounded instruction proposal using program summary, data summary, traces, and prompting tips -> (3) Bayesian surrogate search over `(instruction, demo_set)` pairs | Jointly optimizes instructions and demonstrations across multi-stage pipelines |
| **TextGrad** (Yuksekgonul et al., 2024) | Propagate natural-language critique ("textual gradients") backward through multi-step prompts | Works on complex compound graphs without differentiable weights |
| **GEPA** (Agrawal et al., 2026) | Genetic Pareto Prompt Evolution: reflection LLM inspects metric feedback text (`pred` vs. `gold` failures) and evolves prompts along a Pareto frontier | Much more sample-efficient than RL; ideal for distilling strong-model behavior into prompts for a cheaper small model (`small_lm`) |

## 3. Weight Optimization (SFT, RL & On-Policy Distillation)

When context optimization hits a ceiling or bloats prompts:
1. **Supervised Fine-Tuning (SFT)**:
   - Roll out a strong teacher (or rejection-sample verified outputs) on diverse tasks/environments and fine-tune student with cross-entropy loss (`FireAct`, Chen et al., 2023; `OpenThoughts-Agent`, Raoof et al., 2026).
   - *Caution*: SFT learns both capability and the teacher's harness conventions; lacks negative feedback unless trajectories are contrasted or curated.
2. **Reinforcement Learning (PPO vs. GRPO)**:
   - **PPO**: Keeps **4 models** in memory (policy, reference, critic/value, reward) and trains 2 (policy + value) with per-token GAE. High memory and compute overhead.
   - **GRPO** (Shao et al., 2024; DeepSeek-R1): Drops the critic! Samples a group of $G$ rollouts per prompt, scores each rollout against a **verifiable reward** (unit tests, DB state, exact check), computes group z-score advantage:
     $$A_i = \frac{r_i - \text{mean}(r)}{\text{std}(r)}$$
     and updates **1 model** with sequence-level advantage + per-token KL regularization against the reference policy.
3. **On-Policy Distillation** (Thinking Machines, 2025):
   - Sample rollouts *from the student policy itself*, then minimize per-token KL divergence against a stronger teacher's log-probabilities on those student-generated trajectories ("chess coaching on the game you actually played"). Often more compute-efficient and stronger than pure RL when a teacher is available.

## 4. Agents as Optimizers

Agents can optimize code, prompts, and harnesses directly when given a repository, execution sandbox, experiment log, and reliable metric:
- **Darwin Gödel Machine** (Zhang et al., 2026): Maintains an archive of self-modifying agent variants; selects parents proportional to performance and inversely proportional to child count so exploration does not collapse onto one branch.
- **Meta-Harness** (2026): Meta-agent inspects full historical experiment traces to iteratively edit harness code/prompts.
- **Autoresearch** (Karpathy): Agent brainstorms hypotheses -> edits code -> runs fixed-budget experiments -> commits if metric improves, resets otherwise -> logs findings. *Warning*: The metric/verifier becomes the single point of failure—guard against cheating/overfitting.

## 5. Decision Matrix: Context vs. Weights vs. BetterTogether

| Use **Context Optimization** When... | Use **Weight Optimization** When... |
| :--- | :--- |
| Using API-only / frontier models without weight access | Small/cheap model fails instruction following even with good prompts |
| Rapid iteration & frequent task updates are needed | Prompts grow bloated with edge-case instructions/demos |
| Environment rollouts are expensive (sample efficiency matters) | You have thousands of diverse tasks + reliable verifiers or a strong teacher |

**BetterTogether** (Soylu et al., 2024): Alternate **Prompt Optimization -> Weight Optimization (SFT/RL) -> Prompt Optimization** to capture gains from both regimes.
