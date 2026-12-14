"""Formalization of Fajtlowicz's Graffiti & Davila's TxGraffiti Conjecture Machine (1986/2024)."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="graffiti-conjecture-machine",
    name="Graffiti / TxGraffiti Conjecture Machine",
    year=1986,
    authors=("Siemion Fajtlowicz", "Randy Davila"),
    category=MachineCategory.DISCOVERY,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <GraphDB, Invariants, CandidateBounds, DalmatianHeuristic(valid + sharp + non-dominated)>",
    complexity_or_power="Automated graph-theory conjecture generator via Dalmatian pruning",
    faithfulness_boundary="Exact graph invariants and Dalmatian filtering over finite graph databases; outputs are conjectures, not proofs.",
    references=(
        "Fajtlowicz (1988), On Conjectures of Graffiti, Discrete Math. 72:113-118",
        "Davila (2024), Automated Conjecturing in Mathematics with TxGraffiti, arXiv:2409.19379",
    ),
)


@dataclass(frozen=True)
class Graph:
    name: str
    n: int
    edges: frozenset[tuple[int, int]]

    def neighbors(self, v: int) -> set[int]:
        return {b if a == v else a for a, b in self.edges if a == v or b == v}

    def degrees(self) -> list[int]:
        return [len(self.neighbors(v)) for v in range(self.n)]


def make_graph(name: str, n: int, edges: list[tuple[int, int]]) -> Graph:
    norm = frozenset((min(u, v), max(u, v)) for u, v in edges if u != v)
    return Graph(name=name, n=n, edges=norm)


def independence_number(g: Graph) -> int:
    """Exact alpha(G): size of largest independent set."""
    for k in range(g.n, 0, -1):
        for subset in combinations(range(g.n), k):
            s = set(subset)
            if all((min(u, v), max(u, v)) not in g.edges for u, v in combinations(s, 2)):
                return k
    return 0


def domination_number(g: Graph) -> int:
    """Exact gamma(G): size of smallest dominating set."""
    all_v = set(range(g.n))
    for k in range(1, g.n + 1):
        for subset in combinations(range(g.n), k):
            covered = set(subset)
            for v in subset:
                covered |= g.neighbors(v)
            if covered == all_v:
                return k
    return g.n


def matching_number(g: Graph) -> int:
    """Exact mu(G): size of maximum matching."""
    edges = list(g.edges)
    best = 0

    def backtrack(idx: int, used: set[int], count: int) -> None:
        nonlocal best
        if count > best:
            best = count
        if count + (len(edges) - idx) <= best:
            return
        for i in range(idx, len(edges)):
            u, v = edges[i]
            if u not in used and v not in used:
                used.add(u)
                used.add(v)
                backtrack(i + 1, used, count + 1)
                used.remove(u)
                used.remove(v)

    backtrack(0, set(), 0)
    return best


def havel_hakimi_residue(g: Graph) -> int:
    """Fajtlowicz's residue R(G): number of zeros left after Havel-Hakimi degree-sequence reduction."""
    seq = sorted(g.degrees(), reverse=True)
    while seq and seq[0] > 0:
        d = seq.pop(0)
        for i in range(min(d, len(seq))):
            seq[i] -= 1
        seq.sort(reverse=True)
    return len(seq)


@dataclass(frozen=True)
class Conjecture:
    target: str
    relation: str  # "<=" or ">="
    expression: str
    touch_count: int


def dalmatian_conjecture(
    graphs: list[Graph],
    target_name: str,
    target_fn: Callable[[Graph], float],
    candidates: list[tuple[str, Callable[[Graph], float]]],
    upper: bool = True,
) -> list[Conjecture]:
    """Run Fajtlowicz's Dalmatian heuristic: keep only valid, sharp, non-dominated bounds."""
    target_vals = [target_fn(g) for g in graphs]
    valid: list[tuple[str, list[float], int]] = []

    for expr, fn in candidates:
        vals = [fn(g) for g in graphs]
        if upper:
            if not all(t <= v + 1e-12 for t, v in zip(target_vals, vals)):
                continue
        else:
            if not all(t >= v - 1e-12 for t, v in zip(target_vals, vals)):
                continue
        touches = sum(1 for t, v in zip(target_vals, vals) if abs(t - v) < 1e-12)
        if touches == 0:
            continue
        valid.append((expr, vals, touches))

    # Sort by sharpness (touch count descending), then keep only conjectures that strictly improve on >=1 graph
    valid.sort(key=lambda item: (-item[2], item[0]))
    accepted: list[tuple[str, list[float], int]] = []
    for expr, vals, touches in valid:
        if not accepted:
            accepted.append((expr, vals, touches))
            continue
        # Must strictly beat the best existing bound on at least one graph in the database
        improves = False
        for i in range(len(graphs)):
            if upper:
                best_so_far = min(a[1][i] for a in accepted)
                if vals[i] < best_so_far - 1e-12:
                    improves = True
                    break
            else:
                best_so_far = max(a[1][i] for a in accepted)
                if vals[i] > best_so_far + 1e-12:
                    improves = True
                    break
        if improves:
            accepted.append((expr, vals, touches))

    rel = "<=" if upper else ">="
    return [Conjecture(target_name, rel, expr, touches) for expr, _, touches in accepted]


def canonical_graph_db() -> list[Graph]:
    return [
        make_graph("K3", 3, [(0, 1), (1, 2), (0, 2)]),
        make_graph("K4", 4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
        make_graph("C4", 4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
        make_graph("C5", 5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
        make_graph("C6", 6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
        make_graph("P4", 4, [(0, 1), (1, 2), (2, 3)]),
        make_graph("P5", 5, [(0, 1), (1, 2), (2, 3), (3, 4)]),
        make_graph("S5", 5, [(0, 1), (0, 2), (0, 3), (0, 4)]),
        make_graph("K2,3", 5, [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4)]),
        make_graph("Prism6", 6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (0, 3), (1, 4), (2, 5)]),
    ]


def selftest() -> SelftestReport:
    checks = 0
    db = canonical_graph_db()

    # Witness 1: Dalmatian upper bounds on domination number gamma(G)
    upper_candidates = [
        ("alpha", independence_number),
        ("mu", matching_number),
        ("n/2", lambda g: g.n / 2.0),
        ("n - Delta", lambda g: g.n - max(g.degrees())),
        ("n", lambda g: float(g.n)),  # strictly dominated -> Dalmatian MUST prune!
    ]
    dom_conjs = dalmatian_conjecture(db, "gamma", domination_number, upper_candidates, upper=True)
    exprs = {c.expression for c in dom_conjs}
    assert "alpha" in exprs and "mu" in exprs
    assert "n" not in exprs, "Dalmatian heuristic failed to prune dominated bound gamma <= n"
    checks += 2

    # Witness 2: Dalmatian lower bound rediscovers Fajtlowicz's classic alpha(G) >= R(G) (Residue)!
    lower_candidates = [
        ("R(G)", havel_hakimi_residue),
        ("gamma", domination_number),
        ("1", lambda g: 1.0),  # dominated by R(G) and gamma
    ]
    alpha_conjs = dalmatian_conjecture(db, "alpha", independence_number, lower_candidates, upper=False)
    alpha_exprs = {c.expression for c in alpha_conjs}
    assert "R(G)" in alpha_exprs
    assert "1" not in alpha_exprs
    checks += 2

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Dalmatian discovered gamma <= {sorted(exprs)} and alpha >= {sorted(alpha_exprs)} (pruned dominated bounds)",
    )
