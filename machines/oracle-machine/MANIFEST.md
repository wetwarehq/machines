# Oracle Machine — Manifest

A Turing machine fitted with a magic "phone-a-friend" button: it writes a question on a special tape, presses `QUERY`, and in **one clock tick** receives a guaranteed `YES` or `NO` from an external black box $`O`$ — even if $`O`$ solves an impossible problem.

## First Principles (25%)

In 1936 Alan Turing proved the Halting Problem is uncomputable. Three years later (1939), he asked a deeper structural question: **are all uncomputable problems equally impossible, or do they form a hierarchy where some impossible problems are strictly harder than others?**

To measure *relative* difficulty ("if you magically handed me a solver for problem $`B`$, could I then solve problem $`A`$?"), you can't use an ordinary Turing machine — it can't call $`B`$ as a subroutine if $`B`$ isn't computable. So Turing added one minimal primitive: a **query tape** and three control states (`q_query`, `q_yes`, `q_no`) wired to an arbitrary set $`O \subseteq \Sigma^*`$. That single addition defines **Turing reducibility** ($`A \le_T B`$) and turns computability from a flat binary ("computable vs. not") into an infinite landscape of **Turing degrees**.

## Brute Fact (25%)

- **Primitives:** a standard Turing machine augmented with a query tape, three oracle states $`\{q_{\text{query}}, q_{\text{yes}}, q_{\text{no}}\}`$, and a pluggable membership predicate $`O : \Sigma^* \to \{\text{True}, \text{False}\}`$.
- **Concrete run (`machine.py`):**
  - **Relativized execution:** the *exact same* oracle-machine program loops over `{2..20}`, queries its plug-in oracle `19` times, and counts matches — returning `8` when plugged into a **primality oracle** and `3` (`4, 9, 16`) when plugged into a **perfect-square oracle**.
  - **Uncomputable boundary (`bounded` tier):** plugging in `UncomputableOracle("Halting Problem (HALT)", turing_degree="0'")` cleanly raises `NonExecutableBoundaryError` on the very first query transition.
- **Hard boundary:** The machine executes faithfully for any *computable* oracle $`O`$ (useful for measuring query complexity and subroutine separation). For an uncomputable oracle like $`0'`$, $`M^O`$ is a mathematical comparison instrument, not physically runnable hardware.

## Abstraction (50%)

**Core lens — Computation as a Higher-Order Functional ($`O \mapsto M^O`$):** An oracle machine is not one fixed computer; it is a **parameterized machine schema** that maps an arbitrary problem $`O`$ to the entire world of problems solvable *relative to* $`O`$.

- **Two fundamental theorems unlocked by this lens:**
  1. **The Turing Jump ($`0 \lt 0' \lt 0'' \lt \cdots`$):** Even if you give a machine an oracle $`0'`$ for the ordinary Halting Problem, diagonalization still works *relative to* $`0'`$ — so $`M^{0'}`$ cannot solve the halting problem for $`0'`$-oracle machines ($`0''`$). Uncomputability is an endless ladder, not a single wall!
  2. **The Relativization Barrier (Baker–Gill–Solovay, 1975):** There exists an oracle $`A`$ where $`\text{P}^A = \text{NP}^A`$ (e.g., $`A = \text{TQBF}`$) and another oracle $`B`$ where $`\text{P}^B \ne \text{NP}^B`$. **Immediate consequence:** *no* proof technique that treats machines purely as black boxes (like standard diagonalization or simulation) can *ever* resolve $`\text{P}`$ vs. $`\text{NP}`$ — because any such proof would work identically with every oracle $`O`$ attached, contradicting the existence of both $`A`$ and $`B`$!
- **What it subsumes:** Explains Turing reductions, the Arithmetic Hierarchy ($`\Sigma_n^0, \Pi_n^0`$), the Polynomial Hierarchy ($`\Sigma_2^P = \text{NP}^{\text{NP}}`$), and modern **query complexity** (counting how many calls to a black-box function an algorithm needs, as in Deutsch/Grover quantum oracles).
- **Counterexample (what is *not* an oracle call):** Calling a normal library function you wrote yourself in Python (unless you intentionally hide its internals to count queries). In computability theory, if $`O`$ is computable, $`M^O`$ has the exact same *computability* power as $`M`$ — only query count or complexity changes; true jump in computability requires an *uncomputable* $`O`$.
- **What you can predict:** Whenever someone claims a short diagonalization proof that $`\text{P} \ne \text{NP}`$, ask: *"Does your proof still go through if every machine gets a magic oracle $`A`$?"* If yes, the proof is guaranteed to be flawed by Baker–Gill–Solovay.

## Feynman Check

- **Without jargon:** A computer with a "phone-a-friend" button that answers membership in some set $`O`$ in one tick — letting us map which hard problems reduce to which other hard problems, and showing which proof methods can't crack $`\text{P}`$ vs. $`\text{NP}`$.
- **Example vs. counterexample:** Swapping a prime oracle for a square oracle inside the same program (`8` vs. `3` hits on `2..20`), or using $`A`$/$`B`$ to block black-box $`\text{P} \ne \text{NP}`$ proofs, vs. pretending a physical computer can actually execute $`0'`$.
- **What breaks it:** An oracle for $`0'`$ still can't answer its own halting problem ($`0''`$), and you can never run an uncomputable oracle on real hardware.
