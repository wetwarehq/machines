# von Neumann Architecture (Stored-Program Machine)

- **Slug:** `von-neumann-architecture`
- **Year:** 1945
- **Author:** John von Neumann (EDVAC First Draft)
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** Finite-memory linear bounded automaton; Turing-complete in the unbounded-word/memory limit.

## Formal Definition

A stored-program von Neumann machine is a state transition system:

```math
M = \langle \mathcal{M}, \text{PC}, \text{ACC}, \text{ISA}, \text{step} \rangle
```

where **instructions and data inhabit the same addressable memory array** $`\mathcal{M} : \{0, \dots, N-1\} \to \mathbb{Z}`$. Each word encodes either a signed integer operand or an instruction `(opcode << 16) | operand`.

The fetch-decode-execute cycle reads `IR = M[PC]`, increments `PC`, decodes `(op, addr)`, and mutates `(ACC, PC, M)`. Because `STORE addr` writes into the exact same memory space $`\mathcal{M}`$ from which instructions are fetched, programs can inspect and rewrite their own code at runtime.

## Faithfulness Boundary

Exact semantics for a finite addressable memory $`\mathcal{M}`$ of size $`N`$. Unbounded Turing universality requires scaling address/word width as memory grows.

## Executable Witness

`machine.py` verifies:
1. **Iterative factorial** ($`5! = 120`$) running purely from unified memory.
2. **True self-modifying code:** a program constructs a new instruction word in data registers, overwrites a target address in its own instruction stream via `STORE`, and then executes the newly synthesized instruction to produce the expected accumulator value.

## References

- J. von Neumann, *First Draft of a Report on the EDVAC*, Moore School of Electrical Engineering, University of Pennsylvania (1945).
- A. W. Burks, H. H. Goldstine & J. von Neumann, *Preliminary Discussion of the Logical Design of an Electronic Computing Instrument* (1946).
