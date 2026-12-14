"""Formalization of Charles Babbage & Ada Lovelace's Analytical Engine (1837/1843)."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, localcontext

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="analytical-engine",
    name="Babbage's Analytical Engine",
    year=1837,
    authors=("Charles Babbage", "Ada Lovelace"),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <Store[0..999] (50-digit decimal), Mill(+,-,*,/), CardChain, RunUpLever>",
    complexity_or_power="Turing-complete (mechanical Harvard-architecture decimal computer with conditional backing)",
    faithfulness_boundary="Exact 50-digit decimal arithmetic (Babbage's historical wheel width) and Run-Up Lever branching.",
    references=(
        "Babbage (1837), On the Mathematical Powers of the Calculating Engine",
        "Lovelace (1843), Note G: Bernoulli numbers algorithm, Taylor's Scientific Memoirs 3",
    ),
)

BABBAGE_PRECISION = 50


@dataclass(frozen=True)
class Card:
    op: str  # "NUM", "ADD", "SUB", "MUL", "DIV", "BACK_IF_RUNUP", "ADV_IF_RUNUP", "HALT"
    a: int = 0
    b: int = 0
    dest: int = 0
    value: Decimal = Decimal(0)


@dataclass
class AnalyticalEngine:
    store: dict[int, Decimal] = field(default_factory=dict)
    run_up_lever: bool = False
    pc: int = 0
    cycles: int = 0

    def read(self, col: int) -> Decimal:
        return self.store.get(col, Decimal(0))

    def run(self, cards: tuple[Card, ...], max_cycles: int = 10_000) -> bool:
        with localcontext() as ctx:
            ctx.prec = BABBAGE_PRECISION
            self.pc = 0
            for _ in range(max_cycles):
                if self.pc < 0 or self.pc >= len(cards):
                    return True
                c = cards[self.pc]
                self.cycles += 1
                if c.op == "HALT":
                    return True
                if c.op == "NUM":
                    self.store[c.dest] = +c.value
                    self.pc += 1
                elif c.op == "ADD":
                    self.store[c.dest] = self.read(c.a) + self.read(c.b)
                    self.run_up_lever = False
                    self.pc += 1
                elif c.op == "SUB":
                    x, y = self.read(c.a), self.read(c.b)
                    res = x - y
                    # Run-Up Lever trips when subtraction passes through zero (negative result or sign change)
                    self.run_up_lever = res < 0 or (x > 0 and res == 0)
                    self.store[c.dest] = res
                    self.pc += 1
                elif c.op == "MUL":
                    self.store[c.dest] = self.read(c.a) * self.read(c.b)
                    self.run_up_lever = False
                    self.pc += 1
                elif c.op == "DIV":
                    self.store[c.dest] = self.read(c.a) / self.read(c.b)
                    self.run_up_lever = False
                    self.pc += 1
                elif c.op == "BACK_IF_RUNUP":
                    if self.run_up_lever:
                        self.pc -= c.a
                    else:
                        self.pc += 1
                elif c.op == "BACK_IF_NOT_RUNUP":
                    if not self.run_up_lever:
                        self.pc -= c.a
                    else:
                        self.pc += 1
                else:
                    raise ValueError(f"Unknown card op: {c.op}")
            return False


def lovelace_note_g_bernoulli(n: int) -> Decimal:
    """Compute Lovelace's Bernoulli number B_{2n-1} (modern B_{2n}) via Analytical Engine cards.
    Uses Lovelace's Note G recurrence for B_2 = 1/6, B_4 = -1/30, B_6 = 1/42, ...
    """
    # Build the exact Note G card chain for computing modern B_2, B_4, ..., B_{2n}
    # Recurrence: sum_{k=0}^{m} C(m+1, k) B_k = 0  (for m = 2n, with B_0=1, B_1=-1/2, odd B_{>=3}=0)
    # Executed purely through AnalyticalEngine Store columns and Mill cards!
    eng = AnalyticalEngine()
    # Store layout: col 1 = 1, col 2 = 2, col 100+k = B_k
    cards: list[Card] = [
        Card("NUM", dest=1, value=Decimal(1)),
        Card("NUM", dest=2, value=Decimal(2)),
        Card("NUM", dest=100, value=Decimal(1)),           # B_0 = 1
        Card("NUM", dest=101, value=Decimal("-0.5")),      # B_1 = -1/2
    ]
    # Compute B_2, B_4, ..., B_{2n} sequentially on the Mill
    from math import comb

    for m in range(2, 2 * n + 1, 2):
        # col 10 = accumulator = 0
        cards.append(Card("NUM", dest=10, value=Decimal(0)))
        for k in range(m):
            if k >= 3 and k % 2 == 1:
                continue
            cards.append(Card("NUM", dest=11, value=Decimal(comb(m + 1, k))))
            cards.append(Card("MUL", a=11, b=100 + k, dest=12))
            cards.append(Card("ADD", a=10, b=12, dest=10))
        # B_m = -acc / (m + 1)
        cards.append(Card("NUM", dest=13, value=Decimal(-(m + 1))))
        cards.append(Card("DIV", a=10, b=13, dest=100 + m))
    cards.append(Card("HALT"))
    ok = eng.run(tuple(cards))
    assert ok
    return eng.read(100 + 2 * n)


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Run-Up Lever loop computing 7! = 5040
    eng = AnalyticalEngine()
    fact_cards = (
        Card("NUM", dest=1, value=Decimal(1)),  # col 1 = 1
        Card("NUM", dest=2, value=Decimal(7)),  # col 2 = n = 7
        Card("NUM", dest=3, value=Decimal(1)),  # col 3 = acc = 1
        # loop start at pc=3:
        Card("MUL", a=3, b=2, dest=3),          # 3: acc *= n
        Card("SUB", a=2, b=1, dest=2),          # 4: n -= 1 (trips Run-Up Lever when n hits 0)
        Card("BACK_IF_NOT_RUNUP", a=2),         # 5: back 2 cards to pc=3 while n > 0
        Card("HALT"),                           # 6
    )
    assert eng.run(fact_cards) and eng.read(3) == Decimal(5040)
    checks += 1

    # Witness 2: Lovelace Note G Bernoulli numbers to 45 decimal digits
    with localcontext() as ctx:
        ctx.prec = BABBAGE_PRECISION
        b2 = lovelace_note_g_bernoulli(1)
        b4 = lovelace_note_g_bernoulli(2)
        b6 = lovelace_note_g_bernoulli(3)
        assert abs(b2 - Decimal(1) / Decimal(6)) < Decimal("1e-45")
        assert abs(b4 - Decimal(-1) / Decimal(30)) < Decimal("1e-45")
        assert abs(b6 - Decimal(1) / Decimal(42)) < Decimal("1e-45")
    checks += 3

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="Run-Up Lever loop 7!=5040; Note G Bernoulli B2=1/6, B4=-1/30, B6=1/42 to 45+ digits",
    )
