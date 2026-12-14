# von Neumann Universal Constructor (29-State Cellular Automaton)

- **Slug:** `von-neumann-universal-constructor`
- **Year:** 1948
- **Author:** John von Neumann (completed by Arthur W. Burks, 1966)
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** Turing-universal AND construction-universal (self-reproducing cellular automaton).

## Formal Definition

von Neumann's cellular automaton is a 2D synchronous lattice automaton:

```math
M = \langle \mathbb{Z}^2, \mathcal{N}_4, \Sigma_{29}, \tau \rangle
```

where $`\mathcal{N}_4 = \{(0,0), (+1,0), (0,+1), (-1,0), (0,-1)\}`$ is the 4-neighbor von Neumann neighborhood and $`|\Sigma_{29}| = 29`$:
- **1 Ground state:** $`U`$ (unexcitable / quiescent blank)
- **8 Sensitized states:** $`S, S_0, S_1, S_{00}, S_{01}, S_{10}, S_{11}, S_{000}`$ (a binary construction decision tree converting $`U`$ into any functional cell via incoming ordinary pulses)
- **8 Ordinary transmission states:** $`O_d^{(q)}`$ for direction $`d \in \{E, N, W, S\}`$ and excitation $`q \in \{0, 1\}`$ (construct new cells and transmit signals)
- **8 Special transmission states:** $`P_d^{(q)}`$ for $`d \in \{E, N, W, S\}`$ and $`q \in \{0, 1\}`$ (destroy/reset ordinary & confluent cells back to $`U`$)
- **4 Confluent states:** $`C_{q_t, q_{t-1}}`$ for $`q_t, q_{t-1} \in \{0, 1\}`$ (2-cycle delay, logical AND gate on all incoming ordinary wires, and multi-way signal fan-out)

The universal constructor uses an embedded tape, Turing control head, and construction arm to read a binary blueprint and build an identical copy of the machine plus its tape.

## Faithfulness Boundary

Exact implementation of all **29 states** and the canonical von Neumann local transition rule $`\tau`$ (sensitization tree, ordinary/special transmission, mutual destruction, and confluent AND/fan-out) on a finite sparse grid. Full self-replicating blueprints (e.g., Nobili/Pesavento ~6,300+ cells) run on the same rule table but exceed compact unit-test budgets; `selftest()` verifies the exact local transition laws and constructive synthesis primitives.

## Executable Witness

`machine.py` verifies:
1. Exactly **29 distinct states** in $`\Sigma_{29}`$.
2. **Ordinary signal propagation** down an east-pointing wire.
3. **Confluent AND + fan-out gate:** fires only when *all* incoming ordinary inputs are excited, and fans out with 1-step delay to all adjacent non-incoming ordinary wires.
4. **Universal construction primitive:** an ordinary transmission head firing the canonical pulse train `1, 0, 0, 0, 0` converts a blank ground cell $`U`$ step-by-step through $`S \to S_0 \to S_{00} \to S_{000} \to O_E^{(0)}`$ (synthesizing a new east-pointing ordinary transmission cell from blank space).
5. **Special destruction primitive:** an excited special transmission cell resets an ordinary cell back to $`U`$.

## References

- J. von Neumann, *Theory of Self-Reproducing Automata*, edited and completed by A. W. Burks, University of Illinois Press (1966).
- U. Pesavento, *An Implementation of von Neumann's Self-Reproducing Machine*, Artificial Life 2(4) (1995), 337–354.
