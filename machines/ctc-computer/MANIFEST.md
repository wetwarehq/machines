# Closed Timelike Curve (CTC) Computer — Manifest

A computer plugged into a time loop: instead of letting you rewrite the past, nature forces whatever comes *out* of the wormhole to match whatever goes *into* it — turning physics itself into an instant fixed-point solver.

## First Principles (25%)

When you hear "send a bit backward in time," you immediately hit the **Grandfather Paradox**: wire the wormhole's output through a `NOT` gate back into its input ($`b \mapsto 1 - b`$). If `0` comes out, `1` goes in — contradiction.

David Deutsch (1991) resolved the paradox without banning time loops by moving from deterministic states to **probability distributions / density matrices**: nature requires causal consistency, meaning the state $`\rho_{\text{CTC}}`$ emerging from the past must equal the state sent back into the past after interacting with your input $`x`$:

```math
\rho_{\text{CTC}} = \text{Tr}_{\text{CR}}\!\left[U\left(|x\rangle\langle x| \otimes \rho_{\text{CTC}}\right)U^\dagger\right]
```

By Schauder's fixed-point theorem, every continuous map on probability distributions has **at least one** fixed point. Paradox disappears — and in exchange, the universe has to find a fixed point of your circuit for you!

## Brute Fact (25%)

- **Primitives:** a normal chronology-respecting register (CR, initialized to input $`x`$), a time-looping register (CTC), and a circuit $`U`$ whose output on the CTC wires loops back to its own past input.
- **Concrete run (`machine.py`):**
  - **Grandfather Paradox (`NOT` loop):** no deterministic bit (`0` or `1`) satisfies $`b = 1 - b`$, so the consistency equation uniquely locks onto the 50/50 mixed distribution `p = (0.5, 0.5)`.
  - **1-Loop 4-variable SAT solver:** takes a formula uniquely satisfied by `x = 0b1011 = 11`. The circuit checks the candidate coming out of the wormhole: if it satisfies the formula, send it back unchanged; if not, send `(x + 1) mod 16` back. Any non-solution contradicts itself, forcing the unique causal fixed point `x = 11` with probability `> 0.999999` in a single pass!
- **Hard boundary:** Classical simulation of a $`k`$-bit CTC register requires solving $`M_x p = p`$ on a $`2^k`$-dimensional state space (exponential classical effort). Physically, traversable CTCs are speculative solutions of General Relativity and likely forbidden by quantum gravity.

## Abstraction (50%)

**Core lens — Computation as Finding a Stationary Distribution of a Self-Consistent World:** A CTC computer does **not** win by giving you "infinite time to compute" — you still run a polynomial-size circuit. Its real power is **offloading fixed-point discovery onto causal consistency**: you design a circuit whose *only* self-consistent history is the answer to your hard problem.

- **The Shocking Complexity Theorem ($`\text{CTCP} = \text{CTCBQP} = \text{PSPACE}`$):** Aaronson & Watrous (2009) proved two deep surprises:
  1. **Why it reaches all of PSPACE (not just NP):** Finding a stationary distribution of an exponentially large Markov chain is PSPACE-complete. By encoding a PSPACE Turing machine's history step-by-step in the CTC transition (resetting to the start if the history is inconsistent or unfinished, preserving the accepting configuration once reached), nature's fixed-point constraint solves **every** PSPACE problem (TQBF, generalized chess) in polynomial time.
  2. **Why quantum adds zero extra power ($`\text{CTCP} = \text{CTCBQP}`$):** Classical probabilistic CTCs *already* solve PSPACE, and finding a quantum channel's fixed-point density matrix can itself be solved in PSPACE. Time loops erase the gap between classical and quantum computing!
- **Counterexample (what is *not* a Deutsch CTC computer):** A sci-fi "branching timeline" time machine (where changing the past spawns a new universe) imposes no fixed-point equation on a single history, so it does not automatically force `SAT` witnesses into existence. Likewise, a postselected quantum computer (`PostBQP = PP`) is weaker than `PSPACE` (unless `PP = PSPACE`) because postselection only conditions on an event rather than solving an arbitrary nonlinear fixed point.
- **What you can predict:** If you wire a CTC circuit with *multiple* fixed points (e.g., an identity wire $`x \mapsto x`$ where every state is consistent), nature isn't forced to give you your preferred answer — you must intentionally make every wrong answer paradoxical so only the solution survives.

## Feynman Check

- **Without jargon:** Wire a time loop so every wrong guess causes a grandfather paradox and only the right answer can exist without contradicting itself.
- **Example vs. counterexample:** Incrementing non-solutions `x -> x+1` until a SAT solution fixes itself (CTC fixed-point solver) vs. an unconditioned `x -> x` wire (every garbage bit is self-consistent).
- **What breaks it:** If a problem has zero solutions, the circuit shifts to a uniform cycle over all states instead of halting cleanly; physically, no verified CTC exists in nature.
