# Quantum Turing Machine — Manifest

A Turing machine whose configurations carry **signed complex amplitudes instead of plain probabilities**, so different execution paths leading to the same state can either reinforce each other or cancel each other completely out.

## First Principles (25%)

A deterministic Turing machine is in one configuration $`c = (q, T, h)`$ at a time. A probabilistic Turing machine holds a nonnegative probability $`p_c \ge 0`$ on each configuration ($`\sum p_c = 1`$), so probabilities only ever *add* — an alternative path can never lower the chance of an outcome.

David Deutsch (1985) asked: **what is the universal computer permitted by quantum mechanics?** Replace probabilities $`p_c \ge 0`$ with **complex amplitudes** $`\alpha_c \in \mathbb{C}`$ whose squared lengths sum to 1 ($`\sum |\alpha_c|^2 = 1`$). Every single step must apply a **unitary** linear operator $`U`$ ($`U^\dagger U = I`$) — meaning the evolution is strictly reversible and preserves total length. Because amplitudes can be positive, negative, or complex, two paths reaching the same wrong answer with $`+\frac{1}{2}`$ and $`-\frac{1}{2}`$ **destructively interfere to `0`**, concentrating probability onto the right answer!

## Brute Fact (25%)

- **Primitives:** classical configurations $`\mathcal{C} = Q \times \Gamma^{\mathbb{Z}} \times \mathbb{Z}`$ as basis vectors of a Hilbert space $`\mathcal{H}`$, a complex transition amplitude table $`\delta \to \mathbb{C}`$ whose global step matrix $`U`$ satisfies $`U^\dagger U = I`$, and Born measurement $`P(c) = |\alpha_c|^2`$.
- **Concrete run (`machine.py`):**
  1. **Unitarity check:** explicitly verifies $`U^\dagger U = I`$ on both the 1D Hadamard coin-walk QTM step and Deutsch's oracle operator.
  2. **Deutsch's 1-query oracle separation:** distinguishes constant Boolean functions ($`f(0)=f(1)`$) from balanced functions ($`f(0) \ne f(1)`$) in **1 single query** with exact Born probability `1.000000` across all 4 functions (any deterministic classical machine needs 2 queries).
  3. **5-step 1D Hadamard quantum walk:** preserves unit norm $`\sum |\alpha|^2 = 1`$ to $`\lt 10^{-9}`$ while producing a skewed interference distribution (`p_right > p_left`) — totally unlike a symmetric classical random walk!
- **Hard boundary:** A QTM computes the **exact same set of computable functions** as a classical Turing machine (it cannot solve the Halting Problem; every QTM can be simulated classically in $`O(|\mathcal{C}|)`$ amplitudes, exponential in qubits/tape size). Its advantage is *complexity* (`BQP` vs. `P`/`BPP`), not hypercomputation.

## Abstraction (50%)

**Core lens — Computation as Wave Interference in Configuration Space:** Never think of a quantum computer as "trying all answers in parallel and picking the right one." If you simply compute $`f(x)`$ in superposition and measure, you just get one random input $`x`$ — no better than flipping a classical coin!

A QTM gains power **only when you choreograph global interference** so wrong paths cancel and right paths reinforce:
- **How Deutsch's 1-query miracle actually works:** Preparing the answer qubit in $`\frac{|0\rangle - |1\rangle}{\sqrt{2}}`$ turns a query to $`f(x)`$ into a **phase kickback** $`(-1)^{f(x)}`$ on $`|x\rangle`$. Putting $`x`$ into $`\frac{|0\rangle + |1\rangle}{\sqrt{2}}`$ produces:

  ```math
  \frac{(-1)^{f(0)}|0\rangle + (-1)^{f(1)}|1\rangle}{\sqrt{2}}
  ```

  A final Hadamard interferes the two phases: if $`f(0) = f(1)`$, the $`|1\rangle`$ amplitudes cancel to `0`; if $`f(0) \ne f(1)`$, the $`|0\rangle`$ amplitudes cancel to `0`. You never learned $`f(0)`$ or $`f(1)`$ separately — you extracted their *global relational property* ($`f(0) \oplus f(1)`$) via cancellation!
- **Why unitarity ($`U^\dagger U = I`$) is the structural linchpin:** Bernstein & Vazirani (1997) proved that local QTM transition rules induce a valid global unitary iff columns have unit norm and distinct columns are orthogonal. Unitarity forces every quantum computation to be **information-preserving (reversible)** until final measurement, and ensures polynomial-time QTMs are equivalent to polynomial-size **quantum circuits (`BQP`)**.
- **Counterexample (what is *not* a QTM):** A classical Monte Carlo simulator sampling paths with positive probabilities (`BPP`). Because probabilities are $`\ge 0`$, two paths to the same state can never subtract to zero — so a classical random walk spreads as $`\sqrt{t}`$ symmetrically, while a Hadamard quantum walk spreads ballistically as $`t`$ with sharp interference peaks.
- **What you can predict:** Quantum speedups appear where the problem has exploitable **global symmetry or periodicity** (Fourier transform / Shor's factoring, phase estimation, amplitude amplification / Grover's $`\sqrt{N}`$); for unstructured search without global structure, Bennett–Bernstein–Brassard–Vazirani proved no QTM can beat $`\Omega(\sqrt{N})`$.

## Feynman Check

- **Without jargon:** A computer whose branches carry signed waves instead of plain odds, so you engineer wrong answers to cancel out like noise-canceling headphones and leave the right answer loud.
- **Example vs. counterexample:** Deutsch's 1-query constant-vs-balanced test via phase cancellation (QTM) vs. "checking all inputs in parallel and measuring one at random" (useless classical coin flip).
- **What breaks it:** Measuring mid-way (decoherence) destroys phase cancellation and collapses the QTM back to a classical probabilistic machine; it also cannot solve uncomputable problems like Halting.
