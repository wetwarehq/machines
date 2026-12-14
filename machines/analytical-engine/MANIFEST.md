# Babbage's Analytical Engine — Manifest

A room-sized brass-and-steel computer from 1837 that separates its gears into a "warehouse" for numbers, a "factory" for arithmetic, and loops of punched cards that can back up and repeat whenever a subtraction crosses zero.

## First Principles (25%)

Before 1837, calculating machines (including Babbage's own Difference Engine) were fixed-purpose gear trains: they could only run one built-in formula. To compute *any* mathematical table without rebuilding the hardware, three parts must be physically decoupled:
1. **Passive storage** that holds intermediate numbers without computing on them (the **Store**).
2. **A reusable arithmetic engine** that pulls operands, computes $`+, -, \times, \div`$, and sends the result back (the **Mill**).
3. **External control instructions** (Jacquard-loom **punched cards**) that tell the Mill *which* operation to run on *which* columns — plus a mechanical feedback latch (**Run-Up Lever**) that senses when a subtraction flips sign so the card chain can jump backward to loop.

Without that conditional feedback latch, you only have a glorified player piano; with it, mechanical gears achieve universal computation.

## Brute Fact (25%)

- **Primitives:** 1,000 signed **50-digit decimal columns** (`Store[0..999]`), one **Mill**, four card decks (Operation, Variable, Number, Combinatorial), a program counter (`PC`), and a 1-bit `RunUpLever` tripped on sign change / borrow.
- **Concrete run (`machine.py`):**
  - **Run-Up Lever loop:** subtracts `1` from counter $`n = 7`$ while multiplying an accumulator; `BACK_IF_NOT_RUNUP` rewinds the card chain by 2 cards until the counter hits zero, computing $`7! = 5040`$.
  - **Ada Lovelace's Note G (1843):** runs her Bernoulli-number card sequence at exact 50-digit decimal precision, producing $`B_2 = 1/6`$, $`B_4 = -1/30`$, and $`B_6 = 1/42`$ accurate to over **45 decimal digits**.
- **Hard boundary:** It uses a **Harvard split** — punched cards are read-only pasteboard, separate from decimal number wheels in the Store. A program can loop and branch, but it cannot rewrite its own cards mid-run (unlike von Neumann's 1945 stored-program machine).

## Abstraction (50%)

**Core lens — The Mechanical Harvard Architecture:** The Analytical Engine is the first clean separation of **Data, ALU, and Control Flow** in history. Every modern CPU still maps one-to-one onto Babbage's parts:

- `Store` $`\leftrightarrow`$ RAM / Register File
- `Mill` $`\leftrightarrow`$ Arithmetic Logic Unit (ALU)
- `Punched Card Chain` $`\leftrightarrow`$ Instruction ROM / Code Segment
- `Run-Up Lever` $`\leftrightarrow`$ CPU Condition Flag (`SIGN` / `CARRY` bit in `EFLAGS`)
- `Combinatorial Backing Card` $`\leftrightarrow`$ Conditional Branch (`JNZ` / `JGE`)

- **Why Ada Lovelace saw further than numbers:** Because the cards operate on *addresses* ($`V_1, V_2, \dots`$) rather than baked-in meanings, Lovelace realized in Note A that the exact same Mill-and-Card abstraction can manipulate music, logic, or algebra — anything reducible to discrete symbols and rules.
- **Why the Run-Up Lever is the threshold of universality:** Straight-line card chains only compute bounded algebraic expressions. Letting a numeric sign-flip physically rewind the card chain closes the loop between *data* and *control*, jumping the machine from a calculator to a **Turing-complete computer** (assuming unbounded Store).
- **Counterexample (what is *not* an Analytical Engine):** Babbage's earlier **Difference Engine** (1822) has no card chain and no Mill/Store split — it evaluates only fixed-degree polynomials by finite differences. A desk calculator has a Mill and Store, but no conditional card loop.
- **What you can predict:** Any machine with addressable memory, basic arithmetic, and a single conditional backward jump on a sign/zero flag can simulate any algorithm — whether built from brass gears, vacuum tubes, or silicon.

## Feynman Check

- **Without jargon:** A mechanical loom for math where number columns sit in storage, gears do arithmetic in the middle, and punched cards loop backward whenever a counter crosses zero.
- **Example vs. counterexample:** Lovelace's nested Bernoulli loop (Analytical Engine) vs. a fixed gear train computing $`x^2 + 3x`$ (Difference Engine).
- **What breaks it:** Removing the Run-Up Lever turns it into an unbranching straight-line calculator; it also cannot self-modify its cards because code and data live in physically different media.
