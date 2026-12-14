# Evolutionary Program-Search Machine (FunSearch / AlphaEvolve)

- **Slug:** `evolutionary-program-search`
- **Year:** 2023
- **Authors:** Bernardino Romera-Paredes et al. (FunSearch, 2023); Alexander Novikov et al. (AlphaEvolve, 2025) — Google DeepMind
- **Category:** `discovery`
- **Formalization Tier:** `executable`
- **Computability Power:** Island-based evolutionary search over executable *programs* paired with an exact deterministic verifier.

## Formal Definition

An evolutionary program-search machine searches the space of candidate programs $`\mathcal{P}`$ rather than static objects, coupling a stochastic proposal/mutation operator $`\mu`$ to an exact evaluator $`V : \mathcal{P} \to \mathbb{R}`$ across $`K`$ semi-isolated islands:

```math
M = \langle \{I_1, \dots, I_K\}, \mathcal{P}, \mu, V, \text{Select}, \text{Reset} \rangle
```

1. **Program-space representation:** Each genome $`p \in \mathcal{P}`$ is an executable priority/construction program (e.g., an expression tree scoring candidate vectors for greedy extremal construction).
2. **Exact Verification:** $`V(p)`$ executes $`p`$ deterministically on a mathematical problem instance and returns its exact objective score (eliminating hallucinated constructions).
3. **Island Population Dynamics:** Boltzmann/tournament selection breeds higher-scoring programs within islands, while periodic **island resets** replace the weakest islands with top elites from surviving islands to preserve diversity and escape local optima.

## Faithfulness Boundary

Exact implementation of the multi-island evolutionary program-search architecture (program-genome ASTs, deterministic mathematical verifier, tournament selection, mutation/crossover, and periodic island resets). Replaces the external LLM proposer with a self-contained deterministic AST mutation/crossover operator so verification runs offline with zero API calls.

## Executable Witness

`machine.py` runs island-based evolutionary program search on the signature **FunSearch benchmark: the Cap Set Problem in $`\mathbb{F}_3^n`$** (finding maximum subsets of $`\mathbb{F}_3^n`$ with no three collinear points, i.e., no $`a + b + c \equiv 0 \pmod 3`$). Starting from random priority programs, evolution autonomously discovers a priority program constructing a **20-point cap set in $`\mathbb{F}_3^4`$** — attaining the **exact theoretical optimum** ($`20`$) verified independently for zero collinear triples!

## References

- B. Romera-Paredes et al., *Mathematical Discoveries from Program Search with Large Language Models*, Nature 625 (2024), 468–475.
- A. Novikov et al., *AlphaEvolve: A Coding Agent for Scientific and Algorithmic Discovery*, Google DeepMind Technical Report (2025).
