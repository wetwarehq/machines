# von Neumann Architecture — Manifest

A computer that stores **both its instructions and its data inside the exact same numbered array of memory cells** — so a running program is just a block of numbers that another program (or the program itself) can read, compile, move, and overwrite on the fly.

## First Principles (25%)

Early electronic computers (like ENIAC) and Babbage's Analytical Engine kept **program** and **data** in physically separate worlds (plugboards, switches, or read-only punched cards vs. numeric registers). Reprogramming meant rewiring cables by hand, and a program could never build or edit another program.

John von Neumann's 1945 EDVAC draft collapsed that wall with one radical unification: **encode instructions as plain integers and put them in the same addressable memory $`\mathcal{M}`$ as data**. Now the CPU only needs one tiny loop (**fetch–decode–execute**):
1. **Fetch** word `IR = M[PC]` and advance `PC`.
2. **Decode** `(opcode, address)` from the bits of `IR`.
3. **Execute** the operation on accumulator `ACC`, `PC`, and `M`.

Because `STORE addr` writes into the exact same array $`\mathcal{M}`$ from which `PC` fetches instructions, **code *is* data** — making compilers, operating systems, loaders, JITs, and self-modifying code physically native!

## Brute Fact (25%)

- **Primitives:** unified addressable integer memory $`\mathcal{M}[0 \dots N-1]`$, program counter `PC`, accumulator `ACC`, word encoding `(opcode << 16) | operand`, and a small ISA (`LOAD`, `LOADI`, `STORE`, `ADD`, `SUB`, `MUL`, `JMP`, `JZ`, `HLT`).
- **Concrete run (`machine.py`):**
  1. **Unified-memory factorial:** runs an iterative loop purely out of $`\mathcal{M}`$ to compute $`5! = 120`$.
  2. **True self-modifying instruction patch:** stores a synthesized instruction word `encode(Op.ADD, 21)` as plain data at `M[20]` (with data `35` at `M[21]`). At runtime, the program executes `LOAD 20` then `STORE 3`, **overwriting its own `HLT` instruction at address `3` with `ADD 21`**, loads `7` into `ACC`, and then fetches and executes address `3` to land on `ACC = 7 + 35 = 42`!
- **Hard boundary:** With finite memory $`N`$ and fixed word width, the machine is strictly a finite-state / linear bounded automaton; full Turing universality requires scaling address width and $`N`$ without bound.

## Abstraction (50%)

**Core lens — The Code-Data Unification (Stored-Program Universality) and Its Twin Price:** Putting instructions and data in one flat memory array is the physical embodiment of Turing's Universal Machine — and every major triumph *and* vulnerability of modern computing flows directly from that single choice:

- **What unification unlocks:**
  - **Bootstrap ecosystems:** An operating system is just a program that writes bytes into $`\mathcal{M}`$ and points `PC` at them; a compiler reads source bytes from $`\mathcal{M}`$ and emits executable instruction bytes back into $`\mathcal{M}`$; a JIT optimizes hot loops while they run.
  - **Dynamic allocation:** Memory isn't rigidly partitioned in hardware between "code slots" and "data slots" — one program can use 90% code and 10% data, the next can use 1% code and 99% data.
- **The two unavoidable consequences of the same design:**
  1. **The von Neumann Bottleneck:** Because instructions *and* data share one memory bus between CPU and $`\mathcal{M}`$, the processor spends most of its time waiting on memory traffic — which is why modern chips bolt on split L1 instruction/data caches (modified Harvard inside a von Neumann programming model) and GPUs use massive wide memory buses.
  2. **Code-Injection Security Surface:** Because the hardware cannot inherently tell whether `M[3]` was meant to be a number or an instruction (as `machine.py`'s `STORE 3` patch demonstrates!), a buffer overflow writing attacker data into executable memory hijacks `PC` directly — which is why modern OSes enforce `W^X` (Write XOR Execute) page permissions in software/MMU to re-separate code and data!
- **Counterexample (what is *not* von Neumann):** A **strict Harvard architecture** (like `analytical-engine` with pasteboard cards vs. brass wheels, or tiny AVR microcontrollers with flash ROM vs. SRAM) physically separates instruction bus and data bus — eliminating the single-bus bottleneck and accidental code overwrite, at the cost of forbidding native `STORE`-to-code self-modification.
- **What you can predict:** Anytime a system lets untrusted data share the same flat interpreter channel as control instructions (whether RAM bytes in C or user text inside an LLM prompt!), the exact same von Neumann code/data injection failure mode reappears unless an explicit boundary (`W^X` / membrane) separates them.

## Feynman Check

- **Without jargon:** Store the recipe and the ingredients in the same numbered cubbies so the cook can read steps, write numbers, or even rewrite upcoming steps of the recipe mid-meal.
- **Example vs. counterexample:** Patching address `3` from `HLT` to `ADD 21` via `STORE 3` and running it (von Neumann) vs. Babbage's read-only punched cards separated from brass number wheels (Harvard).
- **What breaks it:** One shared memory bus creates the **von Neumann bottleneck**, and erasing the wall between code and data opens the door to arbitrary code injection.
