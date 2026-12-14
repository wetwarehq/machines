# Ramanujan Machine — Manifest

An algorithmic conjecture factory that hunts for surprising infinite continued-fraction formulas for fundamental constants like $`\pi`$, $`e`$, and $`\zeta(3)`$ by colliding tiny rational transforms of the constant against fast-evaluated fraction recipes.

## First Principles (25%)

Srinivasa Ramanujan famously wrote down hundreds of astonishing formulas for $`\pi`$ and $`1/\pi`$ with no proofs attached — leaving later mathematicians decades of work to verify them. Why was guessing such identities so hard for computers?

A brute-force search over *both* sides of an identity $`\frac{A c + B}{C c + D} = \text{PCF}(a(n), b(n))`$ multiplies the size of the left-hand side ($`L`$) by the size of the right-hand side ($`R`$), costing $`O(L \cdot R)`$ comparisons. The Ramanujan Machine (Raayoni et al., 2019) breaks that barrier with two structural ideas:
1. **Parametric compactness:** Instead of arbitrary expressions, search **Polynomial Continued Fractions (PCFs)** — infinite ladders whose rungs $`a_n, b_n \in \mathbb{Z}[n]`$ are tiny low-degree integer polynomials (or their multi-dimensional generalization, **Conservative Matrix Fields**).
2. **Meet-in-the-Middle (MITM) hashing:** Pre-hash all candidate left-hand Möbius transforms $`\frac{A c + B}{C c + D}`$ rounded to $`d`$ digits in a hash table ($`O(L)`$), then stream candidate PCFs on the right and look up collisions in $`O(1)`$ ($`O(L + R)`$ total!). Any collision is re-evaluated to 30+ digits to kill coincidences and surface genuine conjectures.

## Brute Fact (25%)

- **Primitives:** target constant $`c \in \mathbb{R}`$, Möbius LHS table $`\frac{A c + B}{C c + D}`$, candidate polynomial sequences $`(a(n), b(n))`$, exact $`2 \times 2`$ Möbius matrix recurrence `M(n) = [[0, b_n], [1, a_n]]` (shown below) yielding convergents $`p_n / q_n`$, and a two-stage hash-then-deep-verify MITM loop.
- **Concrete run (`machine.py` — live MITM discovery):**
  1. **Lambert's continued fraction for $`4/\pi`$:** live MITM search over integer-polynomial PCFs against $`\pi`$ automatically rediscovers $`a_0 = 1, a_n = 2n+1, b_n = n^2`$ ($`4/\pi = 1 + \frac{1^2}{3 + \frac{2^2}{5 + \dots}}`$) verified to **$`\gt 25`$ digits**.
  2. **Euler's continued fraction for $`e`$:** live MITM against $`e`$ rediscovers Euler's formula verified to **$`\gt 20`$ digits**.
  3. **Apéry's $`\zeta(3)`$ matrix recurrence:** 15 steps of the $`2 \times 2`$ matrix product converge to $`6/\zeta(3)`$ with error **$`\lt 10^{-20}`$** (in `selftest()`, $`\sim 5 \times 10^{-32}`$!).
- **Hard boundary:** Every hit is a **high-precision numerical conjecture, not a formal proof**. Two distinct numbers can agree to 5 hash digits by accident (filtered out by deep verification) — and even 50-digit agreement requires a human or automated prover to establish convergence for all $`n \to \infty`$.

## Abstraction (50%)

**Core lens — Continued Fractions as Matrix Dynamics, Discovery as Hash Collision:** A continued fraction looks like a tangled nested tower, but its true abstraction is a **linear $`2 \times 2`$ matrix product**:

```math
\prod_{k=1}^{n} \begin{pmatrix} 0 & b_k \\ 1 & a_k \end{pmatrix} = \begin{pmatrix} p_{n-1} & p_n \\ q_{n-1} & q_n \end{pmatrix}
```

That single shift of perspective unlocks three powerful consequences:
1. **Why PCFs prove irrationality:** If $`p_n / q_n \to c`$ faster than the growth of the denominator $`q_n`$ allows for any rational number (measured by the irrationality measure $`\delta`$), the formula doesn't just compute $`c`$ — it **proves $`c`$ is irrational**! That is literally how Apéry stunned mathematics in 1978 by proving $`\zeta(3)`$ is irrational, and why the Ramanujan Machine searches for fast-converging PCFs for Catalan's constant $`G`$ and $`\zeta(5)`$.
2. **Generalization to Conservative Matrix Fields (CMFs):** Instead of a 1D path of $`2 \times 2`$ matrices, walk on a 2D/3D grid of commuting matrices ($`M_x(x,y) M_y(x+1,y) = M_y(x,y) M_x(x,y+1)`$). Every path to infinity converges to the *same* constant — unifying dozens of seemingly unrelated formulas for $`\pi`$ or $`\zeta(3)`$ as different trajectories through one master object!
3. **Why MITM beats brute force:** Hashing turns an $`O(L \cdot R)`$ quadratic search into $`O(L + R)`$ linear search — turning a billion-pair search into milliseconds.

- **Counterexample (what is *not* the Ramanujan Machine):** `pslq-machine` finds *linear* integer relations among *already-known* basis constants ($`\sum m_i x_i = 0`$); the Ramanujan Machine searches *nonlinear* infinite dynamical recurrences (`PCF` / `CMF`) without needing pre-guessed basis series. Likewise, symbolic integration in Mathematica derives formulas top-down from known calculus rules rather than discovering them bottom-up from numerical collisions.
- **What you can predict:** If a candidate PCF's consecutive convergents $`p_n/q_n`$ stop gaining digits as depth increases from 20 to 40, the 5-digit hash hit was a false coincidence; if digits grow linearly or faster with $`n`$, you've likely hit a real identity — and if the error shrinks faster than $`1/q_n^2`$, you may have an irrationality proof candidate.

## Feynman Check

- **Without jargon:** Build a phonebook of simple fractions of $`\pi`$, run thousands of tiny infinite-fraction recipes, and flag any recipe whose digits collide with the phonebook — then check 30 more digits to be sure.
- **Example vs. counterexample:** Colliding Lambert's $`a_n=2n+1, b_n=n^2`$ against $`4/\pi`$ via MITM hashing (Ramanujan Machine) vs. finding integer weights between five pre-chosen series (PSLQ).
- **What breaks it:** Numerical collisions are conjectures, never proofs — slowly converging fractions miss short depth cutoffs, and shallow hash thresholds drown in coincidences.
