"""Formalization of Simon Colton's HR ('Hardy-Ramanujan') Theory Formation Machine (1999)."""

from __future__ import annotations

from dataclasses import dataclass

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="hr-theory-formation",
    name="HR (Hardy-Ramanujan) Theory Formation Machine",
    year=1999,
    authors=("Simon Colton",),
    category=MachineCategory.DISCOVERY,
    tier=FormalizationTier.EXECUTABLE,
    formalism="M = <Domain D, Concepts C, ProductionRules{size, split, compose, negate}, Equivalence/Implication Extractor>",
    complexity_or_power="Automated concept invention and conjecture extraction in pure mathematics",
    faithfulness_boundary="Exact HR relational production rules and conjecture extraction on finite domains D = {1..N}.",
    references=(
        "Colton (2002/1999), Automated Theory Formation in Pure Mathematics, Springer",
        "Colton (1999), Refactorable Numbers - A Machine Invention, J. Integer Sequences 2",
    ),
)


@dataclass(frozen=True)
class Concept:
    name: str
    arity: int
    tuples: frozenset[tuple[int, ...]]
    derivation: str

    def unary_set(self) -> frozenset[int]:
        assert self.arity == 1
        return frozenset(t[0] for t in self.tuples)


def rule_size(name: str, rel: Concept, domain: tuple[int, ...]) -> Concept:
    """HR `size` production rule: from binary R(a, b), form binary (a, |{b : R(a, b)}|)."""
    assert rel.arity == 2
    counts: dict[int, int] = {x: 0 for x in domain}
    for a, _ in rel.tuples:
        if a in counts:
            counts[a] += 1
    return Concept(
        name=name,
        arity=2,
        tuples=frozenset((x, c) for x, c in counts.items()),
        derivation=f"size({rel.name})",
    )


def rule_split(name: str, rel: Concept, col: int, value: int) -> Concept:
    """HR `split` production rule: filter tuples where tuple[col] == value and project out col."""
    out = frozenset(
        tuple(v for i, v in enumerate(t) if i != col)
        for t in rel.tuples
        if t[col] == value
    )
    return Concept(
        name=name,
        arity=rel.arity - 1,
        tuples=out,
        derivation=f"split({rel.name}, col={col}, val={value})",
    )


def rule_compose_self(name: str, func_rel: Concept, pred_rel: Concept) -> Concept:
    """HR `compose` rule: {x : exists y. func_rel(x, y) and pred_rel(y, x)}."""
    assert func_rel.arity == 2 and pred_rel.arity == 2
    out = frozenset(
        (x,)
        for (x, y) in func_rel.tuples
        if (y, x) in pred_rel.tuples
    )
    return Concept(
        name=name,
        arity=1,
        tuples=out,
        derivation=f"compose({func_rel.name}, {pred_rel.name})",
    )


def rule_compose_unary(name: str, func_rel: Concept, unary_pred: Concept) -> Concept:
    """HR `compose` rule: {x : exists y. func_rel(x, y) and unary_pred(y)}."""
    assert func_rel.arity == 2 and unary_pred.arity == 1
    u = unary_pred.unary_set()
    return Concept(
        name=name,
        arity=1,
        tuples=frozenset((x,) for (x, y) in func_rel.tuples if y in u),
        derivation=f"compose({func_rel.name}, {unary_pred.name})",
    )


@dataclass(frozen=True)
class HRConjecture:
    kind: str  # "equivalence" or "implication"
    lhs: str
    rhs: str


def extract_conjectures(concepts: list[Concept]) -> list[HRConjecture]:
    unary = [c for c in concepts if c.arity == 1 and len(c.tuples) > 0]
    found: list[HRConjecture] = []
    for i, a in enumerate(unary):
        sa = a.unary_set()
        for j, b in enumerate(unary):
            if i == j:
                continue
            sb = b.unary_set()
            if sa == sb and i < j:
                found.append(HRConjecture("equivalence", a.name, b.name))
            elif sa < sb:
                found.append(HRConjecture("implication", a.name, b.name))
    return found


def selftest() -> SelftestReport:
    checks = 0
    domain = tuple(range(1, 31))

    # Base concepts: divides(d, n), is_divisor_of(n, d), odd(k), square(n)
    divides = Concept(
        name="divides",
        arity=2,
        tuples=frozenset((d, n) for n in domain for d in domain if n % d == 0),
        derivation="axiom",
    )
    has_divisor = Concept(
        name="has_divisor",
        arity=2,
        tuples=frozenset((n, d) for (d, n) in divides.tuples),
        derivation="swap(divides)",
    )
    is_odd = Concept(
        name="odd",
        arity=1,
        tuples=frozenset((x,) for x in domain if x % 2 == 1),
        derivation="axiom",
    )
    is_square = Concept(
        name="perfect_square",
        arity=1,
        tuples=frozenset((k * k,) for k in domain if k * k <= 30),
        derivation="axiom",
    )

    # HR invents tau(n), prime(n), odd_tau(n), and refactorable(n) (tau(n) | n)!
    tau = rule_size("tau", has_divisor, domain)
    prime = rule_split("prime", tau, col=1, value=2)
    odd_tau = rule_compose_unary("odd_tau", tau, is_odd)
    refactorable = rule_compose_self("refactorable", tau, divides)

    assert prime.unary_set() == frozenset({2, 3, 5, 7, 11, 13, 17, 19, 23, 29})
    checks += 1
    # OEIS A033950 refactorable numbers <= 30: 1, 2, 8, 9, 12, 18, 24
    assert refactorable.unary_set() == frozenset({1, 2, 8, 9, 12, 18, 24})
    checks += 1

    # Conjecture extraction discovers odd_tau(n) <=> perfect_square(n)!
    conjs = extract_conjectures([prime, odd_tau, is_square, refactorable])
    assert any(
        c.kind == "equivalence" and {c.lhs, c.rhs} == {"odd_tau", "perfect_square"}
        for c in conjs
    ), f"Missed odd_tau <=> perfect_square: {conjs}"
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="HR invented tau, prime, refactorable (OEIS A033950), and conjectured odd_tau <=> perfect_square",
    )
