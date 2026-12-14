# Minsky Two-Counter Machine — Manifest

A universal computer stripped down to **two buckets of pebbles** and two instructions — add one pebble, or remove one pebble and jump if the bucket is empty — yet still powerful enough to simulate every computer program ever written.

## First Principles (25%)

How little hardware do you actually need to be Turing-complete? A Turing machine seems minimal already — an infinite tape of symbols and a moving head — but Marvin Minsky (1961) asked whether you can throw away the tape, the symbols, and the head position altogether and keep only **unbounded non-negative integer counters**.

- **With 1 counter ($`k = 1`$):** You only get a deterministic pushdown-like automaton (cannot simulate arbitrary programs; halting is decidable).
- **With 2 counters ($`k = 2`$):** Universality snaps into place immediately! Why? By the **Fundamental Theorem of Arithmetic**, *one* integer $`c_0 = 2^a \cdot 3^b \cdot 5^c \cdots`$ can store an arbitrary tuple of virtual registers $`(a, b, c, \dots)`$ in its prime exponents, while the **second counter $`c_1`$** acts as scratch space to multiply or divide $`c_0`$ by any fixed prime $`p`$ using only `+1` and `-1`.

## Brute Fact (25%)

- **Primitives:** two non-negative integer registers $`(c_0, c_1) \in \mathbb{N}^2`$, a program counter `pc`, and three instructions:
  - `INC(r, next)`: $`c_r \leftarrow c_r + 1`$; jump to `next`.
  - `DECJZ(r, next_nz, next_z)`: if $`c_r \gt 0`$, decrement $`c_r`$ and jump to `next_nz`; else jump to `next_z`.
  - `HALT`.
- **Concrete run (`machine.py`):**
  - **Pure 2-counter doubler:** transforms `(17, 0) -> (34, 0)` using only `INC` and `DECJZ`.
  - **Gödel prime-exponent step (`scale_three_halves_program`):** multiplies $`c_0`$ by $`3`$ and divides by $`2`$ using $`c_1`$ as scratch, turning $`2^3 \cdot 3^2 = 72`$ into $`2^2 \cdot 3^3 = 108`$ (with `c1 = 0`) — decrementing virtual register $`a`$ by 1 and incrementing virtual register $`b`$ by 1!
- **Hard boundary:** Exact using Python's arbitrary-precision `int`, bounded only by host RAM and `max_steps`. Encoding a tape as $`2^{\text{left}} \cdot 3^{\text{right}}`$ suffers an **exponential slowdown** in step count and number size (moving the head by $`n`$ cells makes $`c_0 \sim 2^{2^n}`$).

## Abstraction (50%)

**Core lens — Unique Prime Factorization as Virtual Memory:** The Minsky 2-counter machine proves that **spatial memory (a tape) and numerical magnitude (one big integer) are computationally interchangeable** — provided you have one extra scratch counter to shuffle pebbles between them.

- **How the 2-counter simulation of *any* $`k`$-counter machine works:**
  1. Pack all $`k`$ virtual counters $`(v_1, \dots, v_k)`$ into one Gödel number $`c_0 = p_1^{v_1} p_2^{v_2} \cdots p_k^{v_k}`$.
  2. To **increment** virtual counter $`j`$: drain $`c_0`$ into $`c_1`$ adding $`p_j`$ pebbles to $`c_1`$ for every 1 removed from $`c_0`$ ($`c_1 \leftarrow p_j \cdot c_0`$), then copy $`c_1`$ back to $`c_0`$.
  3. To **test zero / decrement** virtual counter $`j`$: drain $`c_0`$ in chunks of $`p_j`$ pebbles into $`c_1`$; if $`c_0`$ empties cleanly with remainder $`0`$, $`p_j \mid c_0`$ so virtual counter $`j`$ was nonzero (and is now decremented by 1!). If a remainder $`r \in \{1, \dots, p_j - 1\}`$ appears, restore $`c_0`$ and take the zero branch!
- **Why this matters far beyond toy machines:** Because `INC` + `DECJZ` on 2 counters is so absurdly tiny, Minsky's machine is the **favorite reduction target for proving undecidability in unexpected places**: Petri nets with inhibitor arcs, chemical reaction networks, DNA strand displacement, tile self-assembly, and bizarre programming languages (like `FRACTRAN` and `Brainfuck`). If a system can maintain two unbounded counts and branch on zero, its halting problem is automatically undecidable!
- **Counterexample (what is *not* Turing-complete):** A **vector addition system / standard Petri net** (which has `INC` and `DEC`, *without* a zero-test branch `JZ`). Removing the ability to detect "bucket is empty" drops the system below Turing universality — reachability becomes decidable!
- **What you can predict:** Any biological, chemical, or software protocol that can accumulate two unbounded populations and trigger a reaction *only when one population hits zero* is already Turing-complete — and therefore impossible to verify for termination in general.

## Feynman Check

- **Without jargon:** Two buckets of pebbles can run any computer program by encoding all your data as prime factors of one bucket's pebble count and using the second bucket to multiply and divide.
- **Example vs. counterexample:** Turning `72` ($`2^3 \cdot 3^2`$) into `108` ($`2^2 \cdot 3^3`$) via `+1/-1` and zero-branching (universal) vs. a Petri net with no "is bucket empty?" test (decidable, not universal).
- **What breaks it:** Dropping to 1 counter, bounding the max integer size, or removing the zero-test immediately destroys Turing completeness.
