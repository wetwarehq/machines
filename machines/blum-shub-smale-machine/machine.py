"""Formalization of the Blum-Shub-Smale (BSS) Machine over ordered fields (1989)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    NonExecutableBoundaryError,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="blum-shub-smale-machine",
    name="Blum-Shub-Smale (BSS) Machine",
    year=1989,
    authors=("Lenore Blum", "Mike Shub", "Stephen Smale"),
    category=MachineCategory.HYPERCOMPUTATION_LOGIC,
    tier=FormalizationTier.BOUNDED,
    formalism="M = <ComputeNodes(rational maps), BranchNodes(h(x) >= 0), OutputNodes> over ordered field R",
    complexity_or_power="Defines real-number complexity classes P_R vs NP_R; Mandelbrot set is BSS-undecidable",
    faithfulness_boundary="Exact execution over Q (fractions.Fraction); exact zero-testing on arbitrary uncomputable R raises NonExecutableBoundaryError.",
    references=(
        "Blum, Shub & Smale (1989), On a Theory of Computation and Complexity over the Real Numbers, Bull. AMS 21(1)",
        "Blum, Cucker, Shub & Smale (1998), Complexity and Real Computation, Springer",
    ),
)

StateVec = tuple[Fraction, ...]


@dataclass(frozen=True)
class ComputeNode:
    transform: Callable[[StateVec], StateVec]
    nxt: str


@dataclass(frozen=True)
class BranchNode:
    predicate_ge_zero: Callable[[StateVec], Fraction]
    if_ge: str
    if_lt: str


@dataclass(frozen=True)
class OutputNode:
    extract: Callable[[StateVec], StateVec]


Node = ComputeNode | BranchNode | OutputNode


@dataclass(frozen=True)
class BSSMachine:
    nodes: dict[str, Node]
    start: str

    def run(self, initial: StateVec, max_steps: int = 10_000) -> tuple[StateVec, int, bool]:
        cur = self.start
        x = initial
        for step in range(max_steps):
            node = self.nodes[cur]
            if isinstance(node, OutputNode):
                return node.extract(x), step, True
            if isinstance(node, ComputeNode):
                x = node.transform(x)
                cur = node.nxt
            elif isinstance(node, BranchNode):
                val = node.predicate_ge_zero(x)
                cur = node.if_ge if val >= 0 else node.if_lt
        return x, max_steps, False


def test_arbitrary_real_zero_equality(cauchy_oracle_name: str) -> bool:
    """Explicit boundary: exact zero-testing x == 0 is uncomputable over arbitrary Cauchy reals R."""
    raise NonExecutableBoundaryError(
        f"Exact BSS zero-test (x == 0) over arbitrary uncomputable R ({cauchy_oracle_name}) is uncomputable."
    )


def newton_sqrt2_bss(eps_sq: Fraction) -> BSSMachine:
    """Exact BSS graph over Q computing Newton-Raphson x <- (x + 2/x)/2 until (x^2 - 2)^2 <= eps_sq."""
    return BSSMachine(
        start="CHECK",
        nodes={
            "CHECK": BranchNode(
                predicate_ge_zero=lambda x: eps_sq - (x[0] * x[0] - 2) ** 2,
                if_ge="OUT",
                if_lt="STEP",
            ),
            "STEP": ComputeNode(
                transform=lambda x: ((x[0] + Fraction(2) / x[0]) / 2,),
                nxt="CHECK",
            ),
            "OUT": OutputNode(extract=lambda x: x),
        },
    )


def mandelbrot_bounded_bss(max_iter: int = 12) -> BSSMachine:
    """Exact BSS graph over Q^2 (representing Q[i]): state = (u, v, cr, ci, k)."""
    return BSSMachine(
        start="ESCAPE_TEST",
        nodes={
            # Branch: u^2 + v^2 - 4 > 0  <=>  4 - (u^2 + v^2) < 0 -> escaped!
            "ESCAPE_TEST": BranchNode(
                predicate_ge_zero=lambda s: Fraction(4) - (s[0] * s[0] + s[1] * s[1]),
                if_ge="ITER_TEST",
                if_lt="ESCAPED",
            ),
            "ITER_TEST": BranchNode(
                predicate_ge_zero=lambda s: Fraction(max_iter) - s[4] - 1,
                if_ge="STEP",
                if_lt="BOUNDED",
            ),
            "STEP": ComputeNode(
                transform=lambda s: (
                    s[0] * s[0] - s[1] * s[1] + s[2],
                    2 * s[0] * s[1] + s[3],
                    s[2],
                    s[3],
                    s[4] + 1,
                ),
                nxt="ESCAPE_TEST",
            ),
            "ESCAPED": OutputNode(extract=lambda s: (Fraction(0),)),  # 0 = outside M
            "BOUNDED": OutputNode(extract=lambda s: (Fraction(1),)),  # 1 = bounded up to max_iter
        },
    )


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Exact rational Newton-Raphson for sqrt(2)
    m_sqrt = newton_sqrt2_bss(Fraction(1, 10**16))
    out, _, halted = m_sqrt.run((Fraction(1),))
    assert halted
    approx = out[0]
    assert abs(approx * approx - 2) <= Fraction(1, 10**8)
    checks += 1

    # Witness 2: Exact rational Mandelbrot escape classification over Q[i]
    m_mand = mandelbrot_bounded_bss(max_iter=10)
    # c = -1 is period-2 inside Mandelbrot set; c = 1 escapes immediately
    r_in, _, h1 = m_mand.run((Fraction(0), Fraction(0), Fraction(-1), Fraction(0), Fraction(0)))
    r_out, _, h2 = m_mand.run((Fraction(0), Fraction(0), Fraction(1), Fraction(0), Fraction(0)))
    assert h1 and r_in == (Fraction(1),)
    assert h2 and r_out == (Fraction(0),)
    checks += 2

    # Witness 3: Uncomputable R zero-testing boundary enforced
    caught = False
    try:
        test_arbitrary_real_zero_equality("arbitrary Cauchy real")
    except NonExecutableBoundaryError:
        caught = True
    assert caught
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Exact Q BSS sqrt(2)={float(approx):.10f}; Mandelbrot(-1)=in, (1)=out; R-zero boundary enforced",
    )
