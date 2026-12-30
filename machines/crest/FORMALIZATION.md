# Crest (Causal Antichain Memory Framework)

- **Slug:** `crest`
- **Year:** 2011
- **Authors:** Marc Shapiro, Nuno Preguiça, Carlos Baquero, Marek Zawirski (CRDT join-semilattice); Leslie Lamport (causal order); this repository's name and witness
- **Category:** `foundational`
- **Formalization Tier:** `executable`
- **Computability Power:** Join of two finite antichains is decidable in time polynomial in frontier width and writer count.

`crest` is the state layer of a memory framework. It is not a complete memory: it does not name keys, embed text, or pick a winner when agents disagree.

## Formal Definition

```math
M = \langle K, V, C, \prec, \mathsf{frontier}, \sqcup, \mathsf{view} \rangle
```

A claim is a pair $`(v, c) \in V \times C`$. A clock $`c`$ is a finite map from writer ids to natural numbers. Causal order is the product order:

```math
c \preceq c' \iff \forall a.\; c(a) \le c'(a), \qquad c \prec c' \iff c \preceq c' \wedge c' \npreceq c
```

For each key $`k \in K`$, the cell is the **maximal antichain** of claims nobody has strictly superseded:

```math
\mathsf{frontier}(S) = \{ x \in S \mid \nexists y \in S.\; x \prec y \}
```

Join is union, then that filter. It does not depend on delivery order:

```math
A \sqcup B = \mathsf{frontier}(A \cup B)
```

The view an agent is allowed to read is only the width of that frontier:

```math
\mathsf{view}(F) = \begin{cases} \bot & \text{if } |F| = 0 \\ \mathsf{VAL}(v) & \text{if } F = \{(v, c)\} \\ \top(V_F) & \text{if } |F| \ge 2 \end{cases}
```

$`\bot`$ is unknown. $`\top`$ is an explicit conflict. A later write may collapse $`\top`$ only by strictly dominating every survivor. The lattice itself never chooses.

## Faithfulness Boundary

- **State layer only.** Crest does not extract canonical keys. `"temp_target"` and `"target_temp"` stay different cells.
- **No automatic resolver.** Asking the lattice to pick among a $`\top`$ frontier raises `NonExecutableBoundaryError`. A critic, a human, or a new dominating write has to do that.
- **Finite writers.** A clock wider than the declared writer bound is refused. Retired writers are not garbage-collected here.
- **Exact clocks, exact strings.** No embedding distance, no probabilistic merge, no last-write-wins.
- **The Lean file proves the algebra, not a deployment.** `proof.lean` is core Lean 4 (no Mathlib). It proves commutativity, idempotence, and associativity of `join` on any rank-bounded strict partial order. It does not prove networking, signatures, or key extraction.

## Executable Witness

`machine.py` checks that:

1. All $`24`$ delivery orders of four gossip events fold to the same SHA-256 root prefix `10a232cafabedc95`.
2. A causal update $`25C \prec 30C`$ reads as `VAL(30C)`, with the stale write absent.
3. A concurrent write `18C` joins that update to `TOP(18C, 30C)`.
4. An independent key is unchanged by the conflict.
5. Replaying a delivered event does not move the root.
6. Join on three partial stores is commutative and associative.
7. Every dropped claim in the witness sits strictly under a surviving claim.
8. Resolving `TOP` without a strictly dominating write is refused. A dominating write collapses it to one `VAL`.

## Lean Verification

`proof.lean` (core Lean 4, zero `sorry`) proves, for a rank-bounded strict order:

- `exists_maximal_above`
- `join_assoc_left`
- `join_comm`
- `join_idem`
- `join_assoc`

Kernel-checked with Lean 4.37.1.

## References

- L. Lamport, *Time, Clocks, and the Ordering of Events in a Distributed System*, CACM 21 (1978).
- F. Mattern, *Virtual Time and Global States of Distributed Systems*, in Parallel and Distributed Algorithms (1989).
- M. Shapiro, N. Preguiça, C. Baquero, M. Zawirski, *A comprehensive study of Convergent and Commutative Replicated Data Types*, INRIA RR-7506 (2011).
- G. Birkhoff, *Rings of sets*, Duke Mathematical Journal 3 (1937).
