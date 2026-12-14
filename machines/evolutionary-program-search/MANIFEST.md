# Evolutionary Program-Search Machine — Manifest

Instead of searching directly for a huge mathematical object (like a giant set of points), this machine evolves **short executable programs that build the object**, keeping only mutations that pass an exact deterministic referee.

## First Principles (25%)

Suppose you want the largest subset of $`\mathbb{F}_3^n`$ with no three points on a line (the Cap Set Problem). In dimension $`n`$, there are $`3^n`$ points and $`2^{3^n}`$ subsets — direct search over subsets dies instantly as $`n`$ grows.

Two observations flip the problem:
1. **Good objects have short generating rules.** Most extremal combinatorial objects are highly structured; a tiny priority function `score(v)` that greedily picks points one by one compresses a massive object into a few lines of code.
2. **Generate freely, verify strictly.** Stochastic proposers (mutators or LLMs) hallucinate constantly if asked for proofs or raw objects — *but* if they only propose candidate **programs** and an exact, incorruptible verifier $`V(p)`$ executes each program and scores its output, hallucinations are killed instantly and only genuine improvements survive.

## Brute Fact (25%)

- **Primitives:** a population of program ASTs $`\mathcal{P}`$ split across $`K`$ semi-isolated **islands**, a mutation/crossover proposer $`\mu`$, an exact deterministic verifier $`V : \mathcal{P} \to \mathbb{R}`$, tournament selection, and periodic **island resets** (wiping weak islands and reseeding them from top elites).
- **Concrete run (`machine.py`):** Runs 4 islands × 8 programs for 35 generations on the **FunSearch Cap Set benchmark in $`\mathbb{F}_3^4`$** ($`81`$ vectors). Starting from random priority ASTs, evolution discovers a program that greedily constructs a **20-point cap set** — hitting the **exact theoretical maximum** for $`\mathbb{F}_3^4`$, independently verified to contain zero collinear triples ($`a + b + c \equiv 0 \pmod 3`$).
- **Hard boundary:** `machine.py` replaces an external LLM proposer with offline deterministic AST mutation/crossover so verification needs zero API calls. The architecture only works when you possess a **fast, exact, game-proof evaluator $`V`$** — without an exact scorer, evolution exploits loopholes (reward hacking).

## Abstraction (50%)

**Core lens — Decoupling Creative Search from Ground Truth via Program Compression:** Evolutionary program search is **Darwinian search lifted from phenotype space (objects) to genotype space (algorithms)**, guarded by a formal sandbox.

- **Three structural advantages of searching programs instead of objects:**
  1. **Scale transfer:** A 5-line priority rule evolved on $`\mathbb{F}_3^4`$ can be executed immediately on $`\mathbb{F}_3^8`$ — a raw list of 20 vectors cannot generalize to higher dimensions at all.
  2. **Human interpretability:** The winning output is readable code (`score(v)`), letting mathematicians inspect *why* the construction works and turn empirical wins into general theorems.
  3. **Zero hallucination leak:** Because $`V(p)`$ actually runs `p` and checks every constraint (`is_cap_set`), a "plausible-sounding" broken program scores `0` and dies.
- **Why multi-island dynamics + resets are essential:** A single greedy population collapses onto one mediocre local optimum within a few generations. Isolating $`K`$ islands lets different algorithmic strategies speciate in parallel; periodically wiping the worst islands and seeding them with champions from the best islands balances **exploration** (diversity) and **exploitation** (refinement).
- **Counterexample (what is *not* evolutionary program search):** Asking an LLM directly to "output a 20-point cap set in $`\mathbb{F}_3^4`$" in one shot (no program compression, no verifier loop — it silently includes collinear triples). Equally, standard gradient descent on continuous weights cannot natively navigate discrete symbolic program trees with discontinuous combinatorial scores.
- **What you can predict:** Anytime a problem sits in the sweet spot **"hard to discover, fast and exact to score"** (packing, matrix multiplication tensors, scheduling heuristics, extremal graphs), island-based program search will outperform direct object search — and if your scorer is slow or approximate, progress stalls.

## Feynman Check

- **Without jargon:** Evolve tiny recipes instead of giant cakes, split populations onto separate islands so they don't copy the same mediocre recipe, and let a strict referee test every cake for real.
- **Example vs. counterexample:** Evolving a 5-line priority rule that builds an optimal 20-point $`\mathbb{F}_3^4`$ cap set (FunSearch) vs. prompting a chatbot to guess 20 vectors directly (unverified hallucination).
- **What breaks it:** An imperfect or slow verifier — evolution will ruthlessly exploit any bug in $`V`$ or starve if evaluating one program takes hours.
