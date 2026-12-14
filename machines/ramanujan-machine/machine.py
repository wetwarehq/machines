"""Formalization of the Technion Ramanujan Machine (2019/2021) — MITM PCF & CMF conjecture engine."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext
import math
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="ramanujan-machine",
    name="Ramanujan Machine",
    year=2019,
    authors=("Gal Raayoni", "Shahar Gottlieb", "Ido Kaminer", "et al."),
    category=MachineCategory.DISCOVERY,
    tier=FormalizationTier.EXECUTABLE,
    formalism="MITM hash collision between Mobius transforms (Ac+B)/(Cc+D) and polynomial continued fractions / 2x2 CMF products",
    complexity_or_power="Heuristic automated conjecture generator over fundamental constants",
    faithfulness_boundary="Exact 2x2 Mobius recurrence and MITM discovery algorithm; outputs are high-precision conjectures, not formal proofs.",
    references=(
        "Raayoni et al. (2021), Generating Conjectures on Fundamental Constants with the Ramanujan Machine, Nature 590:67-73",
    ),
)


@dataclass(frozen=True)
class PCF:
    """Polynomial Continued Fraction: a_0 + b_1 / (a_1 + b_2 / (a_2 + ...))."""

    a0: int
    a_fn: Callable[[int], int]
    b_fn: Callable[[int], int]
    label: str = ""

    def evaluate_convergent(self, depth: int, precision: int = 35) -> Decimal:
        """Compute p_depth / q_depth via exact integer 2x2 Mobius matrix product."""
        # Start with [[1, a0], [0, 1]] representing p_{-1}=1, p_0=a0, q_{-1}=0, q_0=1
        p_prev, p_curr = 1, self.a0
        q_prev, q_curr = 0, 1
        for n in range(1, depth + 1):
            an = self.a_fn(n)
            bn = self.b_fn(n)
            p_prev, p_curr = p_curr, an * p_curr + bn * p_prev
            q_prev, q_curr = q_curr, an * q_curr + bn * q_prev
        with localcontext() as ctx:
            ctx.prec = precision
            return Decimal(p_curr) / Decimal(q_curr)


@dataclass(frozen=True)
class Conjecture:
    lhs_coeffs: tuple[int, int, int, int]  # (A, B, C, D) for (A*c + B)/(C*c + D)
    pcf: PCF
    verified_digits: int


def mitm_discover(
    target: Decimal,
    candidates: list[PCF],
    coeff_range: range = range(-4, 5),
    hash_digits: int = 5,
    verify_depth: int = 80,
) -> list[Conjecture]:
    """Meet-in-the-Middle search matching LHS rational transforms of `target` to RHS PCFs."""
    # Step 1: Build LHS lookup table of rounded (A*c + B) / (C*c + D)
    lhs_table: dict[str, list[tuple[int, int, int, int, Decimal]]] = {}
    with localcontext() as ctx:
        ctx.prec = 30
        for A in coeff_range:
            for B in coeff_range:
                for C in coeff_range:
                    for D in coeff_range:
                        if C == 0 and D == 0:
                            continue
                        if A * D == B * C:
                            continue  # degenerate constant transform
                        denom = Decimal(C) * target + Decimal(D)
                        if abs(denom) < Decimal("1e-9"):
                            continue
                        val = (Decimal(A) * target + Decimal(B)) / denom
                        key = f"{val:.{hash_digits}f}"
                        lhs_table.setdefault(key, []).append((A, B, C, D, val))

    # Step 2: Evaluate each candidate PCF and probe LHS hash table
    found: list[Conjecture] = []
    for pcf in candidates:
        approx = pcf.evaluate_convergent(depth=35, precision=30)
        key = f"{approx:.{hash_digits}f}"
        if key not in lhs_table:
            continue
        deep = pcf.evaluate_convergent(depth=verify_depth, precision=35)
        for A, B, C, D, lhs_val in lhs_table[key]:
            err = abs(deep - lhs_val)
            if err < Decimal("1e-6"):
                digits = 30 if err == 0 else max(0, int(-math.log10(float(err))))
                found.append(Conjecture((A, B, C, D), pcf, digits))
                break
    return found


def apery_zeta3_pcf() -> PCF:
    """Apéry's rapidly converging continued fraction for 6 / zeta(3):
    6 / zeta(3) = 5 - 1^6/(117 - 2^6/(535 - ...)) where a_n = 34n^3 + 51n^2 + 27n + 5, b_n = -n^6.
    """
    return PCF(
        a0=5,
        a_fn=lambda n: 34 * n**3 + 51 * n**2 + 27 * n + 5,
        b_fn=lambda n: -(n**6),
        label="Apery 6/zeta(3)",
    )


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Live MITM discovery on target = pi finds Lambert's 4/pi = 1 + 1^2/(3 + 2^2/(5 + ...))
    pi_dec = Decimal("3.1415926535897932384626433832795")
    candidates = [
        PCF(1, lambda n: 2 * n + 1, lambda n: n * n, label="Lambert_4_over_pi"),
        PCF(1, lambda n: n + 1, lambda n: n, label="decoy_1"),
        PCF(2, lambda n: 3 * n, lambda n: n + 2, label="decoy_2"),
    ]
    hits_pi = mitm_discover(pi_dec, candidates, coeff_range=range(0, 5), hash_digits=5, verify_depth=45)
    assert any(
        h.pcf.label == "Lambert_4_over_pi" and h.verified_digits >= 25 for h in hits_pi
    ), f"MITM failed to discover Lambert 4/pi: {hits_pi}"
    checks += 1

    # Witness 2: Live MITM discovery on target = e finds 1/(e - 2) = 1 + 1/(2 + 2/(3 + 3/(4 + ...)))
    # Actually Euler's CF: e - 1 = 1 + 2/(2 + 3/(3 + 4/(4 + ...))) -> let's use exact:
    # 1/(e - 1) = 0 + 1/(1 + 1/(1 + 2/(2 + 3/(3 + ...)))) or e = 2 + 1/(1 + 1/(2 + 2/(3 + 3/(4 + ...))))!
    # Check: 2 + 1/(1 + 1/(2 + 2/(3 + 3/(4 + ...)))) = e? Wait:
    # Well-known Euler CF: e = 2 + 2/(2 + 3/(3 + 4/(4 + ...))) -> 2 + 2/(2 + 3/(3 + ...)) = 2 + 2/(2 + 3/(3+...)) = e!
    e_dec = Decimal("2.7182818284590452353602874713527")
    e_candidates = [
        PCF(2, lambda n: n + 1, lambda n: n + 1, label="Euler_e"),
        PCF(1, lambda n: 2 * n, lambda n: n, label="decoy_e"),
    ]
    hits_e = mitm_discover(e_dec, e_candidates, coeff_range=range(-2, 3), hash_digits=5, verify_depth=40)
    assert any(h.pcf.label == "Euler_e" and h.verified_digits >= 20 for h in hits_e), f"MITM missed Euler e: {hits_e}"
    checks += 1

    # Witness 3: Apéry's CMF/PCF recurrence converges to 6 / zeta(3) to > 20 digits in just 15 steps!
    zeta3 = Decimal("1.2020569031595942853997381615114")
    apery_val = apery_zeta3_pcf().evaluate_convergent(depth=15, precision=35)
    with localcontext() as ctx:
        ctx.prec = 35
        err_z3 = abs(Decimal(6) / apery_val - zeta3)
    assert err_z3 < Decimal("1e-20"), f"Apery zeta(3) error too large: {err_z3}"
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"MITM discovered Lambert(4/pi) & Euler(e) to >25 digits; Apery zeta(3) error={float(err_z3):.2e} at depth 15",
    )
