# SKI Combinator Machine — Manifest

A universal computer with **no memory, no tape, no state table, and not even variable names** — just binary trees built from two tiny rewrite symbols, `S` and `K`, that duplicate, route, and discard subtrees until the answer emerges.

## First Principles (25%)

Every programming language seems to need variables (`x`, `y`, `z`) so a function can refer to its inputs. Yet variables are a notorious source of bugs (name collisions, shadowing, alpha-renaming).

Moses Schönfinkel (1924) and Haskell Curry asked: **what are variables actually *doing* inside a function?** Only three mechanical plumbing jobs:
1. **Pass an argument straight through** (`I x -> x`).
2. **Ignore / discard an argument** (`K x y -> x`).
3. **Copy an argument and route it into two sub-expressions** (`S x y z -> (x z) (y z)`).

Surprise: you don't even need `I`, because `S K K x -> (K x) (K x) -> x`! Two rules — **`K` (discard)** and **`S` (fan-out & apply)** — suffice to route *any* argument to *any* position in *any* expression tree without ever naming a variable, making `{S, K}` **Turing-complete**!

## Brute Fact (25%)

- **Primitives:** binary application trees `T ::= S | K | I | x | (T1 T2)` reduced in **normal order** (leftmost, outermost redex first) by:
  - `S x y z -> (x z) (y z)`
  - `K x y -> x`
  - `I x -> x`
- **Concrete run (`machine.py`):**
  - **Basis completeness:** normalizes `S K K x` step-by-step directly to `x`, proving `I` is redundant.
  - **Bracket abstraction + Church arithmetic:** compiles pure $`\lambda`$-definitions of addition ($`\lambda m.\lambda n.\lambda f.\lambda x.\,m\,f\,(n\,f\,x)`$) and multiplication ($`\lambda m.\lambda n.\lambda f.\,m\,(n\,f)`$) into **variable-free SKI trees**, reducing `ADD 2 3 -> 5` and `MUL 3 4 -> 12` with zero numbers, zero registers, and zero variables!
- **Hard boundary:** Normal-order reduction is guaranteed by the Church–Rosser / Standardization theorem to reach a normal form *if one exists*, but deciding whether an arbitrary SKI term ever stops reducing is **undecidable** (e.g., `(S I I) (S I I)` reduces to itself forever) — so `machine.py` enforces a finite `max_steps` guard.

## Abstraction (50%)

**Core lens — Computation as Stateless Tree Plumbing (Algebra of Routing):** Throw away the entire "machine with clock, tape, and mutable state" picture. In SKI, **program and data are the exact same binary tree**, and computation is simply **local graph/tree rewriting**:

- **The Bracket Abstraction Compiler (`[x] e`):** Any variable-binding $`\lambda x.\,e`$ mechanically compiles down to `{S, K, I}` by three rules:
  - `[x] x = I` (wire the input here);
  - `[x] c = K c` (drop the input if $`x`$ never appears in $`c`$);
  - `[x] (e1 e2) = S ([x] e1) ([x] e2)` (split the input and feed both branches).
  That three-line compiler proves `{S, K}` is exactly equivalent to the untyped $`\lambda`$-calculus — and therefore to every Turing machine!
- **Why reduction order matters (Normal Order vs. Eager Evaluation):** Consider `K a ((S I I) (S I I))`. An eager ("call-by-value") evaluator tries to evaluate the second argument first and loops forever. **Normal-order** (outermost-leftmost) applies `K` immediately, throws away the infinite loop, and returns `a` in 1 step! That exact principle is why lazy functional languages (like Haskell) and Turner's SASL/Miranda SKI graph-reduction machines exist.
- **Logical duality (Curry–Howard):** Under type assignment, `K` has type $`A \to (B \to A)`$ and `S` has type $`(A \to B \to C) \to (A \to B) \to (A \to C)`$ — the **exact two axioms of Hilbert-style intuitionistic propositional logic**! Every SKI program *is* a proof in minimal logic.
- **Counterexample (what is *not* SKI):** A finite-state automaton or Boolean circuit has fixed topology and cannot clone sub-programs on the fly. Without `S` (which duplicates `z` into `(x z) (y z)`), a pure `{K, I}` system can only shrink trees and always terminates — never Turing-complete!
- **What you can predict:** Any rewrite system capable of **duplicating** an arbitrary sub-term (`S`), **discarding** an arbitrary sub-term (`K`), and **applying** one sub-term to another is already Turing-complete and can encode recursion via the Y-combinator without a single `while` loop.

## Feynman Check

- **Without jargon:** Only two tree-rewriting moves — "throw the second thing away" (`K`) and "copy the third thing into both the first and second" (`S`) — are enough to build every computer program ever written, with zero memory and zero variable names.
- **Example vs. counterexample:** `S K K x -> x` and variable-free `3 * 4 = 12` (full SKI) vs. `{K, I}` alone without `S` (can never copy, so always shrinks and halts).
- **What breaks it:** Eager evaluation gets trapped in discarded infinite loops like `K a ((S I I)(S I I))`, and naive bracket abstraction without extra combinators (`B`, `C`) blows up tree size quadratically.
