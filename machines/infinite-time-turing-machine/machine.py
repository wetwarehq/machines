"""Formalization of the Hamkins-Lewis Infinite-Time Turing Machine (2000)."""

from __future__ import annotations

from dataclasses import dataclass

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    NonExecutableBoundaryError,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="infinite-time-turing-machine",
    name="Infinite-Time Turing Machine (ITTM)",
    year=2000,
    authors=("Joel David Hamkins", "Andy Lewis"),
    category=MachineCategory.HYPERCOMPUTATION_LOGIC,
    tier=FormalizationTier.SPEC_ONLY,
    formalism="3-tape binary TM over Ord with limit-ordinal rule: state=q_limit, head=0, tape[i] = limsup_{b<lambda} tape_b[i]",
    complexity_or_power="Hypercomputational (decides classical Halting 0', all Pi^1_1 sets, within Delta^1_2)",
    faithfulness_boundary="Spec-only hypercomputer: exact successor step and periodic-cycle omega-limsup; arbitrary transfinite limits raise NonExecutableBoundaryError.",
    references=(
        "Hamkins & Lewis (2000), Infinite Time Turing Machines, J. Symbolic Logic 65(2):567-604",
    ),
)


@dataclass(frozen=True)
class ITTMConfig:
    state: str
    tape: tuple[int, ...]  # binary tape segment (cells outside are 0)
    head: int


def limsup_periodic_cycle(cycle: list[tuple[int, ...]]) -> tuple[int, ...]:
    """Exact Hamkins-Lewis limit-ordinal limsup over a proven periodic cycle of binary tapes.
    A cell i has limsup == 1 iff it equals 1 at least once in the repeating cycle!
    """
    assert cycle, "Cycle must be non-empty"
    width = len(cycle[0])
    return tuple(
        1 if any(t[i] == 1 for t in cycle) else 0
        for i in range(width)
    )


@dataclass(frozen=True)
class ITTM:
    """Formal ITTM with explicit q_limit and q_halt states."""

    initial_state: str
    limit_state: str
    halt_state: str
    # transition(state, bit) -> (next_state, write_bit, move in {-1, 0, +1})
    transitions: dict[tuple[str, int], tuple[str, int, int]]

    def successor_step(self, cfg: ITTMConfig) -> tuple[ITTMConfig, bool]:
        if cfg.state == self.halt_state:
            return cfg, True
        bit = cfg.tape[cfg.head]
        key = (cfg.state, bit)
        if key not in self.transitions:
            return cfg, True
        ns, wb, mv = self.transitions[key]
        new_tape = list(cfg.tape)
        new_tape[cfg.head] = wb
        new_head = max(0, min(len(new_tape) - 1, cfg.head + mv))
        nxt = ITTMConfig(ns, tuple(new_tape), new_head)
        return nxt, ns == self.halt_state

    def advance_to_omega(self, start: ITTMConfig, max_finite_probe: int = 2000) -> tuple[ITTMConfig, str]:
        """Advance to ordinal omega:
        - If halting occurs at finite step n < omega, returns (cfg, 'finite_halt').
        - If the finite configuration repeats (provable periodic orbit), computes the EXACT
          Hamkins-Lewis limit configuration at ordinal omega via limsup over the cycle.
        - Otherwise raises NonExecutableBoundaryError (arbitrary non-periodic transfinite limit).
        """
        seen: dict[ITTMConfig, int] = {}
        history: list[ITTMConfig] = []
        cfg = start
        for idx in range(max_finite_probe):
            if cfg in seen:
                cycle_start = seen[cfg]
                cycle_tapes = [c.tape for c in history[cycle_start:]]
                lim_tape = limsup_periodic_cycle(cycle_tapes)
                return ITTMConfig(self.limit_state, lim_tape, 0), "omega_limit_exact"
            seen[cfg] = idx
            history.append(cfg)
            cfg, halted = self.successor_step(cfg)
            if halted:
                return cfg, "finite_halt"
        raise NonExecutableBoundaryError(
            "Cannot compute exact omega-limit for an unverified non-periodic transfinite run on a finite computer."
        )


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Exact limsup semantics on a flashing cell (0 <-> 1) vs stationary 0
    # Machine loops forever toggling cell 1 between 0 and 1 while leaving cell 0 at 0;
    # At ordinal omega, limsup(cell 0)=0, limsup(cell 1)=1, head resets to 0, state -> LIMIT!
    flasher = ITTM(
        initial_state="FLIP",
        limit_state="LIMIT",
        halt_state="HALT",
        transitions={
            ("FLIP", 0): ("FLIP", 1, 0),
            ("FLIP", 1): ("FLIP", 0, 0),
            ("LIMIT", 0): ("HALT", 0, 0),
            ("LIMIT", 1): ("HALT", 1, 0),
        },
    )
    omega_cfg, status = flasher.advance_to_omega(ITTMConfig("FLIP", (0, 0, 0), head=1))
    assert status == "omega_limit_exact"
    assert omega_cfg == ITTMConfig("LIMIT", (0, 1, 0), head=0)
    # Step omega + 1 halts immediately
    final_cfg, halted = flasher.successor_step(omega_cfg)
    assert halted and final_cfg.state == "HALT" and final_cfg.tape == (0, 1, 0)
    checks += 2

    # Witness 2: ITTM deciding halting of a finite-space sub-computation at ordinal omega
    # If input cell 0 == 1 -> writes answer 1 at cell 2 and halts before omega;
    # If input cell 0 == 0 -> loops forever leaving cell 2 == 0 -> reaches LIMIT with cell 2 == 0 -> halts with 0!
    decider = ITTM(
        initial_state="CHECK",
        limit_state="LIMIT",
        halt_state="HALT",
        transitions={
            ("CHECK", 1): ("MARK", 1, +1),
            ("MARK", 0): ("HALT", 1, 0),
            ("CHECK", 0): ("LOOP", 0, 0),
            ("LOOP", 0): ("LOOP", 0, 0),
            ("LIMIT", 0): ("HALT", 0, 0),
        },
    )
    r_halt, st_h = decider.advance_to_omega(ITTMConfig("CHECK", (1, 0), head=0))
    assert st_h == "finite_halt" and r_halt.tape[1] == 1
    r_loop, st_l = decider.advance_to_omega(ITTMConfig("CHECK", (0, 0), head=0))
    assert st_l == "omega_limit_exact" and r_loop.state == "LIMIT" and r_loop.tape[1] == 0
    checks += 2

    # Witness 3: Non-periodic run beyond finite probe cleanly hits NonExecutableBoundaryError
    # Binary counter on wide tape exceeds max_finite_probe=5 without repeating
    counter = ITTM(
        initial_state="RUN",
        limit_state="LIMIT",
        halt_state="HALT",
        transitions={
            ("RUN", 0): ("RUN", 1, +1),
            ("RUN", 1): ("RUN", 0, +1),
        },
    )
    caught = False
    try:
        counter.advance_to_omega(ITTMConfig("RUN", (0,) * 20, head=0), max_finite_probe=5)
    except NonExecutableBoundaryError:
        caught = True
    assert caught
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="Exact periodic omega-limsup & finite-space halting decision verified; transfinite boundary enforced",
    )
