# Blum–Shub–Smale (BSS) Machine

- **Slug:** `blum-shub-smale-machine`
- **Year:** 1989
- **Authors:** Lenore Blum, Mike Shub, Stephen Smale
- **Category:** `hypercomputation-logic`
- **Formalization Tier:** `bounded`
- **Computability Power:** Real-number computation defining $`\text{P}_\mathbb{R}`$ vs. $`\text{NP}_\mathbb{R}`$; shows the Mandelbrot set is undecidable over $`\mathbb{R}`$.

## Formal Definition

A Blum–Shub–Smale (BSS) machine over an ordered ring/field $`R`$ (canonically $`R = \mathbb{R}`$) is a finite directed graph of nodes operating on a register vector $`x \in R^\infty`$:

```math
M = \langle \mathcal{N}_{\text{in}}, \mathcal{N}_{\text{comp}}, \mathcal{N}_{\text{branch}}, \mathcal{N}_{\text{out}}, \beta \rangle
```

- **Compute nodes** apply exact rational maps $`x \leftarrow g(x) = p(x)/q(x)`$ in unit time (independent of bit-length);
- **Branch nodes** test exact order inequality $`h(x) \ge 0`$ (or $`h(x) = 0`$ over $`\mathbb{C}`$) and jump accordingly;
- **Output nodes** halt and return the output coordinates.

## Faithfulness Boundary

`bounded`: Exact BSS execution is faithful over any **computable ordered field** such as $`\mathbb{Q}`$ (`fractions.Fraction`) or finite algebraic extensions $`\mathbb{Q}(\sqrt{d})`$. Over arbitrary uncomputable $`\mathbb{R}`$, exact zero-testing ($`x = 0`$ for general Cauchy reals) is uncomputable; invoking `RealExactZeroBoundary` raises `NonExecutableBoundaryError`.

## Executable Witness

`machine.py` executes exact rational BSS node-graphs over $`\mathbb{Q}`$ (`Fraction`):
1. **Newton–Raphson $`\sqrt{2}`$ machine:** rational compute node $`x \leftarrow \frac{1}{2}(x + 2/x)`$ with exact branch node $`(x^2 - 2)^2 \le 10^{-16}`$, converging to the exact rational $`577/408 \to 665857/470832`$ (error $`\lt 10^{-11}`$).
2. **Bounded Mandelbrot escape machine over $`\mathbb{Q}[i]`$:** exact quadratic map $`(u, v) \mapsto (u^2 - v^2 + c_r, 2uv + c_i)`$ with exact norm branch $`u^2 + v^2 \gt 4`$, classifying $`c = 0, -1`$ as non-escaping and $`c = 1, 1/2 + i`$ as escaping.
3. **Uncomputable $`\mathbb{R}`$ zero-test boundary:** explicitly raises `NonExecutableBoundaryError`.

## References

- L. Blum, M. Shub & S. Smale, *On a Theory of Computation and Complexity over the Real Numbers: NP-Completeness, Recursive Functions and Universal Machines*, Bull. AMS 21(1) (1989), 1–46.
- L. Blum, F. Cucker, M. Shub & S. Smale, *Complexity and Real Computation*, Springer (1998).
