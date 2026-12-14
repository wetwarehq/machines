# Closed Timelike Curve (CTC) Computer

- **Slug:** `ctc-computer`
- **Year:** 1991
- **Authors:** David Deutsch; Scott Aaronson & John Watrous (2009)
- **Category:** `quantum-relativistic`
- **Formalization Tier:** `executable`
- **Computability Power:** $`\text{CTCP} = \text{CTCBQP} = \text{PSPACE}`$ (both classical and quantum CTC computers equal polynomial space!).

## Formal Definition

In Deutsch's causal-consistency model of a Closed Timelike Curve (CTC), a computation couples a chronology-respecting (CR) register initialized to input $`x`$ with a chronology-violating (CTC) register sent backward in time, via a reversible/unitary (or stochastic) channel $`\Phi_x`$:

```math
\rho_{\text{CTC}} = \text{Tr}_{\text{CR}}\!\left[ U \left( |x\rangle\langle x| \otimes \rho_{\text{CTC}} \right) U^\dagger \right]
```

Nature enforces **causal consistency**: the state $`\rho_{\text{CTC}}`$ emerging from the wormhole must equal a **fixed point** (stationary distribution / invariant density matrix) of the induced map $`\mathcal{F}_x(\rho) = \text{Tr}_{\text{CR}}[U(|x\rangle\langle x| \otimes \rho) U^\dagger]`$. By Schauder's fixed-point theorem, at least one valid fixed point always exists.

## Faithfulness Boundary

Exact fixed-point solver for finite classical/stochastic CTC registers (solving $`M_x p = p`$, $`\sum p_i = 1, p_i \ge 0`$ via damped power iteration / Markov stationary distribution). Classical simulation scales with the CTC state-space dimension ($`2^k`$) while faithfully reproducing Deutsch's consistency condition.

## Executable Witness

`machine.py` verifies:
1. **Grandfather Paradox resolution:** a 1-bit CTC wired through a `NOT` gate ($`b \mapsto 1 - b`$) has no deterministic fixed point, so Deutsch's causal-consistency equation uniquely forces the maximally mixed fixed point $`p = (0.5, 0.5)`$.
2. **Aaronson's NP-in-CTC fixed-point solver:** solves a 3-SAT instance in a single pass through the CTC circuit by returning $`x`$ unchanged if $`x`$ satisfies the formula, and incrementing $`x \mapsto (x + 1) \bmod 2^n`$ otherwise — making the unique satisfying assignment the **unique causal fixed point** with probability $`1.0`$!

## References

- D. Deutsch, *Quantum Mechanics near Closed Timelike Lines*, Phys. Rev. D 44(10) (1991), 3197–3217.
- S. Aaronson & J. Watrous, *Closed Timelike Curves Make Quantum and Classical Computing Equivalent*, Proc. R. Soc. A 465 (2009), 631–647.
