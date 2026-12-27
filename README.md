# machines

**Formalizations of theoretical, computational, discovery, and physical machines — one machine per folder.**

Every directory in [`machines/`](machines) holds a self-contained formalization of one machine:
- **`FORMALIZATION.md`** — canonical mathematical definition ($`M = \langle \dots \rangle`$), formalization tier, faithfulness boundary, and citations.
- **`MANIFEST.md`** — human-interpretable explanation structured around fundamentals (`[0.25] First Principles`, `[0.25] Brute Fact`, `[0.50] Abstraction`, plus a Feynman self-test).
- **`machine.py`** — zero-dependency, strictly typed **Python 3** formalization implementing [`common/protocol.py`](common/protocol.py) and an executable `selftest()` over canonical mathematical witnesses.

See [`SPEC.md`](SPEC.md) for the repository contract and the full rationale for `%spec.common_language.choice` (why **Python 3 stdlib + paired Markdown** rather than Markdown alone or Lean 4).

## Quickstart

```sh
python3 check.py --selftest          # Python 3.10+, standard library only
python3 check.py --list              # List all 24 machines and tiers
python3 check.py --machine pslq-machine
```

## Catalogue (24 Machines)

### Tier 1 — `executable` (Exact Semantics in Code, Up to Finite RAM/Time)

| Folder | Machine | Year | Category | Executable Witness |
|---|---|---|---|---|
| [`machines/analytical-engine`](machines/analytical-engine) | Babbage's Analytical Engine | 1837 | foundational | Run-Up Lever $`7!=5040`$; Lovelace Note G $`B_2, B_4, B_6`$ (45+ digits) |
| [`machines/ski-combinator-machine`](machines/ski-combinator-machine) | SKI Combinator Machine | 1924 | foundational | $`S\,K\,K\,x = x`$; pure SKI Church arithmetic ($`2+3=5`$, $`3\times 4=12`$) |
| [`machines/turing-machine`](machines/turing-machine) | Turing Machine | 1936 | foundational | Lin–Rado $`\text{BB}(3)`$ champions ($`S(3)=21`$, $`\Sigma(3)=6`$); unary $`3+4=7`$ |
| [`machines/von-neumann-architecture`](machines/von-neumann-architecture) | von Neumann Stored-Program Machine | 1945 | foundational | $`5!=120`$ & self-modifying instruction patch in unified memory |
| [`machines/von-neumann-universal-constructor`](machines/von-neumann-universal-constructor) | von Neumann 29-State Universal Constructor | 1948 | foundational | 29 states: wire propagation, confluent AND/fan-out, $`U \to O_E^{(0)}`$ synthesis |
| [`machines/minsky-counter-machine`](machines/minsky-counter-machine) | Minsky Two-Counter Machine | 1961 | foundational | 2-counter doubling & Gödel prime-exponent step ($`72 \to 108`$) |
| [`machines/alternating-turing-machine`](machines/alternating-turing-machine) | Alternating Turing Machine | 1976 | foundational | TQBF AND/OR alternation across $`\forall\exists`$, $`\exists\forall`$, $`\exists\forall\exists`$, $`\forall\exists\forall`$ |
| [`machines/boltzmann-machine`](machines/boltzmann-machine) | Boltzmann Machine | 1985 | stochastic | Exact $`Z`$, Gibbs MCMC convergence, CD-1 RBM parity learning |
| [`machines/quantum-turing-machine`](machines/quantum-turing-machine) | Quantum Turing Machine | 1985 | quantum-relativistic | Unitarity $`U^\dagger U = I`$, Deutsch 1-query oracle, Hadamard quantum walk |
| [`machines/graffiti-conjecture-machine`](machines/graffiti-conjecture-machine) | Graffiti / TxGraffiti Conjecture Machine | 1986 | discovery | Dalmatian heuristic discovers $`\gamma \le \alpha, \mu`$ and $`\alpha \ge R(G)`$ |
| [`machines/ctc-computer`](machines/ctc-computer) | Closed Timelike Curve (CTC) Computer | 1991 | quantum-relativistic | Grandfather paradox fixed point $`(0.5, 0.5)`$; 1-loop 4-var SAT fixed point |
| [`machines/pslq-machine`](machines/pslq-machine) | PSLQ Integer-Relation Machine | 1992 | discovery | Recovers $`\text{minpoly}(\sqrt{2}+\sqrt{3})`$ & rediscovers BBP formula for $`\pi`$ |
| [`machines/hr-theory-formation`](machines/hr-theory-formation) | HR (Hardy–Ramanujan) Theory Formation | 1999 | discovery | Invents $`\tau`$, primes, refactorable numbers (A033950) & `odd_tau <=> square` |
| [`machines/postselected-quantum-machine`](machines/postselected-quantum-machine) | Postselected Quantum Machine ($`\text{PostBQP}`$) | 2005 | quantum-relativistic | Aaronson majority gadget separates $`s=9`$ vs $`s=7`$ vs $`s=8`$ ($`N=16`$) |
| [`machines/ramanujan-machine`](machines/ramanujan-machine) | Ramanujan Machine | 2019 | discovery | MITM rediscovers Lambert $`4/\pi`$ & Euler $`e`$ ($`\gt 25`$ digits); Apéry $`\zeta(3)`$ |
| [`machines/ai-feynman`](machines/ai-feynman) | AI Feynman Symbolic Discovery Machine | 2020 | discovery | Rediscovers $`K = \frac{1}{2} m v^2`$ (Buckingham $`\Pi`$) & $`F = G m_1 m_2 / r^2`$ |
| [`machines/evolutionary-program-search`](machines/evolutionary-program-search) | Evolutionary Program-Search (FunSearch / AlphaEvolve) | 2023 | discovery | Multi-island search evolves optimal 20-point cap set in $`\mathbb{F}_3^4`$ |

