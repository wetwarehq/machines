# Szilárd Engine — Manifest

A one-molecule heat engine that looks like it cheats the Second Law of Thermodynamics by turning **1 bit of knowledge** into mechanical work from a single lukewarm bath — until you pay the exact same energy tax to erase that 1 bit of memory.

## First Principles (25%)

In 1867 Maxwell imagined a tiny "demon" sorting fast and slow molecules to violate the Second Law. In 1929 Leó Szilárd stripped Maxwell's Demon down to its irreducible 1-molecule, 1-bit core:
1. Trap a **single gas molecule** in a box of volume $`V`$ touching a single heat bath at temperature $`T`$.
2. Slide a frictionless partition into the middle ($`p = 1/2`$). The molecule is now trapped on either the left (`0`) or the right (`1`).
3. **Measure** which side it's on and write that 1 bit to memory.
4. Hang a tiny weight on the occupied side and let the molecule push the partition isothermally back to volume $`V`$, absorbing heat from the bath and lifting the weight by exact work:

   ```math
   W_{\text{extract}} = k_B T \ln 2
   ```

Wait — we just extracted useful work from a *single* heat bath at temperature $`T`$! Where is the catch? Rolf Landauer (1961) and Charles Bennett (1982) closed the loop: the cycle isn't finished yet because the demon's memory still holds 1 random bit! To **reset** that 1-bit register back to `0` so the cycle can repeat, you compress two equally likely memory states into one state — which *must* dump at least $`Q_{\text{erase}} \ge k_B T \ln 2`$ of heat into the bath!

## Brute Fact (25%)

- **Primitives:** 1-molecule chamber $`(V, T)`$, partition fraction $`p \in (0, 1)`$, 1-bit demon register $`M \in \{0, 1\}`$, and 4-stage cycle `Insert -> Measure -> Expand -> Erase`.
- **Concrete run (`machine.py` at room temperature $`T = 300\text{ K}`$):**
  - **Symmetric 1-bit cycle ($`p = 0.5`$):** extracts exact work $`W = k_B T \ln 2 \approx 2.871 \times 10^{-21}\text{ J}`$ and pays exact Landauer minimum erasure $`Q_{\text{erase}} = k_B T \ln 2`$, giving exact reversible closure $`W_{\text{net}} = 0`$ and $`\Delta S_{\text{univ}} = 0`$.
  - **Asymmetric partition ($`p = 0.25`$):** expected extracted work equals exact Shannon entropy in nats $`\mathbb{E}[W] = k_B T H_{\text{nat}}(0.25) \lt k_B T \ln 2`$, matching the exact reduced Landauer erasure cost $`k_B T H_{\text{nat}}(0.25)`$.
  - **Dissipative erasure (`overhead = 1.5`):** proves strictly negative net work ($`W_{\text{net}} \lt 0`$) and strictly positive universe entropy ($`\Delta S_{\text{univ}} \gt 0`$).
- **Hard boundary (`spec-only` tier):** A nanomechanical physical idealization (requires frictionless single-molecule isothermal expansion and reversible measurement), not a digital computing device.

## Abstraction (50%)

**Core lens — Information Is Physical (Bits and Joules Have an Exact Exchange Rate):** The Szilárd Engine + Landauer's Principle proves that **Shannon entropy $`H`$ and thermodynamic entropy $`S`$ are not a metaphor — they are the same physical quantity**, converted by the exact exchange rate $`k_B T \ln 2`$ per bit:

```math
\text{1 bit of clean memory} \;\Longleftrightarrow\; k_B T \ln 2 \text{ of extractable free energy}
```

- **Why *erasure* — not measurement — is the thermodynamic bill:** For decades physicists assumed *measuring* the molecule had to cost $`k_B T \ln 2`$. Bennett (1982) showed measurement can be done **reversibly at zero energy cost** if the demon's memory starts clean (`0`) — because copying a molecule's state into a blank `0` register is one-to-one (bijective) in phase space! The unavoidable bill hits only when you **overwrite / erase** an unknown bit back to `0`, because a many-to-one (`{0, 1} -> 0`) logical map squeezes phase-space volume in half and by Liouville's theorem must push that entropy out as heat into the environment.
- **What it subsumes:**
  - **Information as fuel:** A blank tape of $`N`$ `0`s at temperature $`T`$ is literally a battery holding $`N k_B T \ln 2`$ of usable work — you can "burn" clean zeros into random bits to lift weights from a single room-temperature bath!
  - **Reversible computing:** Any logical computation made bijective (like Toffoli/Fredkin gates, uncomputing garbage bits instead of erasing them) has *no* fundamental minimum energy cost per step; only irreversible bit-erasure triggers Landauer's floor.
- **Counterexample (what is *not* a Szilárd violation):** Running the engine **once** starting with a fresh `0` memory bit *genuinely extracts* $`+k_B T \ln 2`$ of work from a single heat bath — no law is broken because you consumed a low-entropy resource (your clean `0` bit) and left behind a dirty random bit! The Second Law only forbids a **closed cycle** with $`W_{\text{net}} \gt 0`$.
- **What you can predict:** If you split the box unevenly ($`p = 0.99`$ vs. $`0.01`$), you already almost know where the molecule is, so measuring gives very little new information ($`H(0.99) \ll \ln 2`$) — and both the extractable work and the erasure tax drop proportionally to $`k_B T H_{\text{nat}}(p)`$.

## Feynman Check

- **Without jargon:** Knowing which half of a box a single gas molecule is in lets you extract $`k_B T \ln 2`$ of work from room-temperature air, but resetting your 1-bit notebook back to blank costs at least $`k_B T \ln 2`$ of heat — so the books always balance.
- **Example vs. counterexample:** One-shot work extraction burning a fresh `0` bit (legal) vs. looping forever with net work $`\gt 0`$ while resetting memory for free (impossible — breaks Landauer/Second Law).
- **What breaks it:** Any friction, finite-speed piston, or sloppy memory erasure (`overhead > 1`) turns $`W_{\text{net}} = 0`$ into a net energy loss ($`W_{\text{net}} \lt 0`$).
