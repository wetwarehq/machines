# Postselected Quantum Machine (PostBQP) — Manifest

A quantum computer granted one supernatural superpower: at the end of a run, it can **throw away every universe where a chosen flag qubit didn't come out `1`**, forcing probability to renormalize onto an arbitrarily tiny surviving slice.

## First Principles (25%)

An ordinary quantum computer (`BQP`) evolves a state vector $`|\psi\rangle = U|0^n\rangle`$ via reversible unitary rotations and measures the outcome with Born probability $`|\alpha_x|^2`$. Because unitary matrices preserve lengths, you can't easily boost a needle-in-a-haystack amplitude of $`2^{-n/2}`$ up to $`1`$ in polynomial time (that's why `BQP` is not believed to solve `NP`-complete problems).

Scott Aaronson (2005) asked: **what happens if you add one non-unitary operation — conditioning (`postselection`) on a flag qubit $`P`$ landing on `1`, as long as $`P = 1`$ had *any* nonzero probability (even $`2^{-1000}`$)?**

```math
|\psi_{\text{post}}\rangle = \frac{\Pi_{P=1} U |0^n\rangle}{\|\Pi_{P=1} U |0^n\rangle\|}
```

Suddenly you can discard the entire haystack and zoom in on the surviving amplitudes — even if they differ by a single satisfying assignment out of $`2^m`$!

## Brute Fact (25%)

- **Primitives:** a polynomial-time unitary quantum circuit $`U`$, a postselection register $`P`$ (requiring $`\langle\psi|\Pi_{P=1}|\psi\rangle \gt 0`$), projection + renormalization onto $`P = 1`$, and a decision qubit $`O`$ (accept if $`\ge 2/3`$, reject if $`\le 1/3`$).
- **Concrete run (`machine.py`):** Runs **Aaronson's $`\text{PP} \subseteq \text{PostBQP}`$ majority-counting gadget** on $`N = 16`$ inputs ($`m = 4`$ bits) for a Boolean function $`f`$ with $`s`$ satisfying inputs:
  - Razor-thin majority ($`s = 9`$ of $`16`$): $`P(\text{accept} \mid P = 1) \gt 0.95`$.
  - Razor-thin minority ($`s = 7`$ of $`16`$): $`P(\text{accept} \mid P = 1) \lt 0.05`$.
  - Exact tie ($`s = 8`$ of $`16`$): $`P(\text{accept} \mid P = 1) = 0.5000`$ (within $`10^{-9}`$).
- **Hard boundary:** Exact state-vector simulation runs cleanly in `machine.py` for small $`n`$ ($`O(2^n)`$ memory). Physically, postselecting on an exponentially rare outcome ($`2^{-n}`$) requires repeating the experiment $`2^n`$ times in real life — so `PostBQP` is a *theoretical complexity lens*, not a buildable fast computer.

## Abstraction (50%)

**Core lens — Postselection Turns Quantum Interference into an Exponentially Sensitive Balance Scale ($`\text{PostBQP} = \text{PP}`$):**

How does Aaronson's gadget separate $`s = 9`$ from $`s = 7`$ (or $`2^{99} + 1`$ from $`2^{99} - 1`$) with $`\gt 95\%`$ confidence?
1. Query $`f(x)`$ in uniform superposition over all $`2^m`$ inputs and apply a Hadamard to the answer qubit. The $`|0\rangle`$ amplitude is proportional to the **sum** $`(2^m)`$ while the $`|1\rangle`$ amplitude is proportional to the **imbalance** $`(2^m - 2s)`$ — tiny if $`s \approx 2^{m-1}`$, yet its *sign* flips cleanly between majority and minority!
2. Prepare a rotated ancilla qubit and **postselect** on an entangled condition that cancels the huge constant background and magnifies the tiny signed imbalance $`(2s - 2^m)`$ until the surviving state points sharply toward $`|1\rangle`$ for majority ($`s \gt 2^{m-1}`$) and sharply toward $`|0\rangle`$ for minority ($`s \lt 2^{m-1}`$).

- **Why $`\text{PostBQP} = \text{PP}`$ is a landmark theorem:**
  - By **Toda's Theorem**, `PP` (probabilistic polynomial time with unboundedly thin majority threshold) contains **all of NP, coNP, and the entire Polynomial Hierarchy (`PH`)**!
  - Even better, Aaronson used `PostBQP = PP` to give a **two-page quantum proof** that `PP` is closed under intersection (a famous 1991 classical theorem of Beigel–Reingold–Spielman that originally required heavy rational-function machinery).
  - It also underpins **BosonSampling**: if classical computers could efficiently simulate linear-optical photon sampling, then postselecting both sides would collapse the Polynomial Hierarchy!
- **Counterexample (what is *not* `PostBQP`):** **Classical postselection (`PostBPP`)**. Conditioning a classical randomized algorithm on a rare event only gives `BPP_path` (inside the 3rd level of PH), *not* `PP` — because classical probabilities are strictly positive and can never **cancel** a huge background amplitude via negative signs! Interference + postselection together create the leap to `PP`.
- **What you can predict:** Any hypothetical tweak to quantum mechanics that introduces even tiny **nonlinear** evolution (allowing non-unitary rescaling of small branches) immediately mimics postselection and lets you solve `#P` / `PP`-complete problems in polynomial time.

## Feynman Check

- **Without jargon:** A quantum computer that can erase every run where a test qubit fails, letting destructive interference cancel a massive tie and blow up a 1-vote majority into a near-certain answer.
- **Example vs. counterexample:** Separating 9-of-16 from 7-of-16 with $`\gt 95\%`$ confidence via interference + conditioning (`PostBQP = PP`) vs. classical postselection (`PostBPP`, which lacks negative amplitudes to cancel ties).
- **What breaks it:** In physical reality, waiting for an exponentially rare postselection event ($`p \sim 2^{-n}`$) costs $`2^n`$ retries, erasing the speedup.
