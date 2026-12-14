# AI Feynman Symbolic Discovery Machine

- **Slug:** `ai-feynman`
- **Year:** 2020
- **Authors:** Silviu-Marian Udrescu, Max Tegmark
- **Category:** `discovery`
- **Formalization Tier:** `executable`
- **Computability Power:** Physics-inspired symbolic regression engine combining dimensional analysis, separability/symmetry detection, and polynomial fitting.

## Formal Definition

AI Feynman is a recursive equation-simplification pipeline operating on empirical datasets $`(X, y)`$ paired with physical unit exponent vectors $`U \in \mathbb{Q}^{d \times (m+1)}`$:

```math
M = \langle \text{DimensionalReduce}, \text{SeparabilityDetector}, \text{SymmetryDetector}, \text{ExactFit} \rangle
```

1. **Dimensional Analysis (Buckingham $`\Pi`$ Theorem):** Solves $`U_{\text{in}} \alpha = u_y`$ over $`\mathbb{Q}`$ to factor out a unique dimensional monomial $`\prod_i x_i^{\alpha_i}`$ and reduce the remaining problem to dimensionless $`\Pi`$-groups lying in $`\ker(U_{\text{in}})`$.
2. **Multiplicative / Additive Separability:** Tests whether $`f(x_A, x_B) = g(x_A) \cdot h(x_B)`$ (via $`\log |f|`$ cross-difference vanishing) or $`f(x_A, x_B) = g(x_A) + h(x_B)`$, splitting a multivariate discovery problem into smaller subproblems.
3. **Exact Polynomial / Power-Law Identification:** Solves the reduced subproblems and reassembles the exact symbolic formula.

## Faithfulness Boundary

Exact rational Buckingham $`\Pi`$ dimensional reduction (via `fractions.Fraction` Gaussian elimination) plus exact multiplicative/additive separability testing and power-law regression on noise-free or low-noise numerical tables. Does not include the auxiliary neural-network interpolator used for noisy high-dimensional datasets in the full paper.

## Executable Witness

`machine.py` feeds raw numerical tables + SI unit matrices `[M, L, T]` into AI Feynman and autonomously rediscovers:
1. **Kinetic Energy** $`K = \frac{1}{2} m v^2`$ directly via Buckingham $`\Pi`$ dimensional reduction (unique scaling $`m^1 v^2`$, dimensionless constant $`0.5`$).
2. **Newton's Law of Universal Gravitation** $`F = G m_1 m_2 r^{-2}`$ via multiplicative separability + log-linear exponent recovery!

## References

- S.-M. Udrescu & M. Tegmark, *AI Feynman: A Physics-Inspired Method for Symbolic Regression*, Science Advances 6(16) (2020), eaay2631.
