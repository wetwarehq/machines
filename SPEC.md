# Formalization Specification & Common Language Choice

This document defines the repository contract for `wetwarehq/machines` and explains `%spec.common_language.choice` — specifically why **Python 3 (standard library only, strictly typed) paired with Markdown** was chosen as the common formalization format, and why **Markdown alone** was not.

---

## 1. Repository Contract (1 Machine per Folder)

Every machine lives in its own directory `machines/<slug>/` and MUST contain three paired artifacts:

1. **`FORMALIZATION.md`** — Human-readable mathematical specification:
   - Canonical tuple / structural definition ($`M = \langle \dots \rangle`$)
   - Formalization tier (`executable`, `bounded`, or `spec-only`)
   - Computability / complexity class or physical law
   - `## Formal Definition`, `## Faithfulness Boundary`, and `## Executable Witness`
   - Primary citations
2. **`MANIFEST.md`** — Human-interpretable fundamentals explanation:
   - `## First Principles (25%)` — irreducible physical/logical derivation (phenomenon first)
   - `## Brute Fact (25%)` — primitives, concrete executable witness numbers, and hard boundary
   - `## Abstraction (50%)` — generalizing mental model, equivalence class, counterexample, and predictions
   - `## Feynman Check` — jargon-free self-test
3. **`machine.py`** — Executable / type-annotated formalization in **Python 3.10+ (standard library only)** exporting:
   - `SPEC: MachineSpec` — validated metadata record matching `common/protocol.py`
   - Immutable state/configuration structures (`@dataclass(frozen=True)`) and transition/evaluation operators
   - Explicit `NonExecutableBoundaryError` guards wherever a theoretical model crosses an uncomputability or physical idealization boundary
   - `selftest() -> SelftestReport` — self-contained verification exercising canonical mathematical witnesses

The root verifier `python3 check.py --selftest` checks every folder's schema, Markdown headings, and executable assertions in one command with zero third-party installs.

---

## 2. `%spec.common_language.choice` — Why Python 3 (stdlib) + Markdown, and Why Not Markdown Alone?

### Can Markdown be the common formalization language (`? Markdown`)?

**No — Markdown is a presentation layer, not a formal language.**

Markdown excels at one half of the problem: it renders mathematical notation natively on GitHub, covers *every* machine uniformly (including hypercomputers like Infinite-Time Turing Machines and physical idealizations like the Carnot Engine), and requires zero tooling to read.

However, **pure Markdown cannot verify itself**:
- A sign error in a unitary matrix, a missing state transition in a 29-state cellular automaton, a broken fixed-point equation for a CTC computer, or an invalid combinator reduction silently looks plausible in prose and LaTeX.
- Without execution or type checking, a Markdown-only repo is an *encyclopedia*, not a *formalization repository*.

### Why Python 3 (Standard Library Only) as the Common Code Language?

Across the candidate executable/formal languages — **Markdown**, **Lean 4**, **Rust**, **TypeScript**, and **Python 3 (stdlib)** — Python 3 (stdlib) is the optimal common denominator for this repository:

- **Exact mathematical primitives built in (zero dependencies):**
  - Arbitrary-precision integers (`int`) for Minsky counters, Gödel encodings, and combinator Church numerals.
  - Arbitrary-precision rationals (`fractions.Fraction`) for exact Blum–Shub–Smale field arithmetic and dimensional-analysis nullspaces.
  - Arbitrary-precision decimals (`decimal.Decimal`) for 50-digit Analytical Engine columns and Ferguson–Bailey PSLQ integer-relation recovery (BBP formula for $`\pi`$).
  - Native `complex` numbers for Quantum Turing Machines, $`\text{PostBQP}`$, and CTC fixed-point density matrices.
  - Built-in `ast`, `dataclasses`, `typing`, and `enum` for Gödel Machine proof-checked AST rewrites and evolutionary program search.
- **Readable as executable pseudocode:** A transition function, combinator reducer, or Dalmatian conjecture filter in typed Python stays close to the mathematical notation in `FORMALIZATION.md`, making audits straightforward for mathematicians and engineers alike.
- **Consistent with the `wetwarehq` ecosystem:** Matches sibling formalization repositories (`wetwarehq/problems`, `wetwarehq/shards`), which verify every record via zero-dependency `python3 check.py --selftest`.
- **Honest tiering over non-computable boundaries:** Rather than pretending hypercomputers or physical engines are ordinary software, Python's explicit `FormalizationTier` (`executable` | `bounded` | `spec-only`) plus `NonExecutableBoundaryError` turns the computability frontier itself into typed, tested code.

### Why Not Lean 4 as the Primary Language (Yet)?

Lean 4 (+ Mathlib) is the gold standard for *mechanized mathematical proofs* — especially for Tier 3 models like Infinite-Time Turing Machines over transfinite ordinals or BSS machines over uncomputable $`\mathbb{R}`$. We did not make Lean 4 the mandatory baseline here because:
1. Mathlib introduces multi-gigabyte toolchain dependencies and slow build cycles that block lightweight verification.
2. Discovery engines (Ramanujan Machine MITM, PSLQ, Boltzmann Gibbs sampling, AI Feynman, FunSearch) are inherently numerical/algorithmic and map poorly to proof-kernel evaluation.

The architecture is **upgrade-compatible**: a future `proof.lean` file can be added alongside `FORMALIZATION.md` and `machine.py` inside any machine's folder without changing the folder layout or breaking `check.py`.

---

## 3. Summary Decision Matrix

- **Markdown (`FORMALIZATION.md`)** — *Role:* Universal mathematical specification & boundary documentation. *Verifiable?* Structural headings only.
- **Python 3 stdlib (`machine.py`)** — *Role:* Common executable formalization language & witness verifier. *Verifiable?* Yes — every machine runs deterministic witnesses via `python3 check.py --selftest`.
- **Lean 4 (optional future extension)** — *Role:* Optional mechanized theorems for Tier 2/3 proof obligations (`proof.lean`).
