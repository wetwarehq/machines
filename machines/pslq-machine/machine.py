"""Formalization of the Ferguson-Bailey PSLQ Integer-Relation Machine (1992)."""

from __future__ import annotations

from decimal import Decimal, localcontext
import math

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="pslq-machine",
    name="PSLQ Integer-Relation Machine",
    year=1992,
    authors=("Helaman R. P. Ferguson", "David H. Bailey"),
    category=MachineCategory.DISCOVERY,
    tier=FormalizationTier.EXECUTABLE,
    formalism="Unimodular lattice reduction (A, B=A^-1, H lower-trapezoidal, Givens + Hermite) finding m in Z^n with m.x = 0",
    complexity_or_power="Polynomial-time integer-relation discovery with certified norm lower bounds",
    faithfulness_boundary="Exact Ferguson-Bailey PSLQ in arbitrary-precision Decimal arithmetic up to working precision.",
    references=(
        "Ferguson & Bailey (1992), A Polynomial Time, Numerically Stable Integer Relation Algorithm",
        "Bailey, Borwein & Plouffe (1997), On the Rapid Computation of Various Polylogarithmic Constants, Math. Comp. 66",
    ),
)


def _nint(v: Decimal) -> int:
    return int(v.to_integral_value())


def pslq(
    x: list[Decimal],
    precision: int = 50,
    tol_digits: int = 30,
    max_iter: int = 1_000,
) -> list[int] | None:
    """Run Ferguson-Bailey PSLQ on vector x to find non-zero m in Z^n with sum(m_i x_i) == 0."""
    n = len(x)
    if n < 2:
        raise ValueError("PSLQ requires at least 2 entries")

    with localcontext() as ctx:
        ctx.prec = precision
        eps = Decimal(10) ** (-tol_digits)
        gamma = Decimal(2) / Decimal(3).sqrt() + Decimal("0.05")  # > 2/sqrt(3)

        # Partial sums of squares s[k] = sqrt(sum_{j=k}^{n-1} x_j^2)
        s = [Decimal(0)] * n
        acc = Decimal(0)
        for k in range(n - 1, -1, -1):
            acc += x[k] * x[k]
            s[k] = acc.sqrt()

        if s[0] == 0:
            return None

        # Normalize y = x / s[0], s = s / s[0]
        y = [xi / s[0] for xi in x]
        s = [si / s[0] for si in s]

        # Initialize A = I, B = I (integers)
        A = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        B = [[1 if i == j else 0 for j in range(n)] for i in range(n)]

        # Initialize lower-trapezoidal H (n x (n-1))
        H = [[Decimal(0)] * (n - 1) for _ in range(n)]
        for i in range(n):
            for j in range(min(i, n - 1)):
                H[i][j] = -(y[i] * y[j]) / (s[j] * s[j + 1])
            if i < n - 1:
                H[i][i] = s[i + 1] / s[i]

        def hermite_reduce() -> None:
            for i in range(1, n):
                for j in range(min(i - 1, n - 2), -1, -1):
                    t = _nint(H[i][j] / H[j][j])
                    if t == 0:
                        continue
                    y[j] += t * y[i]
                    for k in range(j + 1):
                        H[i][k] -= t * H[j][k]
                    for k in range(n):
                        A[i][k] -= t * A[j][k]
                        B[k][j] += t * B[k][i]

        hermite_reduce()

        for _ in range(max_iter):
            # Step 1: Select pivot m maximizing gamma^(i+1) * |H[i][i]|
            m = 0
            best = Decimal(-1)
            g_pow = gamma
            for i in range(n - 1):
                val = g_pow * abs(H[i][i])
                if val > best:
                    best = val
                    m = i
                g_pow *= gamma

            # Step 2: Swap rows m and m+1 in y, H, A, and columns m and m+1 in B
            y[m], y[m + 1] = y[m + 1], y[m]
            H[m], H[m + 1] = H[m + 1], H[m]
            A[m], A[m + 1] = A[m + 1], A[m]
            for k in range(n):
                B[k][m], B[k][m + 1] = B[k][m + 1], B[k][m]

            # Step 3: If m < n - 2, apply Givens rotation to restore lower-trapezoidal H
            if m < n - 2:
                t0 = (H[m][m] * H[m][m] + H[m][m + 1] * H[m][m + 1]).sqrt()
                t1 = H[m][m] / t0
                t2 = H[m][m + 1] / t0
                for i in range(m, n):
                    t3 = H[i][m]
                    t4 = H[i][m + 1]
                    H[i][m] = t1 * t3 + t2 * t4
                    H[i][m + 1] = -t2 * t3 + t1 * t4

            # Step 4: Full Hermite reduction
            hermite_reduce()

            # Check termination: any |y[j]| < eps
            for j in range(n):
                if abs(y[j]) < eps:
                    rel = [B[k][j] for k in range(n)]
                    # Normalize sign so first non-zero entry is positive
                    g = 0
                    for v in rel:
                        g = math.gcd(g, abs(v))
                    if g > 1:
                        rel = [v // g for v in rel]
                    for v in rel:
                        if v != 0:
                            if v < 0:
                                rel = [-u for u in rel]
                            break
                    return rel
    return None


def _bbp_series(j: int, terms: int, precision: int) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = precision
        total = Decimal(0)
        p16 = Decimal(1)
        for k in range(terms):
            total += Decimal(1) / (p16 * Decimal(8 * k + j))
            p16 *= 16
        return total


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Minimal polynomial of alpha = sqrt(2) + sqrt(3) -> 1 - 10 a^2 + a^4 = 0
    with localcontext() as ctx:
        ctx.prec = 55
        alpha = Decimal(2).sqrt() + Decimal(3).sqrt()
        vec = [alpha**k for k in range(5)]
    rel_alg = pslq(vec, precision=55, tol_digits=30)
    assert rel_alg == [1, 0, -10, 0, 1], f"Unexpected minimal polynomial: {rel_alg}"
    checks += 1

    # Witness 2: Live rediscovery of the BBP formula for pi!
    # pi = 4*S1 - 2*S4 - S5 - S6  =>  1*pi - 4*S1 + 2*S4 + 1*S5 + 1*S6 = 0
    pi_50 = Decimal("3.14159265358979323846264338327950288419716939937510")
    s1 = _bbp_series(1, terms=48, precision=55)
    s4 = _bbp_series(4, terms=48, precision=55)
    s5 = _bbp_series(5, terms=48, precision=55)
    s6 = _bbp_series(6, terms=48, precision=55)
    rel_bbp = pslq([pi_50, s1, s4, s5, s6], precision=55, tol_digits=30)
    assert rel_bbp == [1, -4, 2, 1, 1], f"PSLQ failed to recover BBP formula: {rel_bbp}"
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Recovered minpoly(sqrt2+sqrt3)={rel_alg} and BBP(pi)={rel_bbp}",
    )
