# Ramanujan Machine

- **Slug:** `ramanujan-machine`
- **Year:** 2019
- **Authors:** Gal Raayoni, Shahar Gottlieb, Yahel Manor, George Pisha, Yoav Harris, Uri Mendlovic, Doron Haviv, Yaron Hadad, Ido Kaminer
- **Category:** `discovery`
- **Formalization Tier:** `executable`
- **Computability Power:** Algorithmic mathematical conjecture generator (Meet-in-the-Middle polynomial continued fraction & Conservative Matrix Field search).

## Formal Definition

The Ramanujan Machine searches for conjectural identities equating a target mathematical constant $`c \in \mathbb{R}`$ (such as $`\pi, e, \ln 2, \zeta(3)`$, or Catalan's $`G`$) to a **Polynomial Continued Fraction (PCF)** or more generally a **Conservative Matrix Field (CMF)** trajectory:

```math
\frac{p(c)}{q(c)} = a_0 + \cfrac{b_1}{a_1 + \cfrac{b_2}{a_2 + \cfrac{b_3}{a_3 + \ddots}}}, \qquad a_n, b_n \in \mathbb{Z}[n]
```

Equivalently, the $`n`$-th convergent $`p_n / q_n`$ is given by the $`2 \times 2`$ Möbius matrix product:

```math
M(n) = \begin{pmatrix} 0 & b_n \\ 1 & a_n \end{pmatrix}, \qquad \prod_{k=1}^{n} M(k) = \begin{pmatrix} p_{n-1} & p_n \\ q_{n-1} & q_n \end{pmatrix}
```

A **Meet-in-the-Middle (MITM)** search hashes rational Möbius transforms $`(A c + B)/(C c + D)`$ of the target constant $`c`$ (LHS) against high-precision evaluations of candidate polynomial continued fractions $`(a(n), b(n))`$ (RHS), flagging numerical collisions verified to higher depth as conjectures.

## Faithfulness Boundary

Exact implementation of the $`2 \times 2`$ Möbius/CMF recurrence evaluator and the Meet-in-the-Middle LHS/RHS hash-matching conjecture discovery algorithm. Like the real Ramanujan Machine, discovered identities are **high-precision numerical conjectures** (verified to finite depth) rather than formal proofs.

## Executable Witness

`machine.py` runs:
1. **Live MITM conjecture discovery** over integer-coefficient polynomial continued fractions against target $`c = \pi`$ and $`c = e`$, automatically rediscovering **Lambert's continued fraction for $`4/\pi`$** ($`a_0 = 1, a_n = 2n+1, b_n = n^2`$, giving $`4/\pi = 1 + \frac{1^2}{3 + \frac{2^2}{5 + \dots}}`$) and **Euler's continued fraction for $`e`$** to $`\gt 25`$ digits!
2. **Apéry's $`\zeta(3)`$ matrix recurrence** evaluated via $`2 \times 2`$ matrix products, converging to $`\zeta(3) = 1.202056903159594\dots`$ to $`\gt 12`$ decimal digits in 15 steps.

## References

- G. Raayoni et al., *Generating Conjectures on Fundamental Constants with the Ramanujan Machine*, Nature 590 (2021), 67–73 (arXiv:1907.00205).
- S. Elimelech et al., *Algorithmic Discovery of Formulas for Mathematical Constants via Conservative Matrix Fields* (2024).
