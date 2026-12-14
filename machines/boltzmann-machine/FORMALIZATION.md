# Boltzmann Machine

- **Slug:** `boltzmann-machine`
- **Year:** 1985
- **Authors:** David H. Ackley, Geoffrey E. Hinton, Terrence J. Sejnowski
- **Category:** `stochastic`
- **Formalization Tier:** `executable`
- **Computability Power:** Universal approximator of discrete binary probability distributions (via hidden units and Ising energy landscapes).

## Formal Definition

A Boltzmann Machine is a stochastic undirected binary network:

```math
M = \langle V, H, W, b, T \rangle
```

over binary state vectors $`s = (v, h) \in \{0, 1\}^{|V| + |H|}`$, symmetric zero-diagonal weight matrix $`W = W^\top`$ ($`W_{ii} = 0`$), bias vector $`b \in \mathbb{R}^n`$, and temperature $`T \gt 0`$. Each state has energy:

```math
E(s) = -\frac{1}{2} s^\top W s - b^\top s
```

and equilibrium Boltzmann probability:

```math
P(s) = \frac{1}{Z} \exp\!\left(-\frac{E(s)}{T}\right), \qquad Z = \sum_{s' \in \{0,1\}^n} \exp\!\left(-\frac{E(s')}{T}\right)
```

Asynchronous Glauber/Gibbs updates flip unit $`i`$ according to $`P(s_i = 1 \mid s_{-i}) = \sigma\!\left(\frac{1}{T}\left(b_i + \sum_j W_{ij} s_j\right)\right)`$, which satisfies detailed balance and converges to $`P(s)`$.

## Faithfulness Boundary

Exact partition function $`Z`$ and marginal probabilities are computable for small $`n`$ ($`O(2^n)`$); for larger networks, faithful equilibrium sampling proceeds via Markov chain Monte Carlo (Gibbs sampling).

## Executable Witness

`machine.py` verifies:
1. **Exact Boltzmann distribution** normalization ($`\sum_s P(s) = 1`$) and symmetry of $`W`$.
2. **Detailed-balance Gibbs convergence:** empirical frequencies from 25,000 Gibbs sweeps on a 4-unit Ising Boltzmann machine match the exact analytical Boltzmann distribution within $`L_1`$ error $`\lt 0.04`$.
3. **Restricted Boltzmann Machine (RBM) learning:** contrastive-divergence (`CD-1`) updates lower the energy of a 2-bit XOR/parity dataset relative to invalid states.

## References

- D. H. Ackley, G. E. Hinton & T. J. Sejnowski, *A Learning Algorithm for Boltzmann Machines*, Cognitive Science 9(1) (1985), 147–169.
- G. E. Hinton, *Training Products of Experts by Minimizing Contrastive Divergence*, Neural Computation 14(8) (2002), 1771–1800.
