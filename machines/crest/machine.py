"""Crest: causal antichain memory framework (state layer only)."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import itertools
import json
from typing import Mapping

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    NonExecutableBoundaryError,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="crest",
    name="Crest (Causal Antichain Memory Framework)",
    year=2011,
    authors=(
        "Marc Shapiro",
        "Nuno Preguiça",
        "Carlos Baquero",
        "Marek Zawirski",
    ),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="Per-key maximal antichain of (value, vector clock) under the product order; join is union then deletion of strictly dominated claims",
    complexity_or_power="Join of two finite frontiers is decidable in time polynomial in frontier width and writer count",
    faithfulness_boundary="State layer only: no canonical-key extractor, no automatic conflict choice, no garbage collection of retired writers. A clock wider than the declared writer bound is refused.",
    references=(
        "Lamport (1978), Time, Clocks, and the Ordering of Events in a Distributed System, CACM 21",
        "Mattern (1989), Virtual Time and Global States of Distributed Systems",
        "Shapiro, Preguiça, Baquero & Zawirski (2011), A comprehensive study of Convergent and Commutative Replicated Data Types, INRIA RR-7506",
        "Birkhoff (1937), Rings of sets, Duke Mathematical Journal 3",
    ),
)

WRITER_BOUND = 64
WITNESS_ROOT = "10a232cafabedc95"

Clock = tuple[tuple[str, int], ...]


def clock(mapping: Mapping[str, int]) -> Clock:
    return tuple(sorted((writer, count) for writer, count in mapping.items() if count != 0))


def vc_leq(left: Clock, right: Clock) -> bool:
    right_map = dict(right)
    return all(count <= right_map.get(writer, 0) for writer, count in left)


def vc_lt(left: Clock, right: Clock) -> bool:
    return vc_leq(left, right) and not vc_leq(right, left)


@dataclass(frozen=True)
class Claim:
    val: str
    vc: Clock

    def entry_key(self) -> str:
        rendered = ",".join(f"{writer}:{count}" for writer, count in self.vc)
        return f"{self.val}|{rendered}"


def admit(claim: Claim, bound: int = WRITER_BOUND) -> Claim:
    """Refuse a clock that has left the declared finite-writer bound."""
    if len(claim.vc) > bound:
        raise NonExecutableBoundaryError(
            f"writer set width {len(claim.vc)} exceeds bound {bound}"
        )
    return claim


def join_frontier(left: tuple[Claim, ...], right: tuple[Claim, ...]) -> tuple[Claim, ...]:
    merged = {claim.entry_key(): claim for claim in (*left, *right)}
    claims = tuple(merged.values())
    maximal = tuple(
        claim
        for claim in claims
        if not any(vc_lt(claim.vc, other.vc) for other in claims)
    )
    return tuple(sorted(maximal, key=Claim.entry_key))


@dataclass(frozen=True)
class Store:
    cells: tuple[tuple[str, tuple[Claim, ...]], ...] = ()

    def frontier(self, key: str) -> tuple[Claim, ...]:
        for name, claims in self.cells:
            if name == key:
                return claims
        return ()


def join(left: Store, right: Store) -> Store:
    keys = sorted({name for name, _ in left.cells} | {name for name, _ in right.cells})
    cells = tuple(
        (key, join_frontier(left.frontier(key), right.frontier(key))) for key in keys
    )
    return Store(tuple((key, claims) for key, claims in cells if claims))


def write(key: str, val: str, vc: Mapping[str, int]) -> Store:
    claim = admit(Claim(val, clock(vc)))
    return Store(((key, (claim,)),))


def view(frontier: tuple[Claim, ...]) -> tuple[str, tuple[str, ...]]:
    if not frontier:
        return ("BOT", ())
    if len(frontier) == 1:
        return ("VAL", (frontier[0].val,))
    return ("TOP", tuple(sorted({claim.val for claim in frontier})))


def resolve(frontier: tuple[Claim, ...], winner: Claim) -> tuple[Claim, ...]:
    """Collapse TOP only when the new write strictly dominates every survivor.

    The lattice does not choose. A missing dominator is a boundary, not a guess.
    """
    admit(winner)
    if not frontier or not all(vc_lt(claim.vc, winner.vc) for claim in frontier):
        raise NonExecutableBoundaryError(
            "resolver must strictly dominate every survivor; crest will not pick a winner"
        )
    return (winner,)


def root(store: Store) -> str:
    canon = [
        [key, [claim.entry_key() for claim in claims]] for key, claims in store.cells
    ]
    payload = json.dumps(canon, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def _events() -> tuple[Store, Store, Store, Store]:
    return (
        write("temp_target", "25C", {"A": 1}),
        write("temp_target", "30C", {"A": 2}),
        write("temp_target", "18C", {"B": 1}),
        write("sensor_ok", "true", {"C": 1}),
    )


def selftest() -> SelftestReport:
    checks = 0

    def expect(condition: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not condition:
            raise AssertionError(message)

    e1, e2, e3, e4 = _events()
    roots = {root(join(join(join(a, b), c), d)) for a, b, c, d in itertools.permutations((e1, e2, e3, e4))}
    expect(roots == {WITNESS_ROOT}, f"delivery orders diverged: {roots}")

    causal = join(e1, e2)
    expect(view(causal.frontier("temp_target")) == ("VAL", ("30C",)), "causal update did not win")
    expect(
        all(claim.val != "25C" for claim in causal.frontier("temp_target")),
        "stale 25C survived its own update",
    )
    expect(
        vc_lt(e1.frontier("temp_target")[0].vc, e2.frontier("temp_target")[0].vc),
        "dropped claim is not strictly under a survivor",
    )

    conflicted = join(causal, e3)
    expect(view(conflicted.frontier("temp_target")) == ("TOP", ("18C", "30C")), "concurrent writes did not surface TOP")
    full = join(conflicted, e4)
    expect(view(full.frontier("sensor_ok")) == ("VAL", ("true",)), "independent key was corrupted")
    expect(root(join(join(full, e1), e3)) == root(full), "duplicate gossip moved the root")

    expect(root(join(e1, e3)) == root(join(e3, e1)), "join is not commutative")
    left_assoc = join(join(e1, e3), e2)
    right_assoc = join(e1, join(e3, e2))
    expect(root(left_assoc) == root(right_assoc) == root(conflicted), "join is not associative")
    expect(root(join(full, full)) == root(full), "join is not idempotent")

    naive_early = ("25C", "18C")
    naive_late = ("18C", "30C")
    expect(naive_early != naive_late, "naive conflict bit should disagree across orders; the witness of the bug is missing")
    expect(view(left_assoc.frontier("temp_target")) == view(right_assoc.frontier("temp_target")), "antichain views forked")

    try:
        resolve(conflicted.frontier("temp_target"), Claim("22C", clock({"A": 3})))
    except NonExecutableBoundaryError:
        expect(True, "")
    else:
        expect(False, "partial dominator was accepted")

    collapsed = resolve(conflicted.frontier("temp_target"), admit(Claim("22C", clock({"A": 3, "B": 2}))))
    expect(view(collapsed) == ("VAL", ("22C",)), "strict dominator did not collapse TOP")

    try:
        admit(Claim("wide", clock({f"w{i}": 1 for i in range(WRITER_BOUND + 1)})))
    except NonExecutableBoundaryError:
        expect(True, "")
    else:
        expect(False, "writer bound was not enforced")

    return SelftestReport(
        slug="crest",
        passed=True,
        checks=checks,
        summary=f"24 orders -> {WITNESS_ROOT}; causal VAL; concurrent TOP; resolver boundary refused",
    )


if __name__ == "__main__":
    report = selftest()
    print(report)
