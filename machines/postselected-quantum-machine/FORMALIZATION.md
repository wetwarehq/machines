# Postselected Quantum Machine (PostBQP)

- **Slug:** `postselected-quantum-machine`
- **Year:** 2005
- **Author:** Scott Aaronson
- **Category:** `quantum-relativistic`
- **Formalization Tier:** `executable`
- **Computability Power:** $`\text{PostBQP} = \text{PP}`$ (contains $`\text{NP}`$, $`\text{coNP}`$, and the entire Polynomial Hierarchy by Toda's theorem).

## Formal Definition

A Postselected Quantum Machine ($`\text{PostBQP}`$) consists of a polynomial-time unitary quantum circuit $`U`$ acting on $`n`$ qubits initialized to $`|0^n\rangle`$, followed by **conditioning (postselection)** on a designated register $`P`$ landing in a fixed outcome (say $`P = 1`$) with strictly positive probability $`\langle \psi | \Pi_{P=1} | \psi \rangle \gt 0`$:

```math
|\psi_{\text{post}}\rangle = \frac{\Pi_{P=1} U |0^n\rangle}{\|\Pi_{P=1} U |0^n\rangle\|}
```

The machine accepts iff measuring the decision qubit $`O`$ in $`|\psi_{\text{post}}\rangle`$ yields $`1`$ with probability $`\ge 2/3`$ (and rejects if $`\le 1/3`$).

## Faithfulness Boundary

Exact classical state-vector simulation: we evolve $`U|0^n\rangle`$, project onto the postselection subspace $`\Pi_{P=1}`$ (checking $`P(\text{post}) \gt 0`$), renormalize, and compute exact conditional acceptance probabilities. Classical simulation scales as $`O(2^n)`$ memory/time.

## Executable Witness

`machine.py` implements **Aaronson's $`\text{PP} \subseteq \text{PostBQP}`$ majority-counting construction**: given a Boolean function $`f : \{0, 1\}^m \to \{0, 1\}`$ with $`s = |\{x : f(x) = 1\}|`$ satisfying assignments, a single uniform superposition + postselection gadget amplifies even a razor-thin 1-assignment majority ($`s \ge 2^{m-1} + 1`$ vs. $`s \le 2^{m-1} - 1`$) into a cleanly separated conditional output probability.

## References

- S. Aaronson, *Quantum Computing, Postselection, and Probabilistic Polynomial-Time*, Proc. R. Soc. A 461(2063) (2005), 3473–3482 (arXiv:quant-ph/0412187).
