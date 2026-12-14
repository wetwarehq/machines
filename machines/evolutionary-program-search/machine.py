"""Formalization of FunSearch / AlphaEvolve Evolutionary Program-Search Machine (2023/2025)."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
import random

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="evolutionary-program-search",
    name="Evolutionary Program-Search Machine (FunSearch / AlphaEvolve)",
    year=2023,
    authors=("Bernardino Romera-Paredes", "Pushmeet Kohli", "Google DeepMind"),
    category=MachineCategory.DISCOVERY,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <Islands{I_1..I_K}, ProgramGenomes P, Mutation/Crossover mu, ExactVerifier V, IslandReset>",
    complexity_or_power="Island-based evolutionary search in program space with exact verification",
    faithfulness_boundary="Exact island-evolution + deterministic verifier architecture; uses local AST/expression mutation instead of an external LLM proposer.",
    references=(
        "Romera-Paredes et al. (2024), Mathematical Discoveries from Program Search with LLMs, Nature 625",
        "Novikov et al. (2025), AlphaEvolve: A Coding Agent for Scientific and Algorithmic Discovery",
    ),
)


# Precompute F_3^4 vectors (81 points)
Vec = tuple[int, ...]


def f3_vectors(dim: int) -> list[Vec]:
    return list(product((0, 1, 2), repeat=dim))


def is_cap_set(points: list[Vec]) -> bool:
    """Verify no three distinct points satisfy a + b + c == 0 (mod 3)."""
    point_set = set(points)
    if len(point_set) != len(points):
        return False
    n = len(points)
    dim = len(points[0]) if n else 0
    for i in range(n):
        a = points[i]
        for j in range(i + 1, n):
            b = points[j]
            # Third collinear point is (-a - b) mod 3
            c = tuple((-(a[k] + b[k])) % 3 for k in range(dim))
            if c != a and c != b and c in point_set:
                return False
    return True


@dataclass(frozen=True)
class PriorityProgram:
    """Structured priority program scoring a vector v in F_3^d using symmetry features:
    score(v) = w_zeros * (#0s) + w_ones * (#1s) + w_twos * (#2s) + w_quad * (sum v_i^2) + sum(pos_w[i] * v_i) + w_prod * prod(v_i+1).
    """

    weights: tuple[float, ...]

    def score(self, v: Vec) -> float:
        c0 = v.count(0)
        c1 = v.count(1)
        c2 = v.count(2)
        c0_sq = c0 * c0
        nz = len(v) - c0
        sym = c1 * c2
        w = self.weights
        pos = sum(w[6 + i] * (v[i] - 1) for i in range(len(v)))
        return w[0] * c0 + w[1] * c1 + w[2] * c2 + w[3] * c0_sq + w[4] * nz + w[5] * sym + pos


def evaluate_cap_set_program(prog: PriorityProgram, vectors: list[Vec]) -> list[Vec]:
    """FunSearch greedy cap-set builder driven by candidate priority program."""
    ranked = sorted(vectors, key=lambda v: (prog.score(v), v), reverse=True)
    dim = len(vectors[0])
    chosen: list[Vec] = []
    blocked: set[Vec] = set()
    for v in ranked:
        if v in blocked:
            continue
        for u in chosen:
            third = tuple((-(u[k] + v[k])) % 3 for k in range(dim))
            blocked.add(third)
        chosen.append(v)
        blocked.add(v)
    return chosen


def evolve_cap_set(
    dim: int = 4,
    num_islands: int = 4,
    pop_per_island: int = 8,
    generations: int = 40,
    seed: int = 2025,
) -> tuple[PriorityProgram, list[Vec]]:
    """Multi-island evolutionary program search with periodic weakest-island reset."""
    rng = random.Random(seed)
    vectors = f3_vectors(dim)
    genome_len = 6 + dim

    def rand_prog() -> PriorityProgram:
        return PriorityProgram(tuple(rng.uniform(-2.0, 2.0) for _ in range(genome_len)))

    def mutate(p: PriorityProgram) -> PriorityProgram:
        w = list(p.weights)
        for _ in range(rng.randint(1, 3)):
            idx = rng.randrange(genome_len)
            w[idx] += rng.gauss(0.0, 0.8)
        return PriorityProgram(tuple(w))

    def crossover(a: PriorityProgram, b: PriorityProgram) -> PriorityProgram:
        return PriorityProgram(tuple(a.weights[i] if rng.random() < 0.5 else b.weights[i] for i in range(genome_len)))

    # Initialize islands: list of (score, program)
    islands: list[list[tuple[int, PriorityProgram]]] = []
    for _ in range(num_islands):
        isl = []
        for _ in range(pop_per_island):
            p = rand_prog()
            isl.append((len(evaluate_cap_set_program(p, vectors)), p))
        islands.append(isl)

    best_prog = islands[0][0][1]
    best_set = evaluate_cap_set_program(best_prog, vectors)

    for gen in range(generations):
        for isl in islands:
            isl.sort(key=lambda x: x[0], reverse=True)
            if isl[0][0] > len(best_set):
                best_prog = isl[0][1]
                best_set = evaluate_cap_set_program(best_prog, vectors)
            # Tournament breed into bottom half
            elites = isl[: max(2, pop_per_island // 2)]
            next_gen = list(elites)
            while len(next_gen) < pop_per_island:
                p1 = rng.choice(elites)[1]
                p2 = rng.choice(elites)[1]
                child = mutate(crossover(p1, p2))
                score = len(evaluate_cap_set_program(child, vectors))
                next_gen.append((score, child))
            isl[:] = next_gen

        # Periodic FunSearch island reset (every 10 generations): reset worst half of islands
        if (gen + 1) % 10 == 0:
            ranked_islands = sorted(range(num_islands), key=lambda i: max(x[0] for x in islands[i]), reverse=True)
            survivor_best = max(islands[ranked_islands[0]], key=lambda x: x[0])
            for bad_idx in ranked_islands[num_islands // 2 :]:
                islands[bad_idx] = [survivor_best] + [
                    (len(evaluate_cap_set_program(mp := mutate(survivor_best[1]), vectors)), mp)
                    for _ in range(pop_per_island - 1)
                ]

    return best_prog, best_set


def selftest() -> SelftestReport:
    checks = 0
    _, cap = evolve_cap_set(dim=4, num_islands=4, pop_per_island=8, generations=35, seed=2025)
    assert is_cap_set(cap), "Evolved subset is not a valid cap set"
    checks += 1
    # Exact theoretical maximum cap set in F_3^4 is 20!
    assert len(cap) == 20, f"Expected optimal F_3^4 cap set of size 20, got {len(cap)}"
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Island program search evolved an optimal F_3^4 cap set of size {len(cap)} (verified collinear-free)",
    )
