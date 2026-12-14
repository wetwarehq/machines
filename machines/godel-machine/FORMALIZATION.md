# Gödel Machine

- **Slug:** `godel-machine`
- **Year:** 2003
- **Author:** Jürgen Schmidhuber
- **Category:** `hypercomputation-logic`
- **Formalization Tier:** `bounded`
- **Computability Power:** Self-referential, provably optimal self-improving problem solver (bounded by Gödel's incompleteness and proof-search complexity).

## Formal Definition

A Gödel Machine is a self-referential agent tuple:

```math
M = \langle p_0, u, \mathcal{A}, \text{ProofChecker}, \text{ProofSearcher}, \text{Switch} \rangle
```

where:
- $`p_t \in \mathcal{P}`$ is the machine's current software (including both its problem-solving policy and its proof-searcher);
- $`u : \mathcal{P} \to \mathbb{R}`$ is a formally specified expected-utility objective;
- $`\mathcal{A}`$ is an axiomatic proof system encoding the semantics of $`M`$, its hardware, and its environment;
- $`\text{Switch}(p', \pi)`$ rewrites $`p_t \leftarrow p'`$ **if and only if** the independent proof-checker verifies that $`\pi`$ is a sound formal proof in $`\mathcal{A}`$ of the target theorem:

```math
\mathcal{A} \vdash \pi : \quad \mathbb{E}[u(p') \mid h_t] \gt \mathbb{E}[u(p_t) \mid h_t]
```

By Schmidhuber's Global Optimality Theorem, any self-rewrite accepted by a sound proof-checker is guaranteed to be globally utility-improving.

## Faithfulness Boundary

`bounded`: The formal specification, AST representation of self-modifiable policies, independent proof-verification kernel, and finite-domain proof searcher are **faithfully executable in code**. Unbounded general-purpose self-improvement over arbitrary Peano/ZFC arithmetic is intractable (and incomplete by Gödel's theorem), so the executable witness operates over a sound, decidable finite-horizon arithmetic proof system.

## Executable Witness

`machine.py` implements an independent sound proof-verification kernel (`verify_proof`) and a bounded Gödel Machine over executable policy ASTs:
1. **Soundness guard:** rejects a forged/unsound proof attempting to install a lower-utility policy rewrite.
2. **Provably optimal self-modification:** searches candidate rewrites, constructs a machine-checkable step-by-step evaluation proof $`\pi`$ establishing exact expected utility $`U(p') \gt U(p_0)`$ over the full environment support, passes $`\pi`$ through the independent kernel, and commits the self-rewrite!

## References

- J. Schmidhuber, *Gödel Machines: Fully Self-Referential Optimal Universal Self-Improvers*, in *Artificial General Intelligence* (2007), 199–226 (arXiv:cs/0309048, 2003).
