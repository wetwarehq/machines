# Blum–Shub–Smale (BSS) Machine — Manifest

A Turing machine whose tape cells hold **exact infinite-precision real numbers** instead of bits, and whose single clock tick can multiply two reals or test whether a real number is exactly zero.

## First Principles (25%)

Classical computability (Turing, 1936) assumes everything is encoded as finite strings of discrete bits, where adding two $`n`$-bit numbers takes $`O(n)`$ steps and an irrational number like $`\sqrt{2}`$ or $`\pi`$ can never be stored whole — only approximated.

Numerical analysts, physicists, and geometers think differently: they write algorithms like Newton's method ($`x \leftarrow \frac{1}{2}(x + 2/x)`$) or Gaussian elimination treating each real number $`x \in \mathbb{R}`$ as an **atomic unit** with unit-cost arithmetic. Blum, Shub, and Smale asked: *what does computability and complexity look like if the native substrate is an ordered ring or field $`R`$ (especially $`\mathbb{R}`$ or $`\mathbb{C}`$) rather than $`\{0, 1\}^*`$?*

## Brute Fact (25%)

- **Primitives:** registers $`x \in R^\infty`$ wired into a finite directed flowchart of four node types: **Input**, **Compute** ($`x \leftarrow p(x)/q(x)`$, an exact rational function in 1 step), **Branch** (exact test $`h(x) \ge 0`$ over $`\mathbb{R}`$, or $`h(x) = 0`$ over $`\mathbb{C}`$), and **Output**.
- **Concrete run (`machine.py` over computable $`\mathbb{Q}`$ via `Fraction`):**
  - **Newton $`\sqrt{2}`$ machine:** iterates $`x \leftarrow \frac{1}{2}(x + 2/x)`$ until $`(x^2 - 2)^2 \le 10^{-16}`$, halting on exact rational `665857/470832` ($`\approx 1.4142135624`$, error $`\lt 10^{-11}`$).
  - **Bounded Mandelbrot machine over $`\mathbb{Q}[i]`$:** iterates $`(u, v) \mapsto (u^2 - v^2 + c_r, 2uv + c_i)`$ and branches on $`u^2 + v^2 \gt 4`$, classifying $`c = -1`$ as inside (period-2) and $`c = 1`$ as escaping.
- **Hard boundary (`bounded` tier):** Over $`\mathbb{Q}`$, exact arithmetic and zero-tests run faithfully. Over arbitrary Cauchy reals $`\mathbb{R}`$, testing $`x = 0`$ is **uncomputable** on a digital computer (no finite prefix of `0.000000...` proves a non-zero digit won't appear at position $`10^{100}`$). Calling `test_arbitrary_real_zero_equality` raises `NonExecutableBoundaryError`.

## Abstraction (50%)

**Core lens — Computation as Semialgebraic Geometry:** Every execution path of depth $`t`$ through a BSS machine applies a composition of rational maps and checks a finite list of polynomial inequalities $`h_i(x) \ge 0`$. Therefore, the set of inputs accepted along any single halting path is a **semialgebraic set** (a slice of $`\mathbb{R}^n`$ cut out by smooth polynomial boundaries), and the total halting set is a countable union of semialgebraic sets.

- **Geometric obstructions replace diagonalization:** This geometric lens immediately proves **the Mandelbrot set is undecidable in the BSS model**. Why? A BSS halting set has integer Hausdorff dimension (countable union of semialgebraic pieces), whereas the Mandelbrot boundary has fractional Hausdorff dimension $`2`$ and infinite topological complexity — no finite-degree polynomial branches can cut it out!
- **Algebraic complexity ($`\text{P}_\mathbb{R}`$ vs. $`\text{NP}_\mathbb{R}`$):**
  - The real analogue of `3-SAT` is **`4-FEAS`**: given a degree-4 real polynomial $`f(x_1, \dots, x_n)`$, does it have a real root? That problem is $`\text{NP}_\mathbb{R}`$-complete.
  - Because unit-cost arithmetic hides bit-length growth, repeated squaring ($`x \leftarrow x^2`$) builds numbers with $`2^t`$ bits in $`t`$ steps — power a classical Turing machine cannot match in polynomial time.
- **Counterexample (what is *not* a BSS machine):** IEEE-754 floating-point code on a GPU. Floats round every operation to 53 bits of precision and never perform exact zero-tests on arbitrary reals; two algebraically equal expressions can differ by $`10^{-16}`$ and take the wrong branch.
- **What you can predict:** Whenever a continuous set has fractal boundary (like Julia or Mandelbrot sets), a BSS machine cannot decide membership — even with infinite real precision and unit-time arithmetic.

## Feynman Check

- **Without jargon:** A flowchart computer whose memory cells hold exact real numbers and whose `if` statements can tell whether a real number is genuinely zero in one tick.
- **Example vs. counterexample:** Exact rational Newton step on $`\mathbb{Q}`$ (executable fragment) vs. deciding whether an arbitrary real stream equals $`0.000\dots`$ forever (uncomputable boundary).
- **What breaks it:** Over $`\mathbb{R}`$, the exact zero-test $`h(x) = 0`$ is a discontinuous cliff that physical finite-precision hardware can never implement.
