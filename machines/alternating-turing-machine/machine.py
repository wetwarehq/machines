"""Formalization of the Chandra-Kozen-Stockmeyer Alternating Turing Machine (1976)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="alternating-turing-machine",
    name="Alternating Turing Machine",
    year=1976,
    authors=("Ashok K. Chandra", "Dexter C. Kozen", "Larry J. Stockmeyer"),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <Q_exists, Q_forall, Q_acc, Q_rej, delta> evaluated over AND/OR configuration trees",
    complexity_or_power="AP = PSPACE; k-alternation polynomial time defines Sigma_k^P / Pi_k^P (PH)",
    faithfulness_boundary="Exact AND/OR game-tree semantics on bounded-depth computation trees (exponential classical time).",
    references=(
        "Chandra, Kozen & Stockmeyer (1981/1976), Alternation, JACM 28(1):114-133",
    ),
)


class Mode(str, Enum):
    EXISTS = "exists"
    FORALL = "forall"
    ACCEPT = "accept"
    REJECT = "reject"


@dataclass(frozen=True)
class ATMConfig:
    state: str
    tape: tuple[str, ...]
    head: int


@dataclass(frozen=True)
class AlternatingTM:
    modes: dict[str, Mode]
    transitions: Callable[[ATMConfig], tuple[ATMConfig, ...]]

    def accepts(self, start: ATMConfig, max_depth: int = 64) -> bool:
        memo: dict[tuple[ATMConfig, int], bool] = {}

        def eval_cfg(cfg: ATMConfig, depth: int) -> bool:
            key = (cfg, depth)
            if key in memo:
                return memo[key]
            mode = self.modes[cfg.state]
            if mode == Mode.ACCEPT:
                return True
            if mode == Mode.REJECT:
                return False
            if depth >= max_depth:
                return False
            children = self.transitions(cfg)
            if mode == Mode.EXISTS:
                res = any(eval_cfg(ch, depth + 1) for ch in children)
            elif mode == Mode.FORALL:
                res = all(eval_cfg(ch, depth + 1) for ch in children)
            else:
                raise ValueError(f"Unknown mode: {mode}")
            memo[key] = res
            return res

        return eval_cfg(start, 0)


def make_tqbf_atm(
    quantifiers: tuple[str, ...],  # tuple of "E" or "A"
    predicate: Callable[[tuple[bool, ...]], bool],
) -> tuple[AlternatingTM, ATMConfig]:
    """Construct an ATM deciding Q_0 x_0 Q_1 x_1 ... predicate(x_0, ..., x_{n-1})."""
    n = len(quantifiers)
    modes: dict[str, Mode] = {"ACC": Mode.ACCEPT, "REJ": Mode.REJECT}
    for i, q in enumerate(quantifiers):
        modes[f"Q{i}"] = Mode.EXISTS if q == "E" else Mode.FORALL
    modes["EVAL"] = Mode.EXISTS

    def delta(cfg: ATMConfig) -> tuple[ATMConfig, ...]:
        if cfg.state == "EVAL":
            bits = tuple(sym == "1" for sym in cfg.tape)
            nxt = "ACC" if predicate(bits) else "REJ"
            return (ATMConfig(nxt, cfg.tape, cfg.head),)
        idx = int(cfg.state[1:])
        nxt_state = f"Q{idx + 1}" if idx + 1 < n else "EVAL"
        out: list[ATMConfig] = []
        for bit in ("0", "1"):
            tape_list = list(cfg.tape)
            tape_list[idx] = bit
            out.append(ATMConfig(nxt_state, tuple(tape_list), idx + 1))
        return tuple(out)

    atm = AlternatingTM(modes=modes, transitions=delta)
    start = ATMConfig("Q0" if n > 0 else "EVAL", ("_",) * n, 0)
    return atm, start


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: forall x0 exists x1. (x0 XOR x1) -> TRUE
    atm1, s1 = make_tqbf_atm(("A", "E"), lambda x: x[0] != x[1])
    assert atm1.accepts(s1) is True
    checks += 1

    # Witness 2: exists x0 forall x1. (x0 XOR x1) -> FALSE
    atm2, s2 = make_tqbf_atm(("E", "A"), lambda x: x[0] != x[1])
    assert atm2.accepts(s2) is False
    checks += 1

    # Witness 3: exists x0 forall x1 exists x2. ((x0 or x1) and (x1 XOR x2)) -> TRUE (choose x0=True, x2=!x1)
    atm3, s3 = make_tqbf_atm(("E", "A", "E"), lambda x: (x[0] or x[1]) and (x[1] != x[2]))
    assert atm3.accepts(s3) is True
    checks += 1

    # Witness 4: forall x0 exists x1 forall x2. ((x0 or x1) and (x1 XOR x2)) -> FALSE
    atm4, s4 = make_tqbf_atm(("A", "E", "A"), lambda x: (x[0] or x[1]) and (x[1] != x[2]))
    assert atm4.accepts(s4) is False
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="TQBF alternation verified across 4 quantified formulas (A/E/EAE/AEA)",
    )
