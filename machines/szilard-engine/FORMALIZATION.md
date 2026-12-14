# Szilárd Engine (Information-Thermodynamics Machine)

- **Slug:** `szilard-engine`
- **Year:** 1929
- **Author:** Leó Szilárd (completed by Rolf Landauer, 1961 & Charles H. Bennett, 1982)
- **Category:** `thermodynamic`
- **Formalization Tier:** `spec-only`
- **Computability Power:** Physical information-thermodynamics machine proving **information is physical** ($`W_{\text{extract}} \le k_B T \ln 2 \le Q_{\text{Landauer}}`$).

## Formal Definition

A Szilárd Engine is a single-molecule heat engine in contact with a single thermal reservoir at temperature $`T`$, coupled to a 1-bit demon memory register $`M \in \{0, 1\}`$:

```math
M = \langle \text{Chamber}(V, T), \text{Partition}(p), \text{DemonBit}, \{\text{Insert} \to \text{Measure} \to \text{Expand} \to \text{Erase}\} \rangle
```

1. **Insert partition** dividing volume $`V`$ into left fraction $`p V`$ and right fraction $`(1 - p) V`$.
2. **Measure molecule side** ($`L`$ with probability $`p`$, $`R`$ with probability $`1-p`$) and store outcome in the demon's 1-bit memory $`M`$ (Shannon entropy $`H_{\text{nat}}(p) = -p \ln p - (1-p)\ln(1-p)`$).
3. **Reversible isothermal expansion** conditioned on $`M`$: extracts expected mechanical work

   ```math
   \mathbb{E}[W_{\text{ext}}] = k_B T \left( p \ln\frac{1}{p} + (1-p) \ln\frac{1}{1-p} \right) = k_B T \, H_{\text{nat}}(p)
   ```

   (for a symmetric partition $`p = \frac{1}{2}`$, $`W_{\text{ext}} = k_B T \ln 2`$).
4. **Landauer memory reset (erasure):** to close the thermodynamic cycle and restore the demon's memory to its standard state `0`, Landauer's principle requires dissipating heat into the bath of at least:

   ```math
   Q_{\text{erase}} \ge k_B T \, H_{\text{nat}}(p) \implies W_{\text{net}} = \mathbb{E}[W_{\text{ext}}] - Q_{\text{erase}} \le 0
   ```

Thus the Second Law is preserved — extracting $`k_B T \ln 2`$ of work from a single heat bath costs at least $`k_B T \ln 2`$ of free energy to erase 1 bit of memory.

## Faithfulness Boundary

`spec-only`: A single-molecule physical thought-experiment / nanomechanical idealization, not a computational machine. `machine.py` formalizes the exact 4-stage information-thermodynamics state cycle and verifies the exact Landauer–Szilárd work/entropy balance across symmetric and asymmetric partitions.

## Executable Witness

`machine.py` verifies:
1. Symmetric 1-bit Szilárd engine ($`p = 1/2`$): extracts exact work $`W = k_B T \ln 2`$ and pays exact Landauer erasure cost $`Q_{\text{erase}} = k_B T \ln 2`$, giving net work $`W_{\text{net}} = 0`$ (reversible limit).
2. Asymmetric partition ($`p = 0.25`$): verifies exact information-work identity $`\mathbb{E}[W] = k_B T H_{\text{nat}}(p) \lt k_B T \ln 2`$.
3. Irreversible/inefficient erasure ($`Q_{\text{erase}} \gt k_B T H_{\text{nat}}(p)`$): proves strictly negative net work ($`W_{\text{net}} \lt 0`$) and positive universe entropy production ($`\Delta S_{\text{univ}} \gt 0`$).

## References

- L. Szilárd, *Über die Entropieverminderung in einem thermodynamischen System bei Eingriffen intelligenter Wesen*, Z. Physik 53 (1929), 840–856.
- R. Landauer, *Irreversibility and Heat Generation in the Computing Process*, IBM J. Res. Dev. 5(3) (1961), 183–191.
- C. H. Bennett, *The Thermodynamics of Computation — A Review*, Int. J. Theor. Phys. 21 (1982), 905–940.
