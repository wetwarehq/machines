# PSLQ Integer-Relation Machine

- **Slug:** `pslq-machine`
- **Year:** 1992
- **Authors:** Helaman R. P. Ferguson, David H. Bailey
- **Category:** `discovery`
- **Formalization Tier:** `executable`
- **Computability Power:** Polynomial-time exact integer-relation detection (with certified exclusion lower bounds when no short relation exists).

## Formal Definition

Given a real vector $`x = (x_1, \dots, x_n) \in \mathbb{R}^n \setminus \{0\}`$ evaluated to high working precision, an **integer relation** is a non-zero integer vector $`m \in \mathbb{Z}^n \setminus \{0\}`$ such that:

```math
m \cdot x = \sum_{i=1}^{n} m_i x_i = 0
```

The **PSLQ** (Partial Sum of Squares + LQ Decomposition) machine maintains a unimodular integer matrix $`A \in \text{GL}_n(\mathbb{Z})`$ (with inverse $`B = A^{-1}`$), a transformed target vector $`y = A^{-\top} x`$, and a lower-trapezoidal matrix $`H \in \mathbb{R}^{n \times (n-1)}`$ initialized from the partial norms $`s_k = \sqrt{\sum_{j=k}^n x_j^2}`$. Each iteration performs:
1. Pivot selection: $`m = \arg\max_{1 \le i \le n-1} \gamma^i |H_{i,i}|`$ with $`\gamma \gt 2/\sqrt{3}`$;
2. Adjacent row swap $`(m, m+1)`$ in $`y, H, A, B`$;
3. Givens rotation restoring $`H`$ to lower-trapezoidal form;
4. Full Hermite reduction of $`H`$ (updating $`A, B, y`$).

Whenever $`|y_j| \lt \epsilon`$, the $`j`$-th column of $`B`$ yields the integer relation $`m`$.

## Faithfulness Boundary

Exact implementation of Ferguson & Bailey's PSLQ algorithm in arbitrary-precision `decimal.Decimal` arithmetic. Relation detection is exact up to the chosen working precision and maximum relation norm bound.

## Executable Witness

`machine.py` runs live PSLQ discovery (with no hardcoded answer) to:
1. Recover the exact minimal polynomial of $`\alpha = \sqrt{2} + \sqrt{3}`$: $`1 - 10\alpha^2 + \alpha^4 = 0`$ (`[1, 0, -10, 0, 1]`).
2. **Rediscover the Bailey–Borwein–Plouffe (BBP) formula for $`\pi`$** directly from high-precision evaluations of $`\pi`$ and $`S_j = \sum_{k=0}^\infty \frac{1}{16^k (8k+j)}`$ for $`j \in \{1, 4, 5, 6\}`$, outputting `[-1, 4, -2, -1, -1]` (i.e. $`\pi = 4 S_1 - 2 S_4 - S_5 - S_6`$)!

## References

- H. R. P. Ferguson & D. H. Bailey, *A Polynomial Time, Numerically Stable Integer Relation Algorithm*, RNR Technical Report RNR-91-032 (1992).
- D. H. Bailey, P. Borwein & S. Plouffe, *On the Rapid Computation of Various Polylogarithmic Constants*, Math. Comp. 66 (1997), 903–913.
