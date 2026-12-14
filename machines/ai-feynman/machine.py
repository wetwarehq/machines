"""Formalization of the Udrescu-Tegmark AI Feynman Symbolic Discovery Machine (2020)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="ai-feynman",
    name="AI Feynman Symbolic Discovery Machine",
    year=2020,
    authors=("Silviu-Marian Udrescu", "Max Tegmark"),
    category=MachineCategory.DISCOVERY,
    tier=FormalizationTier.EXECUTABLE,
    formalism="Recursive pipeline: Buckingham Pi dimensional reduction (Q-nullspace) + separability/symmetry detection + exact fit",
    complexity_or_power="Physics-guided symbolic regression reducing multivariate equations to low-dimensional subproblems",
    faithfulness_boundary="Exact rational dimensional reduction and separability tests on clean tables (omits auxiliary NN interpolator).",
    references=(
        "Udrescu & Tegmark (2020), AI Feynman: A Physics-Inspired Method for Symbolic Regression, Sci. Adv. 6(16)",
    ),
)


def solve_rational_linear(matrix: list[list[Fraction]], rhs: list[Fraction]) -> list[Fraction] | None:
    """Solve M * alpha = rhs over Q via exact Gauss-Jordan elimination (full-column-rank / square)."""
    rows = len(matrix)
    cols = len(matrix[0])
    aug = [list(matrix[r]) + [rhs[r]] for r in range(rows)]
    piv_row = 0
    piv_cols: list[int] = []
    for c in range(cols):
        if piv_row >= rows:
            break
        sel = None
        for r in range(piv_row, rows):
            if aug[r][c] != 0:
                sel = r
                break
        if sel is None:
            continue
        aug[piv_row], aug[sel] = aug[sel], aug[piv_row]
        pv = aug[piv_row][c]
        aug[piv_row] = [v / pv for v in aug[piv_row]]
        for r in range(rows):
            if r != piv_row and aug[r][c] != 0:
                fac = aug[r][c]
                aug[r] = [aug[r][k] - fac * aug[piv_row][k] for k in range(cols + 1)]
        piv_cols.append(c)
        piv_row += 1

    # Check consistency of any zero rows
    for r in range(piv_row, rows):
        if aug[r][cols] != 0:
            return None
    sol = [Fraction(0)] * cols
    for r, c in enumerate(piv_cols):
        sol[c] = aug[r][cols]
    return sol


@dataclass(frozen=True)
class DiscoveredLaw:
    prefactor: float
    exponents: dict[str, Fraction]
    max_rel_error: float


def dimensional_discover(
    var_names: list[str],
    unit_matrix: list[list[int]],  # rows = base dimensions (e.g. M,L,T), cols = variables
    target_units: list[int],
    samples: list[tuple[list[float], float]],
) -> DiscoveredLaw:
    """Apply Buckingham Pi reduction: when dimensionless space is 0-D, solves exact exponents + constant."""
    mat_q = [[Fraction(v) for v in row] for row in unit_matrix]
    rhs_q = [Fraction(v) for v in target_units]
    exps = solve_rational_linear(mat_q, rhs_q)
    assert exps is not None, "Target dimensions inconsistent with input variable dimensions"

    ratios: list[float] = []
    for xs, y in samples:
        monomial = 1.0
        for x, e in zip(xs, exps):
            monomial *= x ** float(e)
        ratios.append(y / monomial)
    prefactor = sum(ratios) / len(ratios)
    max_rel = max(abs(r - prefactor) / max(abs(prefactor), 1e-12) for r in ratios)
    return DiscoveredLaw(
        prefactor=prefactor,
        exponents={name: e for name, e in zip(var_names, exps)},
        max_rel_error=max_rel,
    )


def is_multiplicatively_separable(
    f: Callable[[tuple[float, ...]], float],
    base_a: tuple[float, ...],
    base_b: tuple[float, ...],
    idx: int,
    tol: float = 1e-9,
) -> bool:
    """Test whether f splits multiplicatively across coordinate `idx` vs the rest:
    f(x_i, x_-i) * f(x'_i, x'_-i) == f(x_i, x'_-i) * f(x'_i, x_-i).
    """
    mix1 = list(base_a)
    mix1[idx] = base_b[idx]
    mix2 = list(base_b)
    mix2[idx] = base_a[idx]
    lhs = f(base_a) * f(base_b)
    rhs = f(tuple(mix1)) * f(tuple(mix2))
    return abs(lhs - rhs) <= tol * max(abs(lhs), abs(rhs), 1.0)


def log_linear_power_law(
    var_names: list[str],
    f: Callable[[tuple[float, ...]], float],
    base: tuple[float, ...],
) -> DiscoveredLaw:
    """For a multiplicatively separable power law f(x) = C * prod x_i^{e_i}, extract exact rational exponents."""
    exps: dict[str, Fraction] = {}
    y0 = f(base)
    for i, name in enumerate(var_names):
        pert = list(base)
        pert[i] *= 2.0
        y1 = f(tuple(pert))
        raw_exp = math.log(y1 / y0) / math.log(2.0)
        exps[name] = Fraction(round(raw_exp * 12), 12)
    monomial = 1.0
    for x, name in zip(base, var_names):
        monomial *= x ** float(exps[name])
    prefactor = y0 / monomial
    return DiscoveredLaw(prefactor=prefactor, exponents=exps, max_rel_error=0.0)


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Kinetic Energy K = 0.5 * m * v^2 discovered via Buckingham Pi dimensional analysis
    # Dimensions: rows = [M, L, T], cols = [m, v]; target K has [1, 2, -2]
    ke_samples = [
        ([2.0, 3.0], 0.5 * 2.0 * 9.0),
        ([5.5, 4.0], 0.5 * 5.5 * 16.0),
        ([1.2, 7.5], 0.5 * 1.2 * 7.5 * 7.5),
    ]
    ke_law = dimensional_discover(
        var_names=["m", "v"],
        unit_matrix=[
            [1, 0],   # Mass
            [0, 1],   # Length
            [0, -1],  # Time
        ],
        target_units=[1, 2, -2],
        samples=ke_samples,
    )
    assert ke_law.exponents == {"m": Fraction(1), "v": Fraction(2)}
    assert abs(ke_law.prefactor - 0.5) < 1e-12 and ke_law.max_rel_error < 1e-12
    checks += 2

    # Witness 2: Newton's Gravitation F = G * m1 * m2 / r^2 via multiplicative separability + power law
    G_const = 6.67430e-11
    gravity = lambda x: G_const * x[0] * x[1] / (x[2] ** 2)
    a = (2.0, 3.0, 4.0)
    b = (5.0, 7.0, 9.0)
    assert all(is_multiplicatively_separable(gravity, a, b, i) for i in range(3))
    checks += 1

    grav_law = log_linear_power_law(["m1", "m2", "r"], gravity, base=(3.0, 5.0, 2.0))
    assert grav_law.exponents == {"m1": Fraction(1), "m2": Fraction(1), "r": Fraction(-2)}
    assert abs(grav_law.prefactor - G_const) / G_const < 1e-12
    checks += 2

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="Rediscovered K = 0.5 m v^2 (Buckingham Pi) and F = G m1 m2 r^-2 (separability + power law)",
    )
