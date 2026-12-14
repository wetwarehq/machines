"""Formalization of Leó Szilárd's 1-Bit Information Engine & Landauer Erasure (1929/1961)."""

from __future__ import annotations

from dataclasses import dataclass
import math

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="szilard-engine",
    name="Szilárd Engine (1-Bit Information Engine)",
    year=1929,
    authors=("Leó Szilárd", "Rolf Landauer", "Charles H. Bennett"),
    category=MachineCategory.THERMODYNAMIC,
    tier=FormalizationTier.SPEC_ONLY,
    formalism="4-stage 1-molecule + 1-bit memory cycle: E[W_ext] = k_B T H_nat(p) <= Q_Landauer",
    complexity_or_power="Links Shannon information entropy directly to thermodynamic free energy (Landauer's principle)",
    faithfulness_boundary="Physical information-thermodynamics idealization; formalizes exact work extraction and Landauer erasure balance.",
    references=(
        "Szilárd (1929), Über die Entropieverminderung in einem thermodynamischen System, Z. Physik 53:840",
        "Landauer (1961), Irreversibility and Heat Generation in the Computing Process, IBM J. Res. Dev. 5(3)",
        "Bennett (1982), The Thermodynamics of Computation - A Review, Int. J. Theor. Phys. 21",
    ),
)

K_BOLTZMANN = 1.380649e-23  # exact SI definition (J / K)


def shannon_entropy_nats(p: float) -> float:
    if not (0.0 < p < 1.0):
        raise ValueError("Require 0 < p < 1")
    return -(p * math.log(p) + (1.0 - p) * math.log(1.0 - p))


@dataclass(frozen=True)
class SzilardCycleResult:
    temperature: float
    partition_p: float
    memory_entropy_nats: float
    expected_work_extracted: float
    landauer_min_erasure: float
    actual_erasure_cost: float
    net_work: float
    delta_s_universe: float


def run_szilard_cycle(
    temperature: float,
    partition_p: float = 0.5,
    erasure_overhead_factor: float = 1.0,
) -> SzilardCycleResult:
    """Execute the 4-stage Szilárd engine cycle (Insert -> Measure -> Expand -> Erase).

    `erasure_overhead_factor >= 1.0`: 1.0 represents reversible Landauer-limit erasure;
    > 1.0 represents irreversible dissipative erasure.
    """
    if temperature <= 0.0:
        raise ValueError("Temperature must be strictly positive")
    if erasure_overhead_factor < 1.0:
        raise ValueError("Landauer's principle forbids erasure_overhead_factor < 1.0")

    h_nat = shannon_entropy_nats(partition_p)
    # Work extracted if molecule is on left (prob p): kT ln(1/p); if right (prob 1-p): kT ln(1/(1-p))
    w_left = K_BOLTZMANN * temperature * math.log(1.0 / partition_p)
    w_right = K_BOLTZMANN * temperature * math.log(1.0 / (1.0 - partition_p))
    expected_work = partition_p * w_left + (1.0 - partition_p) * w_right

    q_landauer = K_BOLTZMANN * temperature * h_nat
    q_actual = erasure_overhead_factor * q_landauer
    net_work = expected_work - q_actual
    # Total bath entropy change: (-expected_work + q_actual) / T >= 0
    ds_univ = (q_actual - expected_work) / temperature

    return SzilardCycleResult(
        temperature=temperature,
        partition_p=partition_p,
        memory_entropy_nats=h_nat,
        expected_work_extracted=expected_work,
        landauer_min_erasure=q_landauer,
        actual_erasure_cost=q_actual,
        net_work=net_work,
        delta_s_universe=ds_univ,
    )


def selftest() -> SelftestReport:
    checks = 0
    T = 300.0

    # Witness 1: Symmetric 1-bit Szilárd engine at Landauer limit: W = k_B T ln 2, net work = 0
    sym = run_szilard_cycle(T, partition_p=0.5, erasure_overhead_factor=1.0)
    kt_ln2 = K_BOLTZMANN * T * math.log(2.0)
    assert abs(sym.expected_work_extracted - kt_ln2) / kt_ln2 < 1e-12
    assert abs(sym.net_work) < 1e-34
    assert abs(sym.delta_s_universe) < 1e-34
    checks += 3

    # Witness 2: Asymmetric partition p=0.25 matches exact Shannon entropy H_nat(0.25)
    asym = run_szilard_cycle(T, partition_p=0.25, erasure_overhead_factor=1.0)
    assert asym.expected_work_extracted < kt_ln2
    assert abs(asym.expected_work_extracted - asym.landauer_min_erasure) / kt_ln2 < 1e-12
    checks += 2

    # Witness 3: Dissipative erasure (factor=1.5) strictly loses work and produces entropy (2nd Law)
    irrev = run_szilard_cycle(T, partition_p=0.5, erasure_overhead_factor=1.5)
    assert irrev.net_work < 0.0 and irrev.delta_s_universe > 0.0
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=f"1-bit Szilard W=kT*ln2={kt_ln2:.3e} J verified; Landauer closure W_net <= 0 & dS_univ >= 0",
    )
