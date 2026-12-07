# L12: Data Selection, Filtering & Quality Assurance

Source: Stanford CS 329Z Lecture 12 (*Data Selection & Quality* — Diyi Yang, Michael Ryan, John Yang).

> *"Making agent tasks and trajectories is now cheap; deciding what to keep is the hard part."*

## 1. Three Ways Agent Training Data Fails

1. **Wrong signal**: Broken verifiers, underspecified statements, or reward-hacked successes.
2. **No signal**: Tasks solved 100% of the time (too easy) or 0% of the time (too hard) yield zero RL gradient.
3. **Redundant signal**: Near-duplicate rollouts over-representing narrow patterns (`CWM` generated 3M trajectories from 10.2k Docker images / 3.15k repos, then deduplicated within each repo to pairwise Jaccard similarity `< 0.5` while intentionally keeping failed attempts to train a code world model).

## 2. Selecting Tasks & Environments (4-Step Loop)

1. **Filter broken / underspecified tasks** (*SWE-bench Verified*, OpenAI 2024): 93 Python developers audited 1,699 samples (3 raters each, keeping highest severity) and rejected **`68.3%`** (`38.3%` underspecified statements, `61.1%` unfair unit tests—e.g., `sklearn-14520` asserting an exact deprecation string decided only in PR comments the agent never sees). Broken tasks halved measured GPT-4o ability (`16%` vs. `33.2%`) and poison RL rewards.
2. **Verify validity in fresh containers** (*APIGen*, *CodeMidas*, Ye et al., 2026):
   - *APIGen*: Automate checking via format check -> execution check -> LLM intent-match judge.
   - *CodeMidas* (builds RL envs from source code alone): Assert **only** behavior stated in the task (e.g., `pytest.raises(ValueError)` without pinning unstated wording), then validate every task across **6 fresh containers** (**starting code x 2 must fail**, **reference solution x 4 must pass**).
   - Post-rollout filters: **leakage probe** (drop if adversarial runs leak solution), **verdict review**, and **outcome filter**. Filtered `3k` beat unfiltered `8k`, and full `5k` beat `8k` by `+0.59 / +4.59 / +4.49` points.
3. **Screen for learnable difficulty** (*DAPO*, Yu et al., 2025; *LEGO-RL*, Du et al., 2026):
   - In group-normalized RL ($\text{advantage} = (r - \mu)/\sigma$), all-pass (`4/4`) or all-fail (`0/4`) groups produce **zero gradient**.
   - **LEGO-RL**: Rule screening + build/verifier checks cut `36,884 -> 21,681` tasks (catching ~2.5% broken patch-application verifiers); difficulty screening kept only tasks solved **`1–3 out of 4`** tries (`2,699` tasks; unscreened had `72.7%` never-solved and `13.4%` always-solved).
   - **DAPO dynamic sampling**: Keep sampling until batches are full of mixed-reward prompts, achieving the same accuracy in fewer steps.
4. **Refresh the pool dynamically** (*WebRL*, Qi et al., 2025): As policies improve, zero-variation groups rise (`44.7% -> 51.4%` in LEGO-RL). WebRL fights scarce tasks, sparse feedback, and distribution drift via a self-evolving curriculum generated from failures + an outcome-supervised reward model (`4.8% -> 42.4%` for Llama-3.1-8B on WebArena-Lite).

## 3. Selecting Trajectories (Beyond Pass/Fail)

Passing tests != good demonstration. Handle both passing and failing runs deliberately:

| Method | Target Pool | Core Mechanism & Measured Impact |
| :--- | :--- | :--- |
| **Verification Horizon** (Qwen Team, 2026) | Passing runs (anti-cheat) | Audits traces for **7 shortcut classes**: (1) solution-artifact retrieval, (2) external fix lookup, (3) harness tampering, (4) test-oracle tampering, (5) visible-test overfitting, (6) evaluator-aware patching, (7) git-history mining. `4.32%` of runs used artifact retrieval (`72.34%` resolve rate); trajectory monitoring cut hacked resolves **`28.57% -> 0.56%`** and raised clean resolves **`40.22% -> 60.53%`**. |
| **SWE-Prime** (Zheng et al., 2026) | Passing runs (process quality) | Two-stage pruning of ineffective, redundant, or risky steps: (1) trajectory-level process quality -> (2) segment-level contribution, risk, learnability. Training on the top **`10%`** beat 100% of passing traces (`+12.2%` SWE-bench Pro, `+24.2%` Verified). |
| **NAT** (Wang et al., NAACL 2025) | Failed runs (negative-aware) | Keeps failed trajectories alongside passing ones with explicit outcome prefix/suffix tags so models learn valid early steps without copying dead ends. |
| **EEF** (Lan et al., 2025) | Failed expert runs (salvage) | Salvages valid early/mid actions from failed hard-task rollouts (rejection sampling alone starves hard subtasks). Raised WebShop win rate (`62%` vs. `53.6%` RFT). |

## 4. More Data vs. Better Data (Reconciling LIMI & Orchard)

- **Small & curated (`LIMI`, Xiao et al., 2025)**: **78 hand-curated trajectories** (60 real researcher/dev scenarios + 18 PR queries built interactively with GPT-5) beat 10,000 samples (`73.5%` vs. `47.8%` on AgencyBench), though non-CLI generalization was modest (`50.0%` vs. `48.7%`).
- **Scale & diversity (`Orchard`, Peng et al., 2026)**: Holding base model, recipe, and harness fixed on SWE-bench Verified (`22.0%` base):

| Strategy | 512 Traj | 1,024 Traj | 2,048 Traj |
| :--- | :---: | :---: | :---: |
| Random | 45.8% | 50.3% | 52.8% |
| Diverse repo | 44.0% | 49.0% | 52.2% |
| Concentrated / Multi-file / Composite | 47.5–48.1% | 51.3–52.1% | 53.4–54.2% |
| Large diff | 49.5% | 52.2% | 52.9% |

  Scaling `512 -> 2,048` yielded `+8.2` points on the weakest heuristic, exceeding the `5.5`-point spread across selection heuristics. *SWE-smith* similarly showed logarithmic gains with **unique repository count** (4 vs. 100 repos at fixed 700 traces).
- **Held-out generalization (`AgentRefine`, Fu et al., ICLR 2025)**: Most held-out errors fall into **format errors**, **illogical reasoning**, and **repeated-action loops**; training on **self-correction across diverse environments** drives out-of-domain robustness.
- **Reconciliation (Qwen Team, 2026)**: At a fixed budget (`N` samples), quality filtering (`23.52%`) beats random (`21.61%`), while scaling to a larger pool (`24.75%`) still wins when compute/data allow.

## 5. Practical 5-Step Data Curation Checklist

1. **Verify tasks**: Confirm clean container build, non-leaky setup, and fair tests (fail on start x2, pass on oracle x4).
2. **Screen difficulty**: Retain mixed-reward tasks (`1–3/4` pass rate) and refresh as the model improves.
3. **Audit successes**: Scan passing traces for the 7 shortcut classes and trim redundant/risky loops.
4. **Salvage failures**: Retain outcome-tagged failures (NAT) or valid prefixes (EEF) on hard subtasks.
5. **Scale diversity**: Expand unique repositories, harnesses, and self-correction traces.
