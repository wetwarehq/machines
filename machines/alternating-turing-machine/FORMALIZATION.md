# Alternating Turing Machine

- **Slug:** `alternating-turing-machine`
- **Year:** 1976
- **Authors:** Ashok K. Chandra, Dexter C. Kozen, Larry J. Stockmeyer
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** $`\text{AP} = \text{PSPACE}`$ (polynomial-time alternating Turing machines equal polynomial space); characterizes the Polynomial Hierarchy $`\text{PH}`$ via bounded quantifier alternations.

## Formal Definition

An Alternating Turing Machine (ATM) generalizes nondeterminism by partitioning control states into **existential** ($`\exists`$) and **universal** ($`\forall`$) modes:

```math
M = \langle Q, Q_\exists, Q_\forall, Q_{\text{acc}}, Q_{\text{rej}}, \Sigma, \Gamma, b, \delta, q_0 \rangle
```

where $`\delta : Q \times \Gamma \to \mathcal{P}(Q \times \Gamma \times \{-1, 0, +1\})`$ is a nondeterministic transition relation. Acceptance of a configuration $`c`$ is defined recursively over the computation tree:
- If $`c.\text{state} \in Q_{\text{acc}}`$: $`\text{Accept}(c) = \top`$; if $`c.\text{state} \in Q_{\text{rej}}`$: $`\text{Accept}(c) = \bot`$.
- If $`c.\text{state} \in Q_\exists`$: $`\text{Accept}(c) = \bigvee_{c' \in \text{next}(c)} \text{Accept}(c')`$.
- If $`c.\text{state} \in Q_\forall`$: $`\text{Accept}(c) = \bigwedge_{c' \in \text{next}(c)} \text{Accept}(c')`$.

## Faithfulness Boundary

Exact AND/OR computation-tree evaluation with memoization over finite depth/space bounds. Because $`\text{AP} = \text{PSPACE}`$, classical simulation incurs exponential time in tree depth while preserving exact alternating semantics.

## Executable Witness

`machine.py` runs an ATM that decides **TQBF (True Quantified Boolean Formulas)** directly via existential and universal branching states, verifying:
- $`\forall x_0 \exists x_1\ (x_0 \oplus x_1)`$ is **accepted** ($`\top`$);
- $`\exists x_1 \forall x_0\ (x_0 \oplus x_1)`$ is **rejected** ($`\bot`$);
- $`\exists x_0 \forall x_1 \exists x_2\ ((x_0 \lor x_1) \land (x_1 \oplus x_2))`$ is **accepted** ($`\top`$).

## References

- A. K. Chandra, D. C. Kozen & L. J. Stockmeyer, *Alternation*, J. ACM 28(1) (1981), 114–133 (preliminary FOCS 1976).
