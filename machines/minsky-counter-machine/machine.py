"""Formalization of Marvin Minsky's Two-Counter Machine (1961)."""

from __future__ import annotations

from dataclasses import dataclass

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="minsky-counter-machine",
    name="Minsky Two-Counter Machine",
    year=1961,
    authors=("Marvin Minsky",),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <(c0, c1) in N^2, program of INC(r, next) and DECJZ(r, nz, z)>",
    complexity_or_power="Turing-complete (via Godel prime-exponent encoding on 2 counters)",
    faithfulness_boundary="Exact semantics with unbounded Python ints, up to finite RAM and step limit.",
    references=(
        "Minsky (1961), Recursive Unsolvability of Post's Problem of 'Tag', Ann. Math. 74(3)",
        "Minsky (1967), Computation: Finite and Infinite Machines, Prentice-Hall",
    ),
)


@dataclass(frozen=True)
class Inc:
    reg: int
    nxt: int


@dataclass(frozen=True)
class DecJz:
    reg: int
    nxt_nz: int
    nxt_z: int


@dataclass(frozen=True)
class Halt:
    pass


Instruction = Inc | DecJz | Halt


@dataclass(frozen=True)
class MinskyMachine:
    program: tuple[Instruction, ...]

    def run(self, c0: int, c1: int = 0, max_steps: int = 100_000) -> tuple[int, int, int, bool]:
        if c0 < 0 or c1 < 0:
            raise ValueError("Counters must be non-negative integers")
        regs = [c0, c1]
        pc = 0
        for step in range(max_steps):
            if pc < 0 or pc >= len(self.program):
                return regs[0], regs[1], step, True
            ins = self.program[pc]
            if isinstance(ins, Halt):
                return regs[0], regs[1], step, True
            if isinstance(ins, Inc):
                regs[ins.reg] += 1
                pc = ins.nxt
            elif isinstance(ins, DecJz):
                if regs[ins.reg] > 0:
                    regs[ins.reg] -= 1
                    pc = ins.nxt_nz
                else:
                    pc = ins.nxt_z
        return regs[0], regs[1], max_steps, False


def doubler_program() -> MinskyMachine:
    """Computes (c0, 0) -> (2*c0, 0) using only 2 counters."""
    return MinskyMachine((
        DecJz(0, 1, 3),  # 0: move c0 -> 2*c0 into c1
        Inc(1, 2),       # 1
        Inc(1, 0),       # 2
        DecJz(1, 4, 5),  # 3: copy c1 back to c0
        Inc(0, 3),       # 4
        Halt(),          # 5
    ))


def scale_three_halves_program() -> MinskyMachine:
    """For even c0 = 2^a * 3^b, computes c0 * 3 / 2 = 2^(a-1) * 3^(b+1) (Minsky Godel step)."""
    return MinskyMachine((
        DecJz(0, 1, 5),  # 0: subtract 2 from c0, add 3 to c1
        DecJz(0, 2, 7),  # 1: odd remainder -> halt error branch
        Inc(1, 3),       # 2
        Inc(1, 4),       # 3
        Inc(1, 0),       # 4
        DecJz(1, 6, 7),  # 5: move c1 back into c0
        Inc(0, 5),       # 6
        Halt(),          # 7
    ))


def selftest() -> SelftestReport:
    checks = 0
    c0, c1, _, halted = doubler_program().run(17, 0)
    assert halted and c0 == 34 and c1 == 0
    checks += 1

    # 2^3 * 3^2 = 72 -> 2^2 * 3^3 = 108 via pure 2-counter prime-exponent step
    g0, g1, _, halted2 = scale_three_halves_program().run(72, 0)
    assert halted2 and g0 == 108 and g1 == 0
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="2-counter doubling (17->34) and Godel exponent step (2^3*3^2=72 -> 2^2*3^3=108)",
    )
