# Babbage's Analytical Engine

- **Slug:** `analytical-engine`
- **Year:** 1837
- **Authors:** Charles Babbage, Ada Lovelace
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** Turing-complete (conditional branching via the Run-Up Lever + arbitrary decimal Store).

## Formal Definition

Babbage's Analytical Engine is a mechanical decimal computer organized as a Harvard-style architecture separating program cards from numeric memory:

```math
M = \langle \text{Store}[0 \dots 999], \text{Mill}, \text{CardChain}, \text{PC}, \text{RunUpLever} \rangle
```

- **Store:** 1,000 signed 50-digit decimal columns ($`V_0, V_1, \dots, V_{999}`$).
- **Mill:** Arithmetic unit performing `+`, `-`, `*`, `/` between ingress columns and writing to an egress column, setting the **Run-Up Lever** whenever subtraction crosses zero (sign flip / borrow).
- **Punched Cards:** Operation Cards, Variable Cards, Number Cards, and Combinatorial (branch/loop) Cards that advance or back the card chain conditionally on the Run-Up Lever.

## Faithfulness Boundary

Exact decimal arithmetic using Python's `decimal.Decimal` set to Babbage's historical **50-digit precision** (`prec = 50`). Card backing and conditional branching implement Babbage's Run-Up Lever semantics faithfully.

## Executable Witness

`machine.py` executes:
1. **Ada Lovelace's Note G (1843) Bernoulli number computation** on the Analytical Engine card chain, generating $`B_1 = 1/6, B_3 = -1/30, B_5 = 1/42`$ (in Lovelace's indexing, corresponding to modern $`B_2, B_4, B_6`$) to 45+ digits of precision.
2. **Conditional Run-Up Lever loop** computing $`7! = 5040`$.

## References

- C. Babbage, *On the Mathematical Powers of the Calculating Engine* (1837).
- A. A. Lovelace, *Notes by the Translator* (Note G), in L. F. Menabrea, *Sketch of the Analytical Engine*, Taylor's Scientific Memoirs 3 (1843), 666–731.
