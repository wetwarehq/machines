# AI Feynman — Manifest

Instead of guessing formulas by brute force over a huge table of numbers, this machine strips a physical dataset down piece by piece using the symmetries nature already obeys until only a tiny equation is left.

## First Principles (25%)

A raw data table $`y = f(x_1, \dots, x_d)`$ lives in a search space that explodes exponentially with the number of variables $`d`$. Fitting arbitrary curves to it fails because almost every candidate formula is physically meaningless.

Two physical constraints collapse that space before any curve-fitting starts:
1. **Units must match (dimensional homogeneity).** Changing meters to feet cannot change a physical law. If the inputs have unit vectors $`U_{\text{in}}`$ and the output has unit vector $`u_y`$, any valid law must factor out a specific product of powers $`\prod x_i^{\alpha_i}`$ solving $`U_{\text{in}}\alpha = u_y`$, leaving only dimensionless ratios.
2. **Independent causes split apart (separability and symmetry).** Real laws are rarely tangled across all variables at once; most decompose as $`g(x_A) \cdot h(x_B)`$ or $`g(x_A) + h(x_B)`$, cutting a $`d`$-variable problem into smaller problems that solve independently.

## Brute Fact (25%)

- **What you feed in:** a table of numerical measurements plus each column's SI unit exponents `[Mass, Length, Time]`.
- **Concrete run (`machine.py`):**
  - Given mass $`m`$ (`[1,0,0]`), speed $`v`$ (`[0,1,-1]`), and kinetic energy $`K`$ (`[1,2,-2]`), exact rational elimination finds the unique scaling $`m^1 v^2`$; dividing $`K / (m v^2)`$ collapses the entire table to the constant `0.5`, recovering $`K = \frac{1}{2} m v^2`$ with $`\lt 10^{-12}`$ error.
  - Given $`(m_1, m_2, r)`$ and gravitational force $`F`$, cross-differences of $`\log |F|`$ vanish along every variable, proving multiplicative separability and recovering exponents `m1: 1, m2: 1, r: -2` and prefactor $`G = 6.67430 \times 10^{-11}`$.
- **Hard boundary:** `machine.py` runs exact rational elimination and separability checks on clean tables without the paper's neural-network denoiser. Heavy sensor noise or missing physical variables breaks exact separation.

## Abstraction (50%)

**Core lens — Symmetry-First Problem Reduction:** AI Feynman is not really a "curve fitter"; it is a **recursive quotient machine**. Every detected invariance (scale, translation, composition, additive or multiplicative split) mods out degrees of freedom from the hypothesis space, reducing dimension $`d`$ until elementary regression finishes the job in one step.

- **Structure of the loop:** `Measure → Solve unit constraint (Buckingham Π) → Test algebraic split (g·h or g+h) → Recurse on smaller tables → Reassemble symbolic tree`.
- **What it subsumes:** Dimensional analysis, log-linear power-law discovery, and divide-and-conquer symbolic regression are all special cases of factoring out known invariances before searching.
- **Why this beats generic black-box regression:** A neural net memorizes a smooth surface that extrapolates poorly outside its training box. Factoring out $`m v^2`$ via units guarantees exact extrapolation across twenty orders of magnitude, because the symmetry holds everywhere, not just near the samples.
- **Counterexample (what is *not* AI Feynman):** Fitting a 10-parameter polynomial or MLP to $`(m, v) \mapsto K`$ achieves low training error on $`[1, 10]`$ while predicting nonsense at $`v = 10^6`$ and adding $`m + v^2`$ across incompatible units.
- **What you can predict:** Any law whose inputs span enough independent physical dimensions (like pendulum period from length $`L`$ and gravity $`g`$, where $`\sqrt{L/g}`$ is the *only* combination with units of time) is pinned down up to a single pure number before a single curve is fitted.

## Feynman Check

- **Without jargon:** Shrink a messy physics table by canceling units and splitting independent variables until the formula falls out on its own.
- **Example vs. counterexample:** Pendulum period $`T \propto \sqrt{L/g}`$ (units fix the form) vs. a chaotic financial price series (no conserved physical units or clean separability).
- **What breaks it:** Omitting a hidden variable (like forgetting air density in drag) destroys dimensional closure and stalls reduction.
