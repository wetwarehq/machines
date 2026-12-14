"""Common specification contract implemented by every machine formalization."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re


class FormalizationTier(str, Enum):
    """Degree to which the machine's semantics execute faithfully in code."""

    EXECUTABLE = "executable"
    BOUNDED = "bounded"
    SPEC_ONLY = "spec-only"


class MachineCategory(str, Enum):
    """Conceptual lineage of the machine."""

    FOUNDATIONAL = "foundational"
    QUANTUM_RELATIVISTIC = "quantum-relativistic"
    STOCHASTIC = "stochastic"
    DISCOVERY = "discovery"
    HYPERCOMPUTATION_LOGIC = "hypercomputation-logic"
    THERMODYNAMIC = "thermodynamic"


class NonExecutableBoundaryError(RuntimeError):
    """Raised when an invocation crosses a computability or physical boundary.

    Examples: invoking an uncomputable oracle (such as 0'), evaluating a
    non-periodic transfinite limit ordinal in an Infinite-Time Turing Machine,
    or testing exact zero equality over arbitrary uncomputable reals in a BSS
    machine.
    """


@dataclass(frozen=True)
class MachineSpec:
    """Required metadata record exported as `SPEC` by every `machine.py`."""

    slug: str
    name: str
    year: int
    authors: tuple[str, ...]
    category: MachineCategory
    tier: FormalizationTier
    formalism: str
    complexity_or_power: str
    faithfulness_boundary: str
    references: tuple[str, ...]


@dataclass(frozen=True)
class SelftestReport:
    """Structured result returned by each machine's `selftest()`."""

    slug: str
    passed: bool
    checks: int
    summary: str


_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def validate_spec(spec: MachineSpec, expected_slug: str) -> list[str]:
    """Return a list of schema/invariant violations for a MachineSpec."""
    errors: list[str] = []
    if not isinstance(spec, MachineSpec):
        return [f"SPEC must be MachineSpec, got {type(spec).__name__}"]
    if not _SLUG_RE.match(spec.slug):
        errors.append(f"invalid slug format: {spec.slug!r}")
    if spec.slug != expected_slug:
        errors.append(f"SPEC.slug {spec.slug!r} != folder name {expected_slug!r}")
    if not spec.name.strip():
        errors.append("SPEC.name must be non-empty")
    if not (1700 <= spec.year <= 2030):
        errors.append(f"SPEC.year out of range: {spec.year}")
    if not spec.authors:
        errors.append("SPEC.authors must be non-empty")
    if not isinstance(spec.category, MachineCategory):
        errors.append(f"invalid category: {spec.category!r}")
    if not isinstance(spec.tier, FormalizationTier):
        errors.append(f"invalid tier: {spec.tier!r}")
    if not spec.formalism.strip():
        errors.append("SPEC.formalism must be non-empty")
    if not spec.complexity_or_power.strip():
        errors.append("SPEC.complexity_or_power must be non-empty")
    if not spec.faithfulness_boundary.strip():
        errors.append("SPEC.faithfulness_boundary must be non-empty")
    if not spec.references:
        errors.append("SPEC.references must contain at least one citation")
    return errors
