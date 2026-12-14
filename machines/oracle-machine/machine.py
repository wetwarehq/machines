"""Formalization of Alan Turing's Oracle Machine (1939)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    NonExecutableBoundaryError,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="oracle-machine",
    name="Oracle Machine",
    year=1939,
    authors=("Alan M. Turing",),
    category=MachineCategory.HYPERCOMPUTATION_LOGIC,
    tier=FormalizationTier.BOUNDED,
    formalism="M^O = <Q, delta, q_query, q_yes, q_no> parameterized by O : Sigma* -> Bool",
    complexity_or_power="Relativized computability (Turing degrees, arithmetic hierarchy, Baker-Gill-Solovay)",
    faithfulness_boundary="Exact execution for computable oracles; uncomputable oracles (e.g., Halting 0') raise NonExecutableBoundaryError.",
    references=(
        "Turing (1939), Systems of Logic Based on Ordinals, Proc. LMS s2-45:161-228",
        "Baker, Gill & Solovay (1975), Relativizations of the P =? NP Question, SIAM J. Comput. 4(4)",
    ),
)

OracleFn = Callable[[str], bool]


@dataclass(frozen=True)
class UncomputableOracle:
    """Explicit specification marker for a non-computable oracle set (e.g. Halting set 0')."""

    name: str
    turing_degree: str

    def __call__(self, query: str) -> bool:
        raise NonExecutableBoundaryError(
            f"Cannot execute query {query!r} against uncomputable oracle {self.name!r} (degree {self.turing_degree})."
        )


@dataclass
class OracleRunResult:
    accepted: bool
    output: str
    queries: int
    steps: int


@dataclass(frozen=True)
class OracleMachine:
    """Parameterized oracle machine with explicit query state transitions."""

    initial_state: str
    halt_states: frozenset[str]
    query_state: str
    yes_state: str
    no_state: str
    # Transition returns (next_state, next_work_mem, next_query_str)
    transition: Callable[[str, dict, str], tuple[str, dict, str]]

    def run(self, oracle: OracleFn, initial_mem: dict, max_steps: int = 10_000) -> OracleRunResult:
        state = self.initial_state
        mem = dict(initial_mem)
        query_tape = ""
        queries = 0
        for step in range(max_steps):
            if state in self.halt_states:
                return OracleRunResult(True, str(mem.get("out", "")), queries, step)
            if state == self.query_state:
                queries += 1
                ans = oracle(query_tape)
                state = self.yes_state if ans else self.no_state
                continue
            state, mem, query_tape = self.transition(state, mem, query_tape)
        return OracleRunResult(False, str(mem.get("out", "")), queries, max_steps)


def range_oracle_counter() -> OracleMachine:
    """A single oracle machine M^O that counts |{k in [lo, hi] : str(k) in O}|."""

    def delta(state: str, mem: dict, q: str) -> tuple[str, dict, str]:
        if state == "START":
            mem["cur"] = mem["lo"]
            mem["count"] = 0
            return "LOOP", mem, ""
        if state == "LOOP":
            if mem["cur"] > mem["hi"]:
                mem["out"] = mem["count"]
                return "HALT", mem, ""
            return "QUERY", mem, str(mem["cur"])
        if state == "YES":
            mem["count"] += 1
            mem["cur"] += 1
            return "LOOP", mem, ""
        if state == "NO":
            mem["cur"] += 1
            return "LOOP", mem, ""
        raise ValueError(f"Unknown state: {state}")

    return OracleMachine(
        initial_state="START",
        halt_states=frozenset({"HALT"}),
        query_state="QUERY",
        yes_state="YES",
        no_state="NO",
        transition=delta,
    )


def _is_prime(s: str) -> bool:
    n = int(s)
    if n < 2:
        return False
    return all(n % d != 0 for d in range(2, int(n**0.5) + 1))


def _is_square(s: str) -> bool:
    n = int(s)
    r = int(n**0.5)
    return r * r == n


def selftest() -> SelftestReport:
    checks = 0
    m = range_oracle_counter()

    # Witness 1: Same machine relativized to two computable oracles on [2, 20]
    res_p = m.run(_is_prime, {"lo": 2, "hi": 20})
    assert res_p.accepted and res_p.output == "8" and res_p.queries == 19
    checks += 1

    res_sq = m.run(_is_square, {"lo": 2, "hi": 20})
    assert res_sq.accepted and res_sq.output == "3" and res_sq.queries == 19  # 4, 9, 16
    checks += 1

    # Witness 2: Uncomputable Halting oracle 0' cleanly hits NonExecutableBoundaryError
    halting_oracle = UncomputableOracle(name="Halting Problem (HALT)", turing_degree="0'")
    caught = False
    try:
        m.run(halting_oracle, {"lo": 1, "hi": 3})
    except NonExecutableBoundaryError:
        caught = True
    assert caught, "Expected NonExecutableBoundaryError for uncomputable oracle 0'"
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="Relativized M^O verified (primes=8, squares=3 on [2..20]); 0' Halting oracle boundary enforced",
    )
