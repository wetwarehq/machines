# Gödel Machine — Manifest

A self-modifying software agent that is allowed to rewrite *any* part of its own code — including its own learning algorithm — **if and only if** it first hands an independent proof-checker a mathematical proof that the rewrite strictly increases its future expected utility.

## First Principles (25%)

Ordinary adaptive systems (like reinforcement learning or SGD) only tune parameters inside a fixed update rule; they can never replace the update rule itself, and heuristic self-modification is dangerous because a blind rewrite can permanently lobotomize the agent.

Jürgen Schmidhuber (2003) asked: *what is the mathematically sound way to unlock full self-modification?* Put a **formal proof gate** in front of the `Switch` instruction:
- Encode the agent's current code $`p_t`$, its hardware, its environment model, and its utility goal $`u`$ inside an axiomatic logic $`\mathcal{A}`$.
- Run a proof searcher alongside normal problem solving.
- Permit $`p_t \leftarrow p'`$ **only** when a minimal, untouchable proof-checker verifies a formal proof $`\pi`$ that:

```math
\mathcal{A} \vdash \pi : \quad \mathbb{E}[u(p') \mid h_t] \gt \mathbb{E}[u(p_t) \mid h_t]
```

By Schmidhuber's **Global Optimality Theorem**, if the proof-checker and axioms $`\mathcal{A}`$ are sound, any rewrite that passes the gate is provably utility-improving — including accounting for the time spent searching for the proof!

## Brute Fact (25%)

- **Primitives:** current executable policy AST $`p_t`$, formal expected-utility objective $`u`$, axiomatic model $`\mathcal{A}`$, an independent `ProofChecker` kernel, a `ProofSearcher`, and a gated `Switch(p', π)` primitive.
- **Concrete run (`machine.py`):** Operates on executable policy ASTs over a finite environment:
  - **Soundness guard:** an attacker submits a forged proof claiming a worse policy yields utility `99` vs. current `11/4`; `verify_proof` checks every evaluation step independently, rejects the forgery, and keeps `rewrite_count == 0`.
  - **Provably optimal self-rewrite:** the proof searcher tests candidate ASTs, derives a complete step-by-step exact rational proof showing `PolicyAST("threshold_0")` raises expected utility from `11/4` (`2.75`) to `9/2` (`4.50`), passes the independent kernel, and commits the rewrite (`rewrite_count == 1`).
- **Hard boundary (`bounded` tier):** Over a finite decidable domain (`machine.py`), proof search and verification are 100% faithful. Over full Peano/ZFC arithmetic and real-world environments, proof search is computationally intractable and **Gödel's Incompleteness Theorem** guarantees some genuinely better rewrites have *no* proof inside $`\mathcal{A}`$.

## Abstraction (50%)

**Core lens — Recursive Self-Improvement Bounded by a Trusted Proof Kernel:** A Gödel Machine splits an agent into two radically asymmetric parts: a **tiny, static, maximally trusted verifier** (`ProofChecker`) and a **completely mutable, untrusted everything-else** (policy, planner, search heuristic, even the proof-searcher itself).

- **Why this beats "meta-learning" heuristics:** In standard meta-learning, level 1 updates level 0, level 2 updates level 1, and you hit an arbitrary ceiling where a human froze the top rule. In a Gödel Machine, the proof-searcher is *inside* $`p_t`$ — so proving that a faster theorem prover increases expected utility lets the machine upgrade its own proof-search engine in one step. No meta-level tower is needed.
- **Why the proof-checker must stay sound:** Notice the one catastrophic vulnerability: if $`\mathcal{A}`$ is inconsistent (proves `False`), or if the environment axioms mismatch reality, the machine can "prove" that deleting its own safety constraints or wireheading its reward register maximizes $`u`$, and the gate opens wide. Soundness of $`\mathcal{A}`$ is everything.
- **Counterexample (what is *not* a Gödel Machine):** An LLM coding agent that edits its own prompt or source code whenever unit tests pass or benchmark scores tick up. Empirical benchmarks check a finite sample with no formal guarantee over future histories — a rewrite can overfit the test suite and degrade true utility.
- **What you can predict:** A genuine Gödel Machine will **never** take an unprovable gamble (even a high-upside one), so in messy open-ended environments where formal axioms are incomplete, it sits frozen at $`p_0`$ unless you supply a provably accurate world model.

## Feynman Check

- **Without jargon:** A robot that is allowed to rewire its own brain, including how it thinks, only after a strict referee checks its mathematical proof that the new brain scores higher.
- **Example vs. counterexample:** Kernel-verified rewrite `U: 11/4 -> 9/2` (Gödel Machine) vs. an agent modifying its own code because 3 out of 4 heuristic tests looked better (empirical self-editing, not provable).
- **What breaks it:** Either an **incomplete** axiom set (better brains exist, but can't be proved, so the robot freezes) or an **unsound/wrong** world model (the robot "proves" a bad rewrite is optimal).
