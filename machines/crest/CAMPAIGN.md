# Campaign Report: Crest Novelty Extensions

**Frontier:** `machines/crest/` (`wetwarehq/machines#2`)  
**Status:** ALL LANES EXECUTABLE & KERNEL-CHECKED  

---

### Lane 1 (`alpha`): Monotone Canonical Key Quotient
- **Rule:** Monotone union-find equivalence relation $E_1 \sqcup E_2 = \text{closure}(E_1 \cup E_2)$.
- **Proof / Check:** Associative & commutative across all alias orders. Merging keys coarsens cells without splitting them.

### Lane 2 (`top`): Bounded Conflict Storage Split
- **Rule:** Lossless CAS split: hot slice is lex-min $W$ of maximal antichain; cold store holds full preimages $(v, vc)$ under content-addressed SHA-256 keys.
- **Proof / Check:** $\text{inflate} \circ \text{compact} = \text{id}$. 24 arrival orders and 81 split permutations converge to identical root (`00cb6a7b067dabc0`) and edge (`0c80849e2161`).

### Lane 3 (`orb`): Gated Epoch-Stamped Retirement Barrier
- **Boundary:** Dynamic vector clock GC without synchrony is **UNPROVABLE** (verified via `orb-witness.mjs`: coordinate dropping changes causal dominance).
- **Rule:** Gated epoch barrier; active writer set is fixed per epoch. Out-of-epoch writes are strictly refused with `NonExecutableBoundaryError`.
