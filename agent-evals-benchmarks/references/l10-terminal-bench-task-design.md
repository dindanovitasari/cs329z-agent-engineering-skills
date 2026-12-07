# L10: Terminal-Bench, Harbor & Task Authoring

Source: Stanford CS 329Z Lecture 10 (*Evaluating Agents: Terminal-Bench and Harbor* — Alex Shaw & Ryan Marten) and `assignment2-harness`.

## 1. Eval-Driven Agent Development & Harbor Primitives

In agentic engineering, **evals are the source of truth** (analogous to specs/tests in traditional software):

| Term | Definition |
| :--- | :--- |
| **Task** | Single test with defined inputs, environment, and success criteria |
| **Trial** | One independent attempt at a task |
| **Benchmark** | Suite of tasks measuring targeted capabilities |
| **Verifier (Grader)** | Logic scoring final environment state and/or trajectory |
| **Trajectory (Trace)** | Complete record of actions, observations, artifacts, rewards |
| **Evaluation Harness** | Infrastructure orchestrating trials, sandboxes, and scoring (`Harbor`) |
| **Agent Harness** | Scaffold enabling an LLM to act (`mini-SWE-agent`, `Terminus`, etc.) |

**Standard Harbor Task Layout**:
```text
tasks/<task-id>/
├── task.toml            # Metadata, timeouts, resource limits
├── instruction.md       # Problem statement shown to the agent
├── environment/
│   └── Dockerfile       # Reproducible container + initial assets
├── solution/
│   └── solve.sh         # Reference solution run by the oracle agent
└── tests/
    ├── test.sh          # Verifier entry point (hidden from agent during trial)
    └── test_outputs.py  # Behavioral assertions writing reward in [0, 1]
```

## 2. Task Design & Verifier Rules (Terminal-Bench & HW2)

1. **Align Instruction and Verifier (1-to-1 Mapping)**:
   - Every behavior the verifier checks must be stated or clearly implied in `instruction.md`; every requirement in `instruction.md` must be checked by the verifier.
   - Avoid hidden assumptions (underspecified constraints) or prescriptive overspecification (demanding exact unrequested function names/messages when any correct solution should pass).
2. **Design Authentic, Multi-Turn Environments**:
   - Prefer real software/containers and multi-container services over brittle mocks.
   - Bake in external network dependencies during image build (`Dockerfile`) to eliminate runtime flakiness.
   - Require genuine exploration -> execution -> verification loops rather than one-command lookups.
3. **Prevent Reward Hacking via Structural Isolation**:
   - Lock down the agent environment and isolate `tests/` so the agent cannot read, tamper with, or overwrite the verifier during execution.
   - Ensure the starting state (no-op agent) scores `0.0` reward.
4. **Build Realistic Oracle Solutions**:
   - Write `solution/solve.sh` to mimic authentic steps an agent would take (never hardcode final artifacts without solving the problem).

## 3. Task QA & Continuous Benchmark Maintenance

Treat tasks as living software with CI/CD and semantic versioning `(Env, Verifier, Metadata)`:

- **Multi-Stage Task QA**:
  1. Static checks (schema, `task.toml`, paths, no leaked secrets/tests).
  2. **Oracle validation**: `harbor run --agent oracle` must achieve reward `1.0` reliably from a clean checkout.
  3. **Adversarial / shortcut testing**: Run incomplete, wrong, and cheat agents against the verifier to confirm false positives are rejected.
  4. **Frontier model trials**: Run multiple independent attempts (e.g., `n=5`) and inspect trajectories via an agent judge / human review to verify failures reflect genuine capability gaps rather than task bugs or infra flakiness.
- **Full Receipts**: Store per-trial trajectories, verifier logs, artifacts, and rewards for every benchmark row.
- **Trajectory Diagnostics (HW2)**: Plot and inspect *effort distribution* (inspect vs. edit vs. test), *command patterns*, *exploration-to-implementation transitions*, *repeated/stuck loops*, and *failure-recovery* behavior.
