# Turing Machine

- **Slug:** `turing-machine`
- **Year:** 1936
- **Author:** Alan M. Turing
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** Recursively enumerable languages ($`\text{RE}`$); defines Turing-computability.

## Formal Definition

A deterministic single-tape Turing machine is a 7-tuple:

```math
M = \langle Q, \Sigma, \Gamma, b, \delta, q_0, F \rangle
```

where:
- $`Q`$ is a finite non-empty set of control states;
- $`\Gamma`$ is a finite tape alphabet with blank symbol $`b \in \Gamma`$ and input alphabet $`\Sigma \subseteq \Gamma \setminus \{b\}`$;
- $`q_0 \in Q`$ is the initial state and $`F \subseteq Q`$ is the set of halting states;
- $`\delta : (Q \setminus F) \times \Gamma \rightharpoonup Q \times \Gamma \times \{-1, 0, +1\}`$ is the partial transition function.

A configuration is a triple $`(q, T, h) \in Q \times \Gamma^{\mathbb{Z}} \times \mathbb{Z}`$ where $`T`$ has finite support (all but finitely many cells equal $`b`$). One step applies $`(q', s', d) = \delta(q, T(h))`$, writing $`s'`$ at $`h`$ and moving the head to $`h + d`$. Execution halts when $`q \in F`$ or $`\delta(q, T(h))`$ is undefined.

## Faithfulness Boundary

Exact semantics up to finite host memory and an explicit `max_steps` bound (required because halting is undecidable in general). Sparse dictionary tape storage models a doubly-infinite tape without pre-allocating cells.

## Executable Witness

`machine.py` verifies:
1. Both **Lin & Rado (1965) 3-state Busy Beaver champions**: the shift champion $`S(3) = 21`$ steps ($`5`$ ones) and the ones champion $`\Sigma(3) = 6`$ ones ($`14`$ steps).
2. **Unary addition** ($`1^m 0 1^n \mapsto 1^{m+n}`$) verified on $`3 + 4 = 7`$.

## References

- A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, Proc. London Math. Soc. s2-42 (1936), 230–265.
- S. Lin & T. Rado, *Computer Studies of Turing Machine Problems*, J. ACM 12(2) (1965), 196–212.
