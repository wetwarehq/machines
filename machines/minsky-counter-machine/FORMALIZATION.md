# Minsky Two-Counter Machine

- **Slug:** `minsky-counter-machine`
- **Year:** 1961
- **Author:** Marvin Minsky
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** Turing-complete (with just $`k = 2`$ unbounded integer counters).

## Formal Definition

A $`k`$-counter Minsky machine ($`k = 2`$) is a finite program $`P = (I_0, I_1, \dots, I_{m-1})`$ operating on register state $`(c_0, c_1) \in \mathbb{N}^2`$ with program counter $`\text{pc} \in \{0, \dots, m\}`$:

- `INC(r, next)`: $`c_r \leftarrow c_r + 1`$; $`\text{pc} \leftarrow \text{next}`$
- `DECJZ(r, next_nz, next_z)`: if $`c_r \gt 0`$ then ($`c_r \leftarrow c_r - 1`$; $`\text{pc} \leftarrow \text{next\_nz}`$) else $`\text{pc} \leftarrow \text{next\_z}`$
- `HALT`: stop execution

Minsky (1961) proved that a 2-counter machine simulates any Turing machine via Gödel prime-exponent encoding ($`c_0 = 2^a 3^b 5^c \cdots`$, using $`c_1`$ as scratch for multiplication/division by fixed primes).

## Faithfulness Boundary

Exact semantics using Python's arbitrary-precision integers (`int`), bounded only by finite host memory and `max_steps`.

## Executable Witness

`machine.py` verifies:
1. Exact **doubling** $`(n, 0) \mapsto (2n, 0)`$ using only `INC` and `DECJZ` on 2 counters (verified for $`n = 17 \mapsto 34`$).
2. **Prime-exponent register encoding** (the core of Minsky's universality theorem): a 2-counter machine multiplies $`c_0`$ by $`3`$ and divides by $`2`$ while preserving $`c_1 = 0`$, transforming $`2^3 \cdot 3^2 = 72 \mapsto 2^2 \cdot 3^3 = 108`$.

## References

- M. L. Minsky, *Recursive Unsolvability of Post's Problem of "Tag" and Other Topics in Theory of Turing Machines*, Annals of Mathematics 74(3) (1961), 437–455.
- M. L. Minsky, *Computation: Finite and Infinite Machines*, Prentice-Hall (1967).
