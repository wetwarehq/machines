"""Formalization of Jürgen Schmidhuber's Gödel Machine (2003) — bounded proof-checked self-rewriting."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="godel-machine",
    name="Gödel Machine",
    year=2003,
    authors=("Jürgen Schmidhuber",),
    category=MachineCategory.HYPERCOMPUTATION_LOGIC,
    tier=FormalizationTier.BOUNDED,
    formalism="M = <policy_ast, utility_spec, ProofChecker, ProofSearcher, Switch(p', pi) iff A |- pi : U(p') > U(p)>",
    complexity_or_power="Globally optimal self-referential self-improver (subject to proof-search complexity & Godel incompleteness)",
    faithfulness_boundary="Formal spec, independent proof kernel, and AST self-rewriting are exact; proof search is bounded to a finite-horizon decidable fragment.",
    references=(
        "Schmidhuber (2003/2007), Gödel Machines: Fully Self-Referential Optimal Universal Self-Improvers, arXiv:cs/0309048",
    ),
)


@dataclass(frozen=True)
class PolicyAST:
    """Self-modifiable decision policy mapping observation x in Z -> action (linear threshold)."""

    name: str
    slope: int
    bias: int

    def act(self, x: int) -> int:
        return 1 if (self.slope * x + self.bias) >= 0 else 0


@dataclass(frozen=True)
class EnvironmentSpec:
    """Formal finite-support environment: tuples of (observation, probability, reward_if_0, reward_if_1)."""

    outcomes: tuple[tuple[int, Fraction, Fraction, Fraction], ...]

    def __post_init__(self) -> None:
        total_p = sum((p for _, p, _, _ in self.outcomes), Fraction(0))
        assert total_p == 1, f"Probabilities must sum to 1, got {total_p}"


@dataclass(frozen=True)
class UtilityProof:
    """Independent machine-checkable proof object witnessing U(candidate) > U(current)."""

    current: PolicyAST
    candidate: PolicyAST
    # Step-by-step witness rows: (x, p, act_cur, r_cur, act_cand, r_cand)
    trace: tuple[tuple[int, Fraction, int, Fraction, int, Fraction], ...]
    claimed_u_current: Fraction
    claimed_u_candidate: Fraction


def verify_proof(env: EnvironmentSpec, proof: UtilityProof) -> bool:
    """Sound independent proof kernel: verifies every derivation step against the axioms of `env`."""
    if len(proof.trace) != len(env.outcomes):
        return False
    u_cur = Fraction(0)
    u_cand = Fraction(0)
    for (x, p, r0, r1), row in zip(env.outcomes, proof.trace):
        rx, rp, a_cur, rc_cur, a_cand, rc_cand = row
        if rx != x or rp != p:
            return False
        if a_cur != proof.current.act(x) or a_cand != proof.candidate.act(x):
            return False
        exp_r_cur = r1 if a_cur == 1 else r0
        exp_r_cand = r1 if a_cand == 1 else r0
        if rc_cur != exp_r_cur or rc_cand != exp_r_cand:
            return False
        u_cur += p * rc_cur
        u_cand += p * rc_cand

    if u_cur != proof.claimed_u_current or u_cand != proof.claimed_u_candidate:
        return False
    return u_cand > u_cur


@dataclass
class GodelMachine:
    env: EnvironmentSpec
    policy: PolicyAST
    rewrite_count: int = 0

    def attempt_switch(self, proof: UtilityProof) -> bool:
        """Commit self-rewrite p <- p' IF AND ONLY IF the independent kernel validates `proof`."""
        if proof.current != self.policy:
            return False
        if not verify_proof(self.env, proof):
            return False
        self.policy = proof.candidate
        self.rewrite_count += 1
        return True

    def search_and_self_improve(self, candidates: list[PolicyAST]) -> UtilityProof | None:
        """Bounded proof searcher: derive a formal proof object for the first provably better rewrite."""
        for cand in candidates:
            trace = []
            u_cur = Fraction(0)
            u_cand = Fraction(0)
            for x, p, r0, r1 in self.env.outcomes:
                ac = self.policy.act(x)
                an = cand.act(x)
                rc = r1 if ac == 1 else r0
                rn = r1 if an == 1 else r0
                trace.append((x, p, ac, rc, an, rn))
                u_cur += p * rc
                u_cand += p * rn
            if u_cand > u_cur:
                proof = UtilityProof(
                    current=self.policy,
                    candidate=cand,
                    trace=tuple(trace),
                    claimed_u_current=u_cur,
                    claimed_u_candidate=u_cand,
                )
                if self.attempt_switch(proof):
                    return proof
        return None


def selftest() -> SelftestReport:
    checks = 0
    env = EnvironmentSpec((
        (-2, Fraction(1, 4), Fraction(5), Fraction(0)),
        (-1, Fraction(1, 4), Fraction(3), Fraction(1)),
        (1, Fraction(1, 4), Fraction(0), Fraction(4)),
        (2, Fraction(1, 4), Fraction(0), Fraction(6)),
    ))
    initial = PolicyAST("always_1", slope=0, bias=1)  # U = (0+1+4+6)/4 = 11/4
    gm = GodelMachine(env=env, policy=initial)

    # Witness 1: Soundness guard rejects a forged proof claiming a worse policy is better
    worse = PolicyAST("always_0", slope=0, bias=-1)  # U = (5+3+0+0)/4 = 8/4 < 11/4
    forged = UtilityProof(
        current=initial,
        candidate=worse,
        trace=tuple((x, p, 1, r1, 0, Fraction(99)) for x, p, _, r1 in env.outcomes),
        claimed_u_current=Fraction(11, 4),
        claimed_u_candidate=Fraction(99),
    )
    assert gm.attempt_switch(forged) is False
    assert gm.policy == initial and gm.rewrite_count == 0
    checks += 2

    # Witness 2: Proof searcher derives and kernel verifies an optimal self-rewrite (U: 11/4 -> 18/4)
    candidates = [
        worse,
        PolicyAST("threshold_0", slope=1, bias=0),  # U = (5+3+4+6)/4 = 18/4 = 9/2!
    ]
    proof = gm.search_and_self_improve(candidates)
    assert proof is not None
    assert gm.policy.name == "threshold_0" and gm.rewrite_count == 1
    assert proof.claimed_u_current == Fraction(11, 4)
    assert proof.claimed_u_candidate == Fraction(9, 2)
    checks += 3

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"Rejected forged proof; kernel-verified self-rewrite improved U from 11/4 to 9/2",
    )