### Tier 2 — `bounded` (Formal Spec + Executable Over Computable / Bounded Fragments)

| Folder | Machine | Year | Category | Boundary Enforced |
|---|---|---|---|---|
| [`machines/oracle-machine`](machines/oracle-machine) | Oracle Machine | 1939 | hypercomputation-logic | Relativized computable oracles run; Halting oracle $`0'`$ raises `NonExecutableBoundaryError` |
| [`machines/blum-shub-smale-machine`](machines/blum-shub-smale-machine) | Blum–Shub–Smale (BSS) Machine | 1989 | hypercomputation-logic | Exact over $`\mathbb{Q}`$ ($`\sqrt{2}`$, Mandelbrot); uncomputable $`\mathbb{R}`$ zero-test raises `NonExecutableBoundaryError` |
| [`machines/godel-machine`](machines/godel-machine) | Gödel Machine | 2003 | hypercomputation-logic | Sound proof kernel rejects forged rewrite & commits provably optimal $`U: 11/4 \to 9/2`$ |
| [`machines/ledger-machine`](machines/ledger-machine) | Ledger Machine (Chain-Agnostic Blockchain) | 2008 | foundational | Toy 11-bit group, order given not agreed; coins, accounts & hidden amounts share one step; dropping any of its 3 laws admits an attack |

### Tier 3 — `spec-only` (Formal Mathematical Definitions — Hypercomputational / Physical Idealizations)

| Folder | Machine | Year | Category | Witness & Boundary |
|---|---|---|---|---|
| [`machines/carnot-engine`](machines/carnot-engine) | Carnot Engine | 1824 | thermodynamic | 4-stroke ideal cycle: $`\Delta U=0`$, $`\Delta S_{\text{univ}}=0`$, $`\eta = 1 - T_C/T_H`$ |
| [`machines/szilard-engine`](machines/szilard-engine) | Szilárd Engine (1-Bit Information Engine) | 1929 | thermodynamic | $`W = k_B T \ln 2`$ & Landauer erasure balance $`W_{\text{net}} \le 0`$ |
| [`machines/infinite-time-turing-machine`](machines/infinite-time-turing-machine) | Infinite-Time Turing Machine (ITTM) | 2000 | hypercomputation-logic | Periodic $`\omega`$-$`\limsup`$ & finite halting decision; non-periodic transfinite run raises `NonExecutableBoundaryError` |

## Companion Repositories

- [`wetwarehq/problems`](https://github.com/wetwarehq/problems) — the problem space of Wetware (Ramón Casares's Problem Theory).
