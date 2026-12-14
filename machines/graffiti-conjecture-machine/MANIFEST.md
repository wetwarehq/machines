# Graffiti / TxGraffiti Conjecture Machine — Manifest

An automated graph-theory conjecture generator that tests thousands of candidate inequalities across a zoo of graphs and throws away every boring or redundant one until only sharp, surprising theorems survive.

## First Principles (25%)

Generating *true* inequalities on a small database of graphs is trivial — and useless. If $`\gamma(G) \le \alpha(G)`$ (domination $`\le`$ independence) holds for every graph, then $`\gamma(G) \le \alpha(G) + 1`$, $`\gamma(G) \le n`$, and $`\gamma(G) \le 100 n^2`$ also hold, burying any real insight under a mountain of garbage.

Siemion Fajtlowicz (1986) realized that the bottleneck in mathematical conjecturing is **not generation — it is ruthless pruning**. His **Dalmatian heuristic** asks two strict questions of every candidate upper bound $`f(G) \le h(G)`$:
1. **Is it true everywhere in the database $`\mathcal{G}`$?** (One counterexample kills it.)
2. **Is it sharp *and* non-dominated?** It must hit exact equality $`f(G) = h(G)`$ on at least one graph, *and* beat every previously accepted bound on at least one graph in $`\mathcal{G}`$.

## Brute Fact (25%)

- **Primitives:** a curated database of finite simple graphs $`\mathcal{G}`$, a library of exact graph invariants $`\mathcal{I}`$ (order $`n`$, degrees $`\delta, \Delta`$, independence number $`\alpha`$, domination number $`\gamma`$, matching number $`\mu`$, Havel–Hakimi residue $`R`$), candidate bound expressions $`\mathcal{H}`$, and the Dalmatian filter.
- **Concrete run (`machine.py`):** Evaluates exact invariants across a 10-graph corpus ($`K_3, K_4, C_4, C_5, C_6, P_4, P_5, K_{1,4}, K_{2,3}`$, plus prism/house graphs) and runs Dalmatian pruning:
  - Upper bounds on domination $`\gamma`$: automatically discovers **$`\gamma(G) \le \alpha(G)`$** and **$`\gamma(G) \le \mu(G)`$**, while pruning the dominated trivial bound $`\gamma(G) \le n`$.
  - Lower bounds on independence $`\alpha`$: automatically rediscovers Fajtlowicz's famous **Residue Conjecture $`\alpha(G) \ge R(G)`$** (later proved by Favaron, Mahéo & Saclé), while pruning the dominated trivial bound $`\alpha(G) \ge 1`$.
- **Hard boundary:** Every output is an **empirical conjecture over $`\mathcal{G}`$**, never a proof. A bound can survive a 10-graph database and collapse on the 11th graph — which is why Graffiti operates in an adversarial loop with human mathematicians who hunt for counterexamples and feed them back into $`\mathcal{G}`$.

## Abstraction (50%)

**Core lens — Conjecture Discovery as Pareto-Frontier Geometry over Counterexamples:** View every candidate upper bound $`h`$ as a vector of values $`(h(G_1), \dots, h(G_m))`$ evaluated across your graph database. All true bounds sit above the target vector $`f`$. The Dalmatian heuristic keeps **only the Pareto-undominated lower envelope** of valid bounds that actually touch $`f`$ on some graph!

- **Why the database $`\mathcal{G}`$ is a weapon, not a passive dataset:** Every new counterexample graph $`G^*`$ you add to $`\mathcal{G}`$ acts as a **killing plane** in hypothesis space:
  - If $`G^*`$ violates a false conjecture, that conjecture dies immediately.
  - Even if $`G^*`$ is extreme in a new direction, it forces new tight bounds to surface on the Pareto frontier.
  A small, *pathologically diverse* corpus (stars, cycles, cliques, bipartite graphs, snarks, Petersen) prunes vastly better than 10,000 random Erdős–Rényi graphs that all look alike.
- **What it subsumes:** Explains Fajtlowicz's original Graffiti, Randy Davila's modern `TxGraffiti` (which uses linear programming to synthesize sharp linear inequalities), and more broadly any **CEGIS / counterexample-guided discovery loop** where empirical tightness guides formal proof search.
- **Counterexample (what is *not* Graffiti):** Running least-squares linear regression to predict $`\alpha(G) \approx 0.41 n - 0.12 \delta + 0.8`$. Regression minimizes *average* error and violates the inequality on half the graphs; Graffiti demands **universal truth** ($`\forall G \in \mathcal{G}`$) plus **exact tightness** ($`\exists G: f(G) = h(G)`$).
- **What you can predict:** If you restrict $`\mathcal{G}`$ to only trees, Graffiti will conjecture bounds that exploit bipartiteness (like $`\alpha \ge n/2`$) which immediately shatter the moment you add a single triangle $`K_3`$ to $`\mathcal{G}`$.

## Feynman Check

- **Without jargon:** Test simple math inequalities on a zoo of tricky graphs and throw out every one that fails a graph, never touches equality, or is strictly looser than an inequality you already kept.
- **Example vs. counterexample:** Keeping $`\alpha(G) \ge R(G)`$ and pruning $`\alpha(G) \ge 1`$ (Dalmatian frontier) vs. fitting an average-case regression line $`\alpha \approx 0.4n`$ (fails universality and tightness).
- **What breaks it:** A biased graph zoo (missing odd cycles or stars) lets false "theorems" survive until a mathematician hands the machine one counterexample.
