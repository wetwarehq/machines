# Graffiti / TxGraffiti Conjecture Machine

- **Slug:** `graffiti-conjecture-machine`
- **Year:** 1986
- **Authors:** Siemion Fajtlowicz; Randy Davila (`TxGraffiti`)
- **Category:** `discovery`
- **Formalization Tier:** `executable`
- **Computability Power:** Automated mathematical conjecture generator in graph theory using the **Dalmatian heuristic**.

## Formal Definition

A Graffiti / TxGraffiti machine is a tuple:

```math
M = \langle \mathcal{G}, \mathcal{I}, \mathcal{H}, \text{Dalmatian} \rangle
```

where:
- $`\mathcal{G}`$ is a curated database of finite simple graphs;
- $`\mathcal{I} = \{f_1, \dots, f_k\}`$ is a set of exact graph invariants ($`f_i : \mathcal{G} \to \mathbb{R}`$, e.g. independence number $`\alpha`$, domination number $`\gamma`$, matching number $`\mu`$, residue $`R`$, order $`n`$, min/max degree $`\delta, \Delta`$);
- $`\mathcal{H}`$ is a family of candidate upper/lower bound expressions (linear/rational combinations of invariants);
- **Dalmatian heuristic (Fajtlowicz):** among all candidate inequalities $`f(G) \le h(G)`$ that hold for every $`G \in \mathcal{G}`$, keep only those that are **sharp** (attaining equality on at least one $`G \in \mathcal{G}`$) and **non-dominated** (strictly better than all previously accepted conjectures on at least one $`G \in \mathcal{G}`$).

## Faithfulness Boundary

Exact graph-invariant computation on small graphs plus exact implementation of Fajtlowicz's **Dalmatian heuristic** (truth on all database graphs + sharpness + non-dominance pruning). Outputs are empirical conjectures over $`\mathcal{G}`$ until proven mathematically.

## Executable Witness

`machine.py` computes exact invariants ($`\alpha, \gamma, \mu, R`$, order $`n`$, minimum degree $`\delta`$, maximum degree $`\Delta`$) across a diverse 10-graph corpus ($`K_3, K_4, C_4, C_5, C_6, P_4, P_5, K_{1,4}, K_{2,3}`$, Petersen-like / house / prism graphs) and runs the Dalmatian conjecture generator, automatically discovering and pruning sharp classical bounds including:
- $`\gamma(G) \le \alpha(G)`$ (domination $`\le`$ independence)
- $`\gamma(G) \le \mu(G)`$ (domination $`\le`$ matching number on connected graphs with $`n \ge 2`$)
- $`\alpha(G) \ge R(G)`$ (Fajtlowicz's famous **Residue Conjecture**, later proved by Favaron, Mahéo & Saclé!).

## References

- S. Fajtlowicz, *On Conjectures of Graffiti*, Discrete Mathematics 72 (1988), 113–118.
- R. Davila, *Automated Conjecturing in Mathematics with TxGraffiti*, arXiv:2409.19379 (2024).
