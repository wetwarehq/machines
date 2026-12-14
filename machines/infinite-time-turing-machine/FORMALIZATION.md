# Infinite-Time Turing Machine (ITTM)

- **Slug:** `infinite-time-turing-machine`
- **Year:** 2000
- **Authors:** Joel David Hamkins, Andy Lewis
- **Category:** `hypercomputation-logic`
- **Formalization Tier:** `spec-only`
- **Computability Power:** Hypercomputational (decides the classical Halting Problem $`0'`$, all of $`\Pi^1_1`$, and strictly more — up to $`\Delta^1_2`$ writable ordinals).

## Formal Definition

An Infinite-Time Turing Machine (ITTM) extends a 3-tape binary Turing machine (input, scratch, output tapes over $`\{0, 1\}^{\mathbb{N}}`$) to run across **transfinite ordinal time** $`\alpha \in \text{Ord}`$:

```math
M = \langle Q, \{0, 1\}, \delta, q_0, q_{\text{limit}}, q_{\text{halt}} \rangle
```

- **Successor ordinal $`\alpha + 1`$:** standard deterministic Turing transition $`\delta`$.
- **Limit ordinal $`\lambda`$ (such as $`\omega, \omega \cdot 2, \dots`$):**
  1. Control state jumps to the distinguished limit state $`q_{\text{limit}}`$;
  2. All tape heads reset to cell $`0`$;
  3. Every tape cell $`i \in \mathbb{N}`$ takes the **limit superior** of its previous binary values:

     ```math
     T_\lambda(i) = \limsup_{\beta \lt \lambda} T_\beta(i) = \begin{cases} 1 & \text{if } T_\beta(i) = 1 \text{ cofinally often before } \lambda \\ 0 & \text{otherwise} \end{cases}
     ```

## Faithfulness Boundary

`spec-only`: True transfinite execution across arbitrary limit ordinals is **hypercomputational and non-executable** on physical/Turing computers. `machine.py` formalizes the exact successor-ordinal transition and exact $`\limsup`$ limit-ordinal rule, supports exact symbolic $`\omega`$-limit evaluation **only** for provably eventually periodic finite-space runs (where $`\limsup`$ is decidable), and raises `NonExecutableBoundaryError` for arbitrary non-periodic transfinite evolution.

## Executable Witness

`machine.py` verifies:
1. Exact $`\limsup`$ limit-ordinal cell semantics (flashing cell $`0, 1, 0, 1, \dots \mapsto \limsup = 1`$; eventually-zero cell $`\mapsto 0`$).
2. **ITTM Halting-Problem Decider** on finite-state sub-TMs: writes a `1` on the flag cell iff the simulated machine halts before $`\omega`$, resets cleanly at $`q_{\text{limit}}`$ via exact cycle-detected $`\omega`$-limit, and decides both a halting sub-TM (accepts `1`) and an infinite-looping sub-TM (returns `0`)!
3. **Hypercomputation boundary enforcement:** requesting an arbitrary non-periodic transfinite limit raises `NonExecutableBoundaryError`.

## References

- J. D. Hamkins & A. Lewis, *Infinite Time Turing Machines*, Journal of Symbolic Logic 65(2) (2000), 567–604 (arXiv:math/9808093).
