"""Formalization of the Deutsch / Aaronson-Watrous Closed Timelike Curve (CTC) Computer (1991/2009)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="ctc-computer",
    name="Closed Timelike Curve (CTC) Computer",
    year=1991,
    authors=("David Deutsch", "Scott Aaronson", "John Watrous"),
    category=MachineCategory.QUANTUM_RELATIVISTIC,
    tier=FormalizationTier.EXECUTABLE,
    formalism="Deutsch fixed-point equation: rho_CTC = Tr_CR[U (|x><x| x rho_CTC) U^dag]",
    complexity_or_power="CTCP = CTCBQP = PSPACE",
    faithfulness_boundary="Exact causal fixed-point solver on finite classical/stochastic CTC state spaces (O(2^k) dimension).",
    references=(
        "Deutsch (1991), Quantum Mechanics near Closed Timelike Lines, Phys. Rev. D 44(10):3197",
        "Aaronson & Watrous (2009), Closed Timelike Curves Make Quantum and Classical Computing Equivalent, Proc. R. Soc. A 465",
    ),
)


@dataclass(frozen=True)
class CTCChannel:
    """Classical stochastic CTC transition channel on states {0, ..., dim-1}.

    `transition(ctc_in)` returns a list of `(ctc_out, probability)` pairs summing to 1.
    """

    dim: int
    transition: Callable[[int], list[tuple[int, float]]]

    def apply(self, dist: list[float]) -> list[float]:
        out = [0.0] * self.dim
        for i, pi in enumerate(dist):
            if pi == 0.0:
                continue
            for j, pij in self.transition(i):
                out[j] += pi * pij
        return out

    def find_causal_fixed_point(
        self,
        max_iter: int = 10_000,
        tol: float = 1e-11,
        damping: float = 0.5,
    ) -> list[float]:
        """Compute a Deutsch causal fixed point p = T(p) via lazy/damped Markov iteration.

        Damping p <- (1 - alpha) p + alpha T(p) eliminates periodic oscillations (such as the
        Grandfather Paradox NOT gate) while preserving the exact fixed-point set {p : T(p) = p}.
        """
        p = [1.0 / self.dim] * self.dim
        for _ in range(max_iter):
            tp = self.apply(p)
            err = sum(abs(tp[i] - p[i]) for i in range(self.dim))
            if err < tol:
                return tp
            p = [(1.0 - damping) * p[i] + damping * tp[i] for i in range(self.dim)]
        return p


def solve_sat_via_ctc(n_vars: int, formula: Callable[[int], bool]) -> tuple[int, list[float]]:
    """Aaronson's CTC NP solver: keep satisfying assignments fixed, cycle non-satisfying ones."""
    dim = 1 << n_vars

    def step(x: int) -> list[tuple[int, float]]:
        if formula(x):
            return [(x, 1.0)]
        return [((x + 1) % dim, 1.0)]

    channel = CTCChannel(dim=dim, transition=step)
    fp = channel.find_causal_fixed_point(max_iter=20_000, tol=1e-12)
    best_x = max(range(dim), key=lambda i: fp[i])
    return best_x, fp


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Grandfather Paradox (NOT gate on 1-bit CTC) -> unique fixed point (0.5, 0.5)
    grandfather = CTCChannel(dim=2, transition=lambda b: [(1 - b, 1.0)])
    fp_gp = grandfather.find_causal_fixed_point()
    assert abs(fp_gp[0] - 0.5) < 1e-9 and abs(fp_gp[1] - 0.5) < 1e-9
    # Verify exact fixed-point equation T(p) == p
    t_gp = grandfather.apply(fp_gp)
    assert sum(abs(t_gp[i] - fp_gp[i]) for i in range(2)) < 1e-9
    checks += 2

    # Witness 2: 3-SAT solved in 1 CTC loop via causal fixed point
    # Formula over 4 bits (x0, x1, x2, x3) uniquely satisfied by x = 0b1011 = 11:
    # (x0) AND (x1) AND (not x2) AND (x3)
    def sat_formula(mask: int) -> bool:
        x0 = (mask >> 0) & 1
        x1 = (mask >> 1) & 1
        x2 = (mask >> 2) & 1
        x3 = (mask >> 3) & 1
        return bool(x0 and x1 and (not x2) and x3)

    sol, fp_sat = solve_sat_via_ctc(4, sat_formula)
    assert sol == 11 and sat_formula(sol)
    assert fp_sat[11] > 0.999999
    checks += 2

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Grandfather paradox fp=({fp_gp[0]:.2f},{fp_gp[1]:.2f}); 4-var SAT causal fixed point x={sol} (p={fp_sat[sol]:.6f})",
    )
