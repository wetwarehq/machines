# Infinite-Time Turing Machine (ITTM) — Manifest

A Turing machine that doesn't stop after infinitely many steps: once it finishes step $`0, 1, 2, \dots`$, it wakes up at step $`\omega`$ with its head back at cell `0`, every tape cell set to whether it flashed `1` infinitely often, and keeps computing into transfinite time.

## First Principles (25%)

An ordinary Turing machine only runs for finite steps $`t \in \mathbb{N}`$ — which is why it can never solve the Halting Problem: after a billion steps of a non-halting simulation, you still don't know if it halts on step a billion and one.

Hamkins & Lewis (2000) asked the cleanest possible follow-up: **what is the minimal, canonical rule for continuing a Turing machine past step $`\omega`$ (the first infinite ordinal)?**
- At any **successor step** $`\alpha + 1`$: run the exact same local Turing rule $`\delta`$.
- At any **limit ordinal** $`\lambda`$ (like $`\omega, \omega \cdot 2, \omega^2`$): you must define three things without arbitrary choices:
  1. **Control state:** jump to one fixed limit state $`q_{\text{limit}}`$.
  2. **Head position:** snap back to cell `0`.
  3. **Each tape cell $`i`$:** take the **$`\limsup`$** of its prior bits — `1` if cell $`i`$ was `1` cofinally often (infinitely often right up to $`\lambda`$), `0` otherwise.

With just that three-line limit rule, a machine can watch an entire infinite classical computation finish *before* $`\omega`$, inspect the result at $`\omega`$, and decide the Halting Problem in $`\omega + 1`$ steps!

## Brute Fact (25%)

- **Primitives:** binary tape $`\{0, 1\}^{\mathbb{N}}`$, standard transition rule $`\delta`$, plus distinguished limit state $`q_{\text{limit}}`$ and cellwise $`\limsup`$ limit transition.
- **Concrete run (`machine.py`):**
  - **Exact $`\limsup`$ rule:** a flashing cell `0, 1, 0, 1, ...` has $`\limsup = 1`$; a cell that flips `1` finitely many times then settles to `0` has $`\limsup = 0`$.
  - **Halting-Problem Decider on finite-space sub-TMs:** initializes flag cell `1` to `0`, simulates a sub-TM before $`\omega`$, writes `1` if it halts, and advances cleanly to $`\omega`$ via exact cycle detection — returning `1` for a halting machine and `0` for an infinite-looping machine!
- **Hard boundary (`spec-only` tier):** True transfinite execution is **hypercomputational and physically impossible** on any Turing machine. `machine.py` can only evaluate $`\omega`$-limits for provably eventually periodic finite-space runs; handing it an unbounded non-periodic counter beyond its finite probe raises `NonExecutableBoundaryError`.

## Abstraction (50%)

**Core lens — Turning $`\limsup`$ into an Infinite-Witness Aggregator:** Why does the seemingly modest $`\limsup`$ rule jump far *past* the Halting Problem ($`0'`$) all the way into second-order arithmetic ($`\Pi^1_1`$ and beyond, up to $`\Delta^1_2`$)?

- **Step 1 — Deciding $`0'`$ in $`\omega`$ steps:** Start with cell `1` = `0`. Simulate classical machine $`M`$ on $`x`$. If $`M(x)`$ ever halts at some finite step $`n`$, write `1` to cell `1` and leave it `1`. At step $`\omega`$: cell `1` is `1` iff $`M(x)`$ halted, and `0` iff it ran forever!
- **Step 2 — Deciding ALL of arithmetic ($`\Delta^0_n`$) and $`\Pi^1_1`$:** Because the machine *keeps running* after $`\omega`$ (at $`\omega + 1, \omega + 2, \dots, \omega \cdot 2, \omega^2, \dots`$), it can nest infinite searches inside infinite searches — deciding whether an infinite tree is well-founded ($`\Pi^1_1`$-complete) by pruning leaves over transfinite stages until either the root vanishes or a fixed point stabilizes!
- **The Surprising Limit — ITTMs still have their *own* Halting Problem:** Every ITTM has only countably many states, and if it hasn't halted by the first countable ordinal $`\omega_1`$, a pigeonhole/reflection argument proves it repeats a configuration and loops forever. Worse, its own halting problem is undecidable by any ITTM (same diagonalization proof as Turing 1936, just lifted to ordinals).
- **Counterexample (what is *not* an ITTM):** A Zeno/accelerating machine that runs step $`n`$ in $`2^{-n}`$ seconds *without* a limit-ordinal state rule — it finishes infinitely many steps in 2 seconds, but leaves the state at $`t = 2\text{ s}`$ undefined when a bit oscillates `0, 1, 0, 1, ...` (Thomson's lamp paradox). The ITTM's $`\limsup`$ rule resolves Thomson's lamp unambiguously (`1`).
- **What you can predict:** Because a cell that flashes `1` infinitely often lands on `1` at $`\omega`$, an ITTM can detect "this event happened infinitely often" in one limit jump — whereas detecting "it happened *only finitely* often" simply checks whether the flashing cell settles to `0` at $`\omega`$.

## Feynman Check

- **Without jargon:** A Turing machine that can wait out an entire eternity, wake up at "infinity," snap its head back to zero, check which lights stayed on or kept blinking forever, and keep going.
- **Example vs. counterexample:** Deciding whether a classical program loops forever by checking a flag cell at step $`\omega`$ (ITTM) vs. a Zeno lamp with no rule for what `0,1,0,1,...` becomes at $`t = 2`$ (ill-defined paradox).
- **What breaks it:** Physical reality cannot execute non-periodic transfinite limits, and even an ITTM cannot solve the *ITTM* halting problem.
