# Oracle Machine

- **Slug:** `oracle-machine`
- **Year:** 1939
- **Author:** Alan M. Turing
- **Category:** `hypercomputation-logic`
- **Formalization Tier:** `bounded`
- **Computability Power:** Relativized computation $`\text{RE}^O`$; defines Turing reducibility ($`A \le_T B`$), Turing degrees, the arithmetic hierarchy, and relativization barriers ($`\text{P}^A = \text{NP}^A`$ vs. $`\text{P}^B \ne \text{NP}^B`$).

## Formal Definition

An Oracle Turing Machine $`M^O`$ augments a standard Turing machine with a dedicated **oracle query tape** and three special states $`\{q_{\text{query}}, q_{\text{yes}}, q_{\text{no}}\}`$ parameterized by an arbitrary language/set $`O \subseteq \Sigma^*`$:

```math
M^O = \langle Q, \Sigma, \Gamma, b, \delta, q_0, q_{\text{query}}, q_{\text{yes}}, q_{\text{no}}, F \rangle
```

Whenever $`M^O`$ enters $`q_{\text{query}}`$ with string $`w`$ on the query tape, it transitions **in a single step** to $`q_{\text{yes}}`$ if $`w \in O`$ and to $`q_{\text{no}}`$ otherwise.

## Faithfulness Boundary

`bounded`: The machine is formalized as a higher-order parameterized type `OracleMachine(oracle: Callable[[str], bool])`. Execution is **exact** for any computable oracle $`O`$ (e.g., primality, SAT, bounded arithmetic). Invoking an uncomputable oracle such as the Halting oracle $`0'`$ is represented explicitly via `UncomputableOracle` and raises `NonExecutableBoundaryError`.

## Executable Witness

`machine.py` verifies:
1. **Relativized execution:** the *exact same* oracle-machine program counts how many integers in $`\{2, \dots, 20\}`$ belong to its oracle $`O`$ — yielding $`8`$ when plugged into a **primality oracle** and $`4`$ when plugged into a **perfect-square oracle** — while tracking exact oracle query counts.
2. **Uncomputable boundary enforcement:** plugging in `UncomputableOracle("0' (Halting Problem)")` cleanly raises `NonExecutableBoundaryError` on the first query transition.

## References

- A. M. Turing, *Systems of Logic Based on Ordinals*, Proc. London Math. Soc. s2-45 (1939), 161–228.
- T. Baker, J. Gill & R. Solovay, *Relativizations of the $`\mathcal{P} =? \mathcal{NP}`$ Question*, SIAM J. Comput. 4(4) (1975), 431–442.
