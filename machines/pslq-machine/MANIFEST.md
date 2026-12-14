# PSLQ Integer-Relation Machine — Manifest

Feed this machine a list of high-precision decimal numbers and it hunts down exact small whole-number weights that make them cancel to zero — turning raw decimal digits into closed-form mathematical formulas.

## First Principles (25%)

Suppose you compute a mysterious physical integral or series to 50 decimal digits and suspect it is a simple rational combination of known constants like $`\pi^2`$, $`\ln 2`$, and $`\zeta(3)`$ — or that a number $`\alpha`$ satisfies a small polynomial $`m_0 + m_1 \alpha + \dots + m_d \alpha^d = 0`$. Testing every integer tuple $`(m_1, \dots, m_n)`$ by brute force explodes as $`(2M)^n`$.

What is an integer relation $`m \cdot x = 0`$ geometrically? It is a **short nonzero vector in the integer lattice $`\mathbb{Z}^n`$ that is orthogonal to $`x`$**. Helaman Ferguson & David Bailey (1992) built **PSLQ** (Partial Sum of Squares + LQ decomposition) to shrink the projection of a unimodular integer basis $`A \in \text{GL}_n(\mathbb{Z})`$ onto the hyperplane $`x^\perp`$ step by step (via adjacent row swaps, Givens rotations, and Hermite integer reduction) until one basis vector collapses cleanly onto $`x^\perp`$ — handing you the exact integer vector $`m`$ in polynomial time!

## Brute Fact (25%)

- **Primitives:** a high-precision real vector $`x \in \mathbb{R}^n`$ (`decimal.Decimal`), unimodular integer basis matrices $`A`$ and $`B = A^{-1}`$, transformed target $`y = A^{-\top} x`$, and lower-trapezoidal matrix $`H \in \mathbb{R}^{n \times (n-1)}`$ tracking projections onto $`x^\perp`$. Each iteration picks pivot $`m = \arg\max_i \gamma^i |H_{i,i}|`$, swaps rows $`(m, m+1)`$, restores lower-trapezoidal form with a Givens rotation, and Hermite-reduces $`H`$.
- **Concrete run (`machine.py` — live discovery at 55-digit precision, zero hardcoded answers):**
  1. **Algebraic minimal polynomial:** fed $`[1, \alpha, \alpha^2, \alpha^3, \alpha^4]`$ for $`\alpha = \sqrt{2} + \sqrt{3}`$, PSLQ outputs `[1, 0, -10, 0, 1]`, recovering $`1 - 10\alpha^2 + \alpha^4 = 0`$.
  2. **Rediscovering the BBP formula for $`\pi`$:** fed $`\pi`$ alongside the four series $`S_j = \sum_{k=0}^\infty \frac{1}{16^k(8k+j)}`$ ($`j \in \{1, 4, 5, 6\}`$), PSLQ outputs `[1, -4, 2, 1, 1]`, proving numerically that:

     ```math
     \pi = 4 S_1 - 2 S_4 - S_5 - S_6 = \sum_{k=0}^{\infty} \frac{1}{16^k}\!\left(\frac{4}{8k+1} - \frac{2}{8k+4} - \frac{1}{8k+5} - \frac{1}{8k+6}\right)
     ```

- **Hard boundary:** Needs working precision comfortably exceeding the bit-size of the hidden integers (rule of thumb: if $`n`$ numbers hide $`d`$-digit integers, you need $`\gt n \cdot d`$ digits of precision). Too few digits produces fake "spurious" integer relations that vanish when you add 10 more digits.

## Abstraction (50%)

**Core lens — Experimental Mathematics as Orthogonal Lattice Reduction:** PSLQ transforms "guessing a mathematical identity" from an art into a **numerical linear-algebra algorithm** with a built-in **falsification certificate**:

- **Not just discovery — certified non-existence:** Even when PSLQ finds *no* relation before precision runs out, the diagonal of $`H`$ yields an exact mathematical lower bound $`1 / \max_i |H_{i,i}|`$ proving that **no integer relation with Euclidean norm smaller than $`M`$ exists**. You don't just fail to find a formula; you prove no short formula exists in your basis!
- **Why the BBP discovery shook computer science:** Before Bailey, Borwein & Plouffe ran PSLQ in 1995, mathematicians assumed computing the billionth digit of $`\pi`$ required computing all previous digits first. PSLQ spotted the base-16 relation `[1, -4, 2, 1, 1]`, unlocking **spigot extraction of arbitrary hexadecimal digits of $`\pi`$** without knowing earlier digits.
- **How PSLQ relates to LLL:** Both are polynomial-time lattice basis reduction engines. LLL reduces a scaled Euclidean lattice directly (sensitive to scaling parameter Choice $`C`$); PSLQ decouples geometry from scaling via the partial-norm LQ decomposition $`H`$, giving superior numerical stability and direct certified norm lower bounds.
- **Counterexample (what is *not* PSLQ):** Least-squares regression (`np.linalg.lstsq`) on floating-point constants. Least squares returns messy floats like `3.9999998 S_1 - 2.0000003 S_4` and can always fit $`n`$ floats to $`0`$ using arbitrary real weights; PSLQ restricts weights strictly to **exact small integers** $`m \in \mathbb{Z}^n`$, where accidental cancellation to 30+ digits is astronomically unlikely ($`\sim 10^{-30}`$).
- **What you can predict:** If PSLQ returns a small integer relation at 30 digits and the residual drops to $`10^{-60}`$ when you re-evaluate $`m \cdot x`$ at 65 digits, you almost certainly have a real theorem waiting to be proved; if the residual freezes around $`10^{-30}`$, it was a precision artifact.

## Feynman Check

- **Without jargon:** Give the machine a handful of 50-digit numbers and it rotates an integer grid until it finds tiny whole numbers that make the inputs cancel to zero — or proves no small whole-number formula exists.
- **Example vs. counterexample:** Rediscovering $`\pi = 4S_1 - 2S_4 - S_5 - S_6`$ from 55-digit decimals (PSLQ) vs. fitting floating-point weights to 6-digit numbers (spurious noise).
- **What breaks it:** Insufficient decimal precision generates bogus integer cancellations, and missing even *one* required constant from your input list $`x`$ makes the true relation invisible.
