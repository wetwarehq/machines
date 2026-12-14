"""Formalization of the Ackley-Hinton-Sejnowski Boltzmann Machine (1985)."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="boltzmann-machine",
    name="Boltzmann Machine",
    year=1985,
    authors=("David H. Ackley", "Geoffrey E. Hinton", "Terrence J. Sejnowski"),
    category=MachineCategory.STOCHASTIC,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <V, H, W=W^T, b, T> with E(s) = -0.5 s^T W s - b^T s and P(s) = exp(-E(s)/T)/Z",
    complexity_or_power="Universal approximator of discrete probability distributions over {0,1}^|V|",
    faithfulness_boundary="Exact partition function Z for small n (O(2^n)); Gibbs MCMC sampling for larger networks.",
    references=(
        "Ackley, Hinton & Sejnowski (1985), A Learning Algorithm for Boltzmann Machines, Cognitive Science 9(1)",
        "Hinton (2002), Training Products of Experts by Minimizing Contrastive Divergence, Neural Comput. 14(8)",
    ),
)


def sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


@dataclass
class BoltzmannMachine:
    weights: list[list[float]]
    biases: list[float]
    temperature: float = 1.0

    def __post_init__(self) -> None:
        n = len(self.biases)
        assert len(self.weights) == n
        for i in range(n):
            assert len(self.weights[i]) == n
            assert abs(self.weights[i][i]) < 1e-12, "Diagonal weights must be 0"
            for j in range(n):
                assert abs(self.weights[i][j] - self.weights[j][i]) < 1e-12, "W must be symmetric"

    @property
    def n(self) -> int:
        return len(self.biases)

    def energy(self, state: tuple[int, ...]) -> float:
        quad = 0.0
        for i in range(self.n):
            if state[i]:
                for j in range(i + 1, self.n):
                    if state[j]:
                        quad += self.weights[i][j]
        lin = sum(self.biases[i] * state[i] for i in range(self.n))
        return -(quad + lin)

    def exact_distribution(self) -> dict[tuple[int, ...], float]:
        weights: dict[tuple[int, ...], float] = {}
        for mask in range(1 << self.n):
            s = tuple((mask >> i) & 1 for i in range(self.n))
            weights[s] = math.exp(-self.energy(s) / self.temperature)
        z = sum(weights.values())
        return {s: w / z for s, w in weights.items()}

    def gibbs_sample(self, steps: int, burn_in: int = 1000, seed: int = 42) -> dict[tuple[int, ...], float]:
        rng = random.Random(seed)
        state = [rng.randint(0, 1) for _ in range(self.n)]
        counts: dict[tuple[int, ...], int] = {}
        for t in range(burn_in + steps):
            for i in range(self.n):
                field = self.biases[i] + sum(self.weights[i][j] * state[j] for j in range(self.n))
                p1 = sigmoid(field / self.temperature)
                state[i] = 1 if rng.random() < p1 else 0
            if t >= burn_in:
                key = tuple(state)
                counts[key] = counts.get(key, 0) + 1
        return {k: v / steps for k, v in counts.items()}


def selftest() -> SelftestReport:
    checks = 0

    # Witness 1: Exact Boltzmann distribution + Gibbs convergence on 4-unit network
    w = [
        [0.0, 0.8, -0.4, 0.2],
        [0.8, 0.0, 0.5, -0.3],
        [-0.4, 0.5, 0.0, 0.7],
        [0.2, -0.3, 0.7, 0.0],
    ]
    b = [0.1, -0.2, 0.3, -0.1]
    bm = BoltzmannMachine(weights=w, biases=b, temperature=1.0)
    exact = bm.exact_distribution()
    assert abs(sum(exact.values()) - 1.0) < 1e-12
    checks += 1

    emp = bm.gibbs_sample(steps=12_000, burn_in=1_000, seed=7)
    l1_err = sum(abs(exact[s] - emp.get(s, 0.0)) for s in exact)
    assert l1_err < 0.05, f"Gibbs L1 error too high: {l1_err}"
    checks += 1

    # Witness 2: Free-energy separation via CD-1 style update on 3-bit parity (2 visible + 1 hidden)
    # Visible patterns: (0,0) and (1,1) (even parity)
    rng = random.Random(123)
    w_rbm = [[0.0] * 3 for _ in range(3)]
    b_rbm = [0.0, 0.0, 0.0]
    data = [(0, 0), (1, 1)]
    lr = 0.25
    for _ in range(250):
        for v0, v1 in data:
            # Positive phase: sample h | v
            ph = sigmoid(b_rbm[2] + w_rbm[0][2] * v0 + w_rbm[1][2] * v1)
            h = 1 if rng.random() < ph else 0
            # Negative phase: sample v' | h, then h' | v'
            pv0 = sigmoid(b_rbm[0] + w_rbm[0][2] * h)
            pv1 = sigmoid(b_rbm[1] + w_rbm[1][2] * h)
            nv0 = 1 if rng.random() < pv0 else 0
            nv1 = 1 if rng.random() < pv1 else 0
            ph2 = sigmoid(b_rbm[2] + w_rbm[0][2] * nv0 + w_rbm[1][2] * nv1)
            # Contrastive divergence update
            dw0 = lr * (v0 * ph - nv0 * ph2)
            dw1 = lr * (v1 * ph - nv1 * ph2)
            w_rbm[0][2] = w_rbm[2][0] = w_rbm[0][2] + dw0
            w_rbm[1][2] = w_rbm[2][1] = w_rbm[1][2] + dw1
            b_rbm[0] += lr * (v0 - nv0)
            b_rbm[1] += lr * (v1 - nv1)
            b_rbm[2] += lr * (ph - ph2)

    rbm = BoltzmannMachine(weights=w_rbm, biases=b_rbm)
    dist = rbm.exact_distribution()
    p_even = sum(p for (v0, v1, _), p in dist.items() if v0 == v1)
    assert p_even > 0.70, f"RBM failed to concentrate probability on even parity: {p_even}"
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Exact Z=1; Gibbs L1 error={l1_err:.4f}; CD-1 RBM even-parity mass={p_even:.3f}",
    )
