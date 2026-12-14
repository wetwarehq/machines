"""Formalization of David Deutsch's Quantum Turing Machine (1985)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="quantum-turing-machine",
    name="Quantum Turing Machine",
    year=1985,
    authors=("David Deutsch", "Ethan Bernstein", "Umesh Vazirani"),
    category=MachineCategory.QUANTUM_RELATIVISTIC,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <H = l2(Configs), unitary transition U (U^dag U = I), Born measurement |alpha_c|^2>",
    complexity_or_power="Turing-computable; polynomial time defines BQP",
    faithfulness_boundary="Exact complex state-vector evolution and unitarity check; exponential classical memory in active qubits.",
    references=(
        "Deutsch (1985), Quantum Theory, the Church-Turing Principle and the Universal Quantum Computer, Proc. R. Soc. A 400",
        "Bernstein & Vazirani (1997), Quantum Complexity Theory, SIAM J. Comput. 26(5)",
    ),
)

INV_SQRT2 = 1.0 / math.sqrt(2.0)


@dataclass(frozen=True)
class QState:
    amplitudes: dict[tuple, complex]

    def norm_sq(self) -> float:
        return sum(abs(a) ** 2 for a in self.amplitudes.values())

    def probabilities(self) -> dict[tuple, float]:
        return {k: abs(a) ** 2 for k, a in self.amplitudes.items() if abs(a) > 1e-12}


def apply_linear(
    state: QState,
    transition: Callable[[tuple], list[tuple[tuple, complex]]],
) -> QState:
    nxt: dict[tuple, complex] = {}
    for cfg, amp in state.amplitudes.items():
        if abs(amp) < 1e-15:
            continue
        for dst, weight in transition(cfg):
            nxt[dst] = nxt.get(dst, 0j) + amp * weight
    cleaned = {k: v for k, v in nxt.items() if abs(v) > 1e-13}
    return QState(cleaned)


def is_unitary_matrix(mat: list[list[complex]], tol: float = 1e-9) -> bool:
    n = len(mat)
    for i in range(n):
        for j in range(n):
            inner = sum(mat[k][i].conjugate() * mat[k][j] for k in range(n))
            target = 1.0 if i == j else 0.0
            if abs(inner - target) > tol:
                return False
    return True


def deutsch_algorithm(oracle: Callable[[int], int]) -> float:
    """Run Deutsch's 1-query QTM algorithm; returns P(first qubit == 1) (0 if constant, 1 if balanced)."""
    # Initial state |0, 1>
    st = QState({(0, 1): 1.0 + 0j})

    def hadamard_all(cfg: tuple[int, int]) -> list[tuple[tuple[int, int], complex]]:
        x, y = cfg
        out: list[tuple[tuple[int, int], complex]] = []
        for nx in (0, 1):
            for ny in (0, 1):
                phase = (-1 if (x & nx) else 1) * (-1 if (y & ny) else 1)
                out.append(((nx, ny), 0.5 * phase))
        return out

    def query_oracle(cfg: tuple[int, int]) -> list[tuple[tuple[int, int], complex]]:
        x, y = cfg
        return [((x, y ^ oracle(x)), 1.0 + 0j)]

    def hadamard_first(cfg: tuple[int, int]) -> list[tuple[tuple[int, int], complex]]:
        x, y = cfg
        return [
            ((0, y), INV_SQRT2),
            ((1, y), (-INV_SQRT2 if x == 1 else INV_SQRT2)),
        ]

    st = apply_linear(st, hadamard_all)
    st = apply_linear(st, query_oracle)
    st = apply_linear(st, hadamard_first)
    assert abs(st.norm_sq() - 1.0) < 1e-9
    probs = st.probabilities()
    return sum(p for (x, _), p in probs.items() if x == 1)


def hadamard_quantum_walk_step(cfg: tuple[int, int]) -> list[tuple[tuple[int, int], complex]]:
    """1D QTM head walk: cfg = (coin_state in {0,1}, head_pos in Z)."""
    coin, pos = cfg
    if coin == 0:
        return [((0, pos + 1), INV_SQRT2), ((1, pos - 1), INV_SQRT2)]
    return [((0, pos + 1), INV_SQRT2), ((1, pos - 1), -INV_SQRT2)]


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Verify Hadamard matrix unitarity U^dag U = I
    H = [[INV_SQRT2, INV_SQRT2], [INV_SQRT2, -INV_SQRT2]]
    assert is_unitary_matrix(H)
    checks += 1

    # Witness 2: Deutsch's algorithm distinguishes constant vs balanced in 1 query
    assert abs(deutsch_algorithm(lambda x: 0) - 0.0) < 1e-9
    assert abs(deutsch_algorithm(lambda x: 1) - 0.0) < 1e-9
    assert abs(deutsch_algorithm(lambda x: x) - 1.0) < 1e-9
    assert abs(deutsch_algorithm(lambda x: 1 - x) - 1.0) < 1e-9
    checks += 4

    # Witness 3: 5-step Hadamard QTM walk preserves unit norm and exhibits interference asymmetry
    walk = QState({(0, 0): 1.0 + 0j})
    for _ in range(5):
        walk = apply_linear(walk, hadamard_quantum_walk_step)
    assert abs(walk.norm_sq() - 1.0) < 1e-9
    probs = walk.probabilities()
    p_right = sum(p for (_, pos), p in probs.items() if pos > 0)
    p_left = sum(p for (_, pos), p in probs.items() if pos < 0)
    assert p_right > p_left  # constructive interference skews right for |0, 0> coin start
    checks += 2

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Unitarity verified; Deutsch 1-query exact (4 oracles); Q-walk right/left={p_right:.3f}/{p_left:.3f}",
    )
