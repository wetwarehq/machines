# Quantum Turing Machine

- **Slug:** `quantum-turing-machine`
- **Year:** 1985
- **Author:** David Deutsch (formalized by Ethan Bernstein & Umesh Vazirani, 1997)
- **Category:** `quantum-relativistic`
- **Formalization Tier:** `executable`
- **Computability Power:** Same computability as a classical Turing machine; defines polynomial-time quantum complexity class $`\text{BQP}`$.

## Formal Definition

A Quantum Turing Machine (QTM) replaces classical configurations with complex unit vectors in the Hilbert space $`\mathcal{H} = \ell^2(\mathcal{C})`$ spanned by classical configurations $`c = (q, T, h)`$:

```math
M = \langle Q, \Sigma, \Gamma, b, \delta, q_0, F \rangle, \qquad \delta : Q \times \Gamma \times \Gamma \times Q \times \{-1, +1\} \to \mathbb{C}
```

The induced time-evolution operator $`U : \mathcal{H} \to \mathcal{H}`$ must be **unitary** ($`U^\dagger U = U U^\dagger = I`$), ensuring norm preservation ($`\sum_c |\alpha_c|^2 = 1`$) at every step. Measurement in the computational basis yields configuration $`c`$ with Born probability $`P(c) = |\alpha_c|^2`$.

## Faithfulness Boundary

Exact classical simulation of complex state-vector evolution and explicit unitarity verification ($`U^\dagger U = I`$ within floating-point tolerance). Simulation requires $`O(|\mathcal{C}|)`$ amplitudes (exponential in active qubits/tape cells) while preserving exact interference semantics.

## Executable Witness

`machine.py` verifies:
1. **Unitarity check** ($`U^\dagger U = I`$) on both a Hadamard coin-walk QTM step and Deutsch's algorithm circuit/operator.
2. **Constructive/destructive interference:** Deutsch's algorithm distinguishes constant ($`f(0)=f(1)`$) from balanced ($`f(0) \ne f(1)`$) Boolean oracles in **1 query** with Born measurement probability $`1.000000`$.
3. **1D Hadamard quantum walk** norm preservation ($`\sum |\alpha|^2 = 1`$) and asymmetric interference profile after 5 steps.

## References

- D. Deutsch, *Quantum Theory, the Church–Turing Principle and the Universal Quantum Computer*, Proc. R. Soc. Lond. A 400 (1985), 97–117.
- E. Bernstein & U. Vazirani, *Quantum Complexity Theory*, SIAM J. Comput. 26(5) (1997), 1411–1473.
