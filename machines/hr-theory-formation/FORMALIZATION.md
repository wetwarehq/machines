# HR ("Hardy–Ramanujan") Theory Formation Machine

- **Slug:** `hr-theory-formation`
- **Year:** 1999
- **Author:** Simon Colton
- **Category:** `discovery`
- **Formalization Tier:** `executable`
- **Computability Power:** Automated mathematical theory formation (concept invention + conjecture extraction over finite domains).

## Formal Definition

Colton's **HR** system (named after G. H. Hardy and Srinivasa Ramanujan) represents a mathematical theory as a growing set of concepts $`\mathcal{C}`$ and empirical conjectures $`\mathcal{J}`$ over a base domain $`D`$:

```math
M = \langle D, \mathcal{C}_0, \mathcal{R}_{\text{prod}}, \text{ConjectureExtractor} \rangle
```

Each concept $`c \in \mathcal{C}`$ is a relation (truth table over tuples of $`D`$) paired with its symbolic derivation tree. **Production rules** $`\mathcal{R}_{\text{prod}}`$ construct new concepts from existing ones:
- `size`: counts witnesses for a binary relation $`R(x, y) \mapsto f(x) = |\{y : R(x, y)\}|`$;
- `split`: fixes a numeric column to a constant $`f(x) = k`$;
- `compose`: joins two relations on shared columns ($`R_1(x, y) \land R_2(y, z)`$);
- `match` / `exists` / `negate`: diagonalizes columns, projects existentially, or complements unary predicates.

Whenever two distinct concepts yield identical extensions on $`D`$, HR forms an **equivalence conjecture** ($`A \iff B`$); whenever $`\text{ext}(A) \subsetneq \text{ext}(B)`$, it forms an **implication conjecture** ($`A \implies B`$).

## Faithfulness Boundary

Exact implementation of HR's core relational production rules (`size`, `split`, `compose`, `match`, `negate`) and empirical equivalence/implication conjecture extraction over finite integer domains $`D = \{1, \dots, N\}`$.

## Executable Witness

`machine.py` initializes HR on $`D = \{1, \dots, 30\}`$ with **only** the base relation `divides(d, n)` and equality. Applying HR's production rules autonomously invents:
1. `tau(n)` — the divisor-counting function $`\tau(n) = |\{d : d \mid n\}|`$;
2. `prime(n)` — invented via `split(tau, 2)` ($`\{2, 3, 5, 7, 11, 13, 17, 19, 23, 29\}`$);
3. `odd_tau(n)` — invented via parity on $`\tau(n)`$, yielding the **equivalence conjecture** `odd_tau(n) <=> perfect_square(n)` ($`\{1, 4, 9, 16, 25\}`$)!
4. **`refactorable(n)`** — Colton's most famous HR-invented number-theoretic concept ($`\tau(n) \mid n`$, OEIS A033950: $`\{1, 2, 8, 9, 12, 18, 24\}`$), discovered by `compose(tau, divides)`!

## References

- S. Colton, *Automated Theory Formation in Pure Mathematics*, Springer (2002) (PhD thesis, University of Edinburgh, 1999).
- S. Colton, *Refactorable Numbers — A Machine Invention*, Journal of Integer Sequences 2 (1999), Article 99.1.2.
