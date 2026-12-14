# Alternating Turing Machine — Manifest

An Alternating Turing Machine turns computation into a two-player game: on some steps your player picks *any* move that wins, and on other steps an opponent forces you to win against *every* possible move.

## First Principles (25%)

An ordinary Turing machine follows one deterministic path. A nondeterministic Turing machine (NP) branches into many paths and wins if **at least one** path accepts — a pure one-player search ("does a winning witness exist?").

Many logical and strategic questions cannot be phrased as a single "exists." Chess asks: *does there exist* a move for White such that *for every* reply by Black, *there exists* a counter-move that wins? To compute that natively, a machine needs **both** logical quantifiers built into its control states:
- **Existential states ($`\exists`$ / OR):** accept if *any* child branch accepts.
- **Universal states ($`\forall`$ / AND):** accept only if *all* child branches accept.

## Brute Fact (25%)

- **Primitives:** a standard Turing tape and head, plus a split of control states into $`Q_\exists`$ (OR-nodes), $`Q_\forall`$ (AND-nodes), $`Q_{\text{acc}}`$ (`True`), and $`Q_{\text{rej}}`$ (`False`).
- **Concrete run (`machine.py`):** Deciding True Quantified Boolean Formulas (TQBF) directly via alternating states:
  - $`\forall x_0\,\exists x_1\,(x_0 \oplus x_1)`$ → **Accepts** (whatever bit the opponent picks for $`x_0`$, you pick $`x_1 = \neg x_0`$).
  - $`\exists x_1\,\forall x_0\,(x_0 \oplus x_1)`$ → **Rejects** (once you commit to $`x_1`$, the opponent picks $`x_0 = x_1`$ and wins).
  - $`\exists x_0\,\forall x_1\,\exists x_2\,((x_0 \lor x_1) \land (x_1 \oplus x_2))`$ → **Accepts** (pick $`x_0 = 1`$, then always reply $`x_2 = \neg x_1`$); flipping the quantifiers to $`\forall\exists\forall`$ → **Rejects**.
- **Hard boundary:** An ATM computes no *more* functions than a classical Turing machine (the halting problem is still undecidable). Simulating its AND/OR tree classically takes exponential time in tree depth, though only polynomial memory.

## Abstraction (50%)

**Core lens — Computation as an AND/OR Game Tree:** Every execution of an ATM is not a single line of states, nor a flat fan of guesses, but a **recursive game tree** whose internal nodes are labeled $`\lor`$ and $`\land`$ and whose leaves are truth values. Evaluating the machine means computing the minimax value of that tree.

- **The Space–Time Exchange Theorem ($`\text{AP} = \text{PSPACE}`$):** This is the deepest payoff of the abstraction. A polynomial-time ATM has exactly the same power as a deterministic Turing machine with polynomial *memory* (and exponential time). Why?
  - *Simulating ATM in PSPACE:* walk the AND/OR tree depth-first; you only ever keep one root-to-leaf path on the stack, reusing space across sibling branches.
  - *Simulating PSPACE in AP:* use Savitch-style midpoint guessing — "$`\exists`$ midpoint state $`m`$ such that $`\forall`$ halves (start $`\to m`$ and $`m \to`$ end), the half is reachable in $`T/2`$ steps." Each alternation halves the time, turning $`2^n`$ steps into $`O(n)`$ depth!
- **What it subsumes:**
  - Zero alternations, $`\exists`$ only $`\implies`$ **NP**; $`\forall`$ only $`\implies`$ **coNP**.
  - $`k`$ bounded alternations between $`\exists`$ and $`\forall`$ $`\implies`$ the **$`k`$-th level of the Polynomial Hierarchy ($`\Sigma_k^P, \Pi_k^P`$)**.
  - Unbounded polynomial alternations $`\implies`$ **PSPACE** (perfect-information bounded games, TQBF, protocol verification).
- **Counterexample (what is *not* an ATM):** A probabilistic (BPP) machine averages over branches instead of taking worst-case $`\forall`$ or best-case $`\exists`$. Against a random opponent, a blunder with 1% chance of refutation still wins 99% of the time; in an ATM's $`\forall`$-state, a single refuting branch kills the entire subtree.
- **What you can predict:** Anytime a problem reduces to "find a strategy that survives every adversarial counter-move over $`n`$ rounds," its natural home is an ATM / PSPACE, not NP.

## Feynman Check

- **Without jargon:** A computer that plays a two-player game against an adversary, branching on "I pick one" and "you try all."
- **Example vs. counterexample:** Winning strategy in $`n`$-move generalized chess (ATM / PSPACE) vs. checking a single Sudoku solution (pure $`\exists`$ / NP).
- **What breaks it:** Flipping quantifier order ($`\forall\exists`$ vs. $`\exists\forall`$) changes truth completely — who moves second holds the information advantage.
