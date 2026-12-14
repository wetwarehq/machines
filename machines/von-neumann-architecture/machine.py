"""Formalization of the von Neumann stored-program architecture (1945)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="von-neumann-architecture",
    name="von Neumann Stored-Program Machine",
    year=1945,
    authors=("John von Neumann",),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <UnifiedMemory[0..N-1], PC, ACC, ISA> with shared instruction/data address space",
    complexity_or_power="Turing-complete in the unbounded-memory limit (stored-program RAM)",
    faithfulness_boundary="Exact fetch-decode-execute semantics over finite unified memory M[0..N-1].",
    references=(
        "von Neumann (1945), First Draft of a Report on the EDVAC",
        "Burks, Goldstine & von Neumann (1946), Preliminary Discussion of Logical Design",
    ),
)


class Op(IntEnum):
    HLT = 0
    LOAD = 1     # ACC <- M[addr]
    STORE = 2    # M[addr] <- ACC
    ADD = 3      # ACC <- ACC + M[addr]
    SUB = 4      # ACC <- ACC - M[addr]
    MUL = 5      # ACC <- ACC * M[addr]
    JMP = 6      # PC <- addr
    JZ = 7       # if ACC == 0: PC <- addr
    LOADI = 8    # ACC <- addr (immediate)


def encode(op: Op, operand: int = 0) -> int:
    return (int(op) << 16) | (operand & 0xFFFF)


def decode(word: int) -> tuple[Op, int]:
    return Op((word >> 16) & 0xFFFF), word & 0xFFFF


@dataclass
class VonNeumannMachine:
    memory: list[int]
    pc: int = 0
    acc: int = 0
    halted: bool = False
    cycles: int = 0

    def step(self) -> bool:
        if self.halted:
            return True
        ir = self.memory[self.pc]
        self.pc += 1
        op, arg = decode(ir)
        if op == Op.HLT:
            self.halted = True
        elif op == Op.LOAD:
            self.acc = self.memory[arg]
        elif op == Op.STORE:
            self.memory[arg] = self.acc
        elif op == Op.ADD:
            self.acc += self.memory[arg]
        elif op == Op.SUB:
            self.acc -= self.memory[arg]
        elif op == Op.MUL:
            self.acc *= self.memory[arg]
        elif op == Op.JMP:
            self.pc = arg
        elif op == Op.JZ:
            if self.acc == 0:
                self.pc = arg
        elif op == Op.LOADI:
            self.acc = arg
        else:
            raise ValueError(f"Unknown opcode: {op}")
        self.cycles += 1
        return self.halted

    def run(self, max_cycles: int = 10_000) -> bool:
        for _ in range(max_cycles):
            if self.step():
                return True
        return False


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Factorial of 5 = 120 in unified memory
    mem = [0] * 32
    # Data: [20]=n(5), [21]=res(1), [22]=1
    mem[20], mem[21], mem[22] = 5, 1, 1
    prog = [
        encode(Op.LOAD, 20),  # 0: ACC = n
        encode(Op.JZ, 9),     # 1: if n == 0 goto HLT
        encode(Op.LOAD, 21),  # 2: ACC = res
        encode(Op.MUL, 20),   # 3: ACC = res * n
        encode(Op.STORE, 21), # 4: res = ACC
        encode(Op.LOAD, 20),  # 5: ACC = n
        encode(Op.SUB, 22),   # 6: ACC = n - 1
        encode(Op.STORE, 20), # 7: n = ACC
        encode(Op.JMP, 0),    # 8: loop
        encode(Op.LOAD, 21),  # 9: ACC = res
        encode(Op.HLT, 0),    # 10: halt
    ]
    mem[: len(prog)] = prog
    vm = VonNeumannMachine(memory=mem)
    assert vm.run() and vm.acc == 120
    checks += 1

    # Witness 2: Self-modifying program (code == data in unified memory)
    # Program overwrites slot 3 (initially HLT) with `ADD 21` and executes it!
    sm = [0] * 32
    sm[20] = encode(Op.ADD, 21)  # synthesized instruction stored as data
    sm[21] = 35
    sm[0] = encode(Op.LOAD, 20)  # load instruction word into ACC
    sm[1] = encode(Op.STORE, 3)  # patch own code at address 3!
    sm[2] = encode(Op.LOADI, 7)  # ACC = 7
    sm[3] = encode(Op.HLT, 0)    # will be overwritten with ADD 21 before fetch
    sm[4] = encode(Op.HLT, 0)
    vm2 = VonNeumannMachine(memory=sm)
    assert vm2.run()
    checks += 1
    assert vm2.memory[3] == encode(Op.ADD, 21)
    checks += 1
    assert vm2.acc == 42  # 7 + 35 = 42 from executing the self-patched instruction
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="5! = 120 and self-modifying instruction patch executed (7 + 35 = 42)",
    )
