"""Formalization of Alan Turing's deterministic single-tape Turing Machine (1936)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="turing-machine",
    name="Turing Machine",
    year=1936,
    authors=("Alan M. Turing",),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <Q, Sigma, Gamma, b, delta, q0, F> over sparse doubly-infinite tape Z -> Gamma",
    complexity_or_power="Turing-complete (defines recursively enumerable languages RE)",
    faithfulness_boundary="Exact semantics up to finite host memory and an explicit step bound.",
    references=(
        "Turing (1936), On Computable Numbers, Proc. LMS s2-42:230-265",
        "Lin & Rado (1965), Computer Studies of Turing Machine Problems, JACM 12(2)",
    ),
)

Move = int  # -1 (L), 0 (S), +1 (R)
Transition = tuple[str, str, Move]


@dataclass(frozen=True)
class Configuration:
    state: str
    tape: Mapping[int, str]
    head: int
    steps: int = 0

    def read(self, blank: str) -> str:
        return self.tape.get(self.head, blank)

    def non_blank_count(self, blank: str) -> int:
        return sum(1 for v in self.tape.values() if v != blank)


@dataclass(frozen=True)
class TuringMachine:
    states: frozenset[str]
    blank: str
    transitions: Mapping[tuple[str, str], Transition]
    initial_state: str
    halt_states: frozenset[str]

    def step(self, cfg: Configuration) -> tuple[Configuration, bool]:
        if cfg.state in self.halt_states:
            return cfg, True
        sym = cfg.read(self.blank)
        key = (cfg.state, sym)
        if key not in self.transitions:
            return cfg, True
        next_state, write_sym, move = self.transitions[key]
        if move not in (-1, 0, 1):
            raise ValueError(f"Invalid head move: {move}")
        new_tape = dict(cfg.tape)
        if write_sym == self.blank:
            new_tape.pop(cfg.head, None)
        else:
            new_tape[cfg.head] = write_sym
        next_cfg = Configuration(
            state=next_state,
            tape=new_tape,
            head=cfg.head + move,
            steps=cfg.steps + 1,
        )
        return next_cfg, next_state in self.halt_states

    def run(self, initial_tape: Mapping[int, str] | None = None, max_steps: int = 10_000) -> tuple[Configuration, bool]:
        cfg = Configuration(
            state=self.initial_state,
            tape=dict(initial_tape or {}),
            head=0,
            steps=0,
        )
        for _ in range(max_steps):
            cfg, halted = self.step(cfg)
            if halted:
                return cfg, True
        return cfg, False


def bb3_shift_champion() -> TuringMachine:
    """Lin & Rado (1965) 3-state shift champion S(3) = 21 steps (5 ones):
    A0->1RB, A1->1RH, B0->1LB, B1->0RC, C0->1LC, C1->1LA.
    """
    return TuringMachine(
        states=frozenset({"A", "B", "C", "H"}),
        blank="0",
        initial_state="A",
        halt_states=frozenset({"H"}),
        transitions={
            ("A", "0"): ("B", "1", +1),
            ("A", "1"): ("H", "1", +1),
            ("B", "0"): ("B", "1", -1),
            ("B", "1"): ("C", "0", +1),
            ("C", "0"): ("C", "1", -1),
            ("C", "1"): ("A", "1", -1),
        },
    )


def bb3_sigma_champion() -> TuringMachine:
    """Lin & Rado (1965) 3-state ones champion Sigma(3) = 6 ones (14 steps):
    A0->1RB, A1->1RH, B0->0RC, B1->1RB, C0->1LC, C1->1LA.
    """
    return TuringMachine(
        states=frozenset({"A", "B", "C", "H"}),
        blank="0",
        initial_state="A",
        halt_states=frozenset({"H"}),
        transitions={
            ("A", "0"): ("B", "1", +1),
            ("A", "1"): ("H", "1", +1),
            ("B", "0"): ("C", "0", +1),
            ("B", "1"): ("B", "1", +1),
            ("C", "0"): ("C", "1", -1),
            ("C", "1"): ("A", "1", -1),
        },
    )


def unary_adder() -> TuringMachine:
    """Adds two unary numbers separated by a single 0: 1^m 0 1^n -> 1^(m+n)."""
    return TuringMachine(
        states=frozenset({"SCAN_SEP", "SEEK_END", "ERASE_LAST", "H"}),
        blank="0",
        initial_state="SCAN_SEP",
        halt_states=frozenset({"H"}),
        transitions={
            ("SCAN_SEP", "1"): ("SCAN_SEP", "1", +1),
            ("SCAN_SEP", "0"): ("SEEK_END", "1", +1),
            ("SEEK_END", "1"): ("SEEK_END", "1", +1),
            ("SEEK_END", "0"): ("ERASE_LAST", "0", -1),
            ("ERASE_LAST", "1"): ("H", "0", 0),
        },
    )


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Lin & Rado S(3) = 21 shift champion
    cfg_s, halted_s = bb3_shift_champion().run(max_steps=100)
    assert halted_s and cfg_s.steps == 21 and cfg_s.non_blank_count("0") == 5
    checks += 1

    # Witness 2: Lin & Rado Sigma(3) = 6 ones champion (14 steps)
    cfg_sig, halted_sig = bb3_sigma_champion().run(max_steps=100)
    assert halted_sig and cfg_sig.steps == 14 and cfg_sig.non_blank_count("0") == 6
    checks += 1

    # Witness 3: Unary addition 3 + 4 = 7
    adder = unary_adder()
    tape = {0: "1", 1: "1", 2: "1", 3: "0", 4: "1", 5: "1", 6: "1", 7: "1"}
    res, halted_add = adder.run(tape, max_steps=100)
    assert halted_add and res.non_blank_count("0") == 7
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="BB(3) verified: S(3)=21 steps (5 ones), Sigma(3)=6 ones (14 steps); unary 3+4=7",
    )
