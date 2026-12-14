# HR ("Hardy–Ramanujan") Theory Formation Machine — Manifest

A discovery machine that doesn't just test theorems about concepts humans already named — it **invents brand-new mathematical concepts** from a tiny seed relation and notices when two different definitions secretly pick out the exact same numbers.

## First Principles (25%)

Most automated theorem provers start *after* the hardest part of mathematics is already over: a human has already decided what a "prime number," a "perfect square," or a "divisor count" is, and handed the machine a conjecture to prove.

Simon Colton (1999) asked: **where do mathematical definitions and conjectures come from in the first place?** Take a tiny finite domain (say $`\{1, \dots, 30\}`$) and one bare relation (`d divides n`). Apply a small closed toolkit of **relational combinators** — count witnesses (`size`), pin a column to a constant (`split`), join two relations (`compose`), diagonalize or complement (`match`, `negate`). Every combination produces both a **symbolic definition** and a concrete **truth table** on the domain. Whenever two *different* definitions generate the exact same truth table, you have discovered a non-trivial conjecture!

## Brute Fact (25%)

- **Primitives:** a finite base domain $`D`$, seed relations $`\mathcal{C}_0`$, relational production rules $`\mathcal{R}_{\text{prod}} = \{\text{size}, \text{split}, \text{compose}, \text{match}, \text{exists}, \text{negate}\}`$, and an extensional `ConjectureExtractor`.
- **Concrete run (`machine.py`):** Starts on $`D = \{1, \dots, 30\}`$ with **only** `divides(d, n)` and equality, and autonomously invents:
  1. `tau(n)` via `size(divides)` — the divisor count $`\tau(n) = |\{d : d \mid n\}|`$.
  2. `prime(n)` via `split(tau, 2)` — `{2, 3, 5, 7, 11, 13, 17, 19, 23, 29}` (numbers with exactly 2 divisors).
  3. `odd_tau(n)` vs. `perfect_square(n)` — both evaluate to `{1, 4, 9, 16, 25}`, triggering the exact **equivalence conjecture** `odd_tau(n) <=> perfect_square(n)`!
  4. **`refactorable(n)`** via `compose(tau, divides)` — numbers divisible by their own divisor count ($`\tau(n) \mid n`$), `{1, 2, 8, 9, 12, 18, 24}`, Colton's famous genuine machine-invented sequence (**OEIS A033950**).
- **Hard boundary:** Truth-table collisions over $`D = \{1, \dots, N\}`$ are **empirical conjectures**, not proofs. Two distinct definitions can coincide up to $`N = 30`$ purely by small-number coincidence and diverge at $`n = 31`$ or $`n = 10^6`$.

## Abstraction (50%)

**Core lens — Mathematical Discovery as Intension–Extension Collision:** Every concept in HR has two faces:
- Its **intension** (the recipe tree that built it, e.g., `size(divides) is odd`).
- Its **extension** (the concrete set of objects it selects, e.g., `{1, 4, 9, 16, 25}`).

A **conjecture** is simply an unexpected collision in extension between two different intensions:
- $`\text{ext}(A) = \text{ext}(B)`$ $`\implies`$ equivalence conjecture ($`A \iff B`$).
- $`\text{ext}(A) \subsetneq \text{ext}(B)`$ $`\implies`$ implication conjecture ($`A \implies B`$).
- $`\text{ext}(A) = \emptyset`$ $`\implies`$ non-existence conjecture ($`\neg\exists x\,A(x)`$).

- **Why relational algebra is enough to bootstrap whole theories:** Notice that HR's production rules are essentially **database query operators** (`GROUP BY COUNT` = `size`, `WHERE col = k` = `split`, `INNER JOIN` = `compose`). Number theory, group theory, and graph theory all share the exact same concept-invention engine — only the seed tables $`\mathcal{C}_0`$ change!
- **Why "interestingness" prevents combinatorial explosion:** Without ranking heuristics (novelty, parsimony, Goldbach-style surprise), composing relations blows up exponentially with dead-end concepts (like "numbers with 17 divisors"). In full HR, concepts that spawn surprising equivalences get priority for further composition.
- **Counterexample (what is *not* HR):** A SAT/Lean proof assistant checking a human-written theorem (no concept invention), or `graffiti-conjecture-machine` (which combines *pre-defined* graph invariants into inequalities rather than inventing new invariants from scratch).
- **What you can predict:** Feed HR finite groups with only the multiplication table `mul(a, b, c)`, and `size`/`split`/`match` will automatically invent identity elements, self-inverse elements (involutions), centralizers, and Abelian groups without ever being told their names.

## Feynman Check

- **Without jargon:** Build new math definitions by combining simple table operations (count, filter, join), and whenever two different recipes spit out the exact same list of numbers, shout "conjecture!"
- **Example vs. counterexample:** Inventing `refactorable` ($`\tau(n) \mid n`$) from `divides` alone (concept invention) vs. checking whether a given number is prime (fixed concept evaluation).
- **What breaks it:** Small finite domains create accidental coincidences (false conjectures that fail at larger $`N`$), and unguided rule composition explodes into meaningless clutter.
