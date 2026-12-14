# Turing Machine — Manifest

A tiny clerk with a finite cheat-sheet of rules, a pencil, an eraser, and an endless paper strip divided into squares: at each tick, the clerk reads one square, writes a symbol, steps left or right, and switches mental state — yet this toy clerk defines the exact boundary of what any algorithm can ever compute.

## First Principles (25%)

In 1936 Alan Turing set out to solve Hilbert's *Entscheidungsproblem* ("is there an algorithm to decide any math statement?"). To prove *no* algorithm exists, you first have to define mathematically what **"an algorithm"** even is.

Turing didn't start from electronics; he started by watching a **human mathematician computing with pencil and paper** and stripping away every irrelevant detail:
- **2D paper $`\to`$ 1D infinite tape** of discrete squares holding symbols from a finite alphabet $`\Gamma`$ (with blank `b`).
- **Human eye $`\to`$ finite local window** (reading 1 square at a time — looking at 10 squares just packs into finitely many states).
- **Human mind $`\to`$ finite set of states $`Q`$** (a human can only distinguish finitely many mental configurations before writing notes down).
- **Mechanical rule $`\to`$ partial lookup table $`\delta`$:** given `(current state, symbol under head)`, output `(next state, symbol to write, move Left/Stay/Right)`.

Nothing simpler can store unbounded scratch work; nothing more elaborate (multiple tapes, RAM, GPUs, C++) computes a single extra function.

## Brute Fact (25%)

- **Primitives:** 7-tuple $`\langle Q, \Sigma, \Gamma, b, \delta, q_0, F \rangle`$; configuration is `(state, sparse tape, head_pos)`. Halts when `state in F` or `delta(state, symbol)` is undefined.
- **Concrete run (`machine.py`):**
  1. **Lin & Rado's 3-state Busy Beaver shift champion $`S(3)`$:** starting from an all-blank tape with just **3 states** and `{0, 1}`, halts after exactly **21 steps** leaving **5 ones** on the tape — the longest possible halting run for any 3-state binary TM!
  2. **Lin & Rado's 3-state ones champion $`\Sigma(3)`$:** halts after **14 steps** leaving **6 ones** — the maximum possible output for 3 states.
  3. **Unary addition:** given `11101111` ($`3 + 4`$), overwrites the separator and trims one edge to halt with `7` ones.
- **Hard boundary:** Exact up to host RAM and an explicit `max_steps` cap — which is *mathematically unavoidable* because deciding whether an arbitrary Turing machine halts is **undecidable**.

## Abstraction (50%)

**Core lens — Universality + Diagonalization Define the Exact Frontier of Effective Computation:** The Turing machine gave computer science its two founding abstractions:

1. **The Universal Machine ($`U`$):** Because a machine's transition table $`\delta`$ is just a finite string of symbols, you can write the description $`\langle M \rangle`$ of *any* Turing machine onto the tape of one fixed **Universal Turing Machine $`U`$**, followed by input $`x`$, and $`U`$ simulates $`M(x)`$ step for step. **Hardware became software** — one machine replaces infinitely many special-purpose machines.
2. **The Halting Barrier (Diagonalization):** Once machines can take machine descriptions as input, ask: *can a Turing machine $`H(\langle M \rangle, x)`$ always decide whether $`M(x)`$ halts?* If $`H`$ existed, build a rebel machine $`D(\langle M \rangle)`$ that runs $`H(\langle M \rangle, \langle M \rangle)`$ and does the **exact opposite** (loops forever if $`H`$ says "halts," halts if $`H`$ says "loops"). Feed $`D`$ its own description $`\langle D \rangle`$:
   - If $`D(\langle D \rangle)`$ halts $`\implies H`$ said "loops" $`\implies`$ contradiction.
   - If $`D(\langle D \rangle)`$ loops $`\implies H`$ said "halts" $`\implies`$ contradiction.
   Therefore **no halting decider $`H`$ can exist**, and Busy Beaver functions $`S(n), \Sigma(n)`$ grow faster than *every* computable function!

- **Why the Church–Turing Thesis holds across wildly different models:** $`\lambda`$-calculus, SKI combinators, Minsky 2-counter machines, von Neumann CPUs, and Quantum Turing Machines all compute the **exact same class of functions** ($`\text{RE}`$ / partial recursive functions). That convergence across completely unrelated formalisms is the strongest evidence that Turing captured a real law of logic, not an artifact of paper tape.
- **Counterexample (what is *not* a Turing machine):** A **finite-state automaton (DFA / regex)** has no writable tape — it cannot even check whether a string of $`n`$ `(` is matched by $`n`$ `)` once $`n`$ exceeds its state count. Conversely, an **Infinite-Time Turing Machine** (`infinite-time-turing-machine`) transcends the Turing barrier by adding transfinite $`\limsup`$ steps.
- **What you can predict:** Any programming language or physical automaton that can simulate a finite state machine plus read/write unbounded addressable storage is Turing-complete — which immediately means static analyzers can **never** perfectly predict whether arbitrary programs in that language will hang, crash, or leak.

## Feynman Check

- **Without jargon:** A clerk with a tiny rulebook moving one square at a time along an endless strip of paper, reading and rewriting symbols — simple enough to define in one paragraph, yet able to run every possible algorithm.
- **Example vs. counterexample:** 3-state Busy Beaver running 21 steps from blank tape (Turing machine) vs. a regex matcher with fixed finite states and no scratchpad (DFA — cannot even count arbitrary balanced parentheses).
- **What breaks it:** No Turing machine can decide in general whether another Turing machine halts (and bounding the tape to fixed length $`L`$ drops it down to a finite-state machine / LBA).
