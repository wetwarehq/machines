"""Formalization of Sadi Carnot's Reversible Heat Engine (1824)."""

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
    slug="carnot-engine",
    name="Carnot Engine",
    year=1824,
    authors=("Sadi Carnot",),
    category=MachineCategory.THERMODYNAMIC,
    tier=FormalizationTier.SPEC_ONLY,
    formalism="4-stroke reversible state cycle (isothermal T_H -> adiabatic -> isothermal T_C -> adiabatic) with eta = 1 - T_C/T_H",
    complexity_or_power="Universal upper bound on thermodynamic heat-engine efficiency (Second Law of Thermodynamics)",
    faithfulness_boundary="Physical thermodynamic idealization (not a computational model); formalizes exact quasi-static equations and invariants.",
    references=(
        "Carnot (1824), Réflexions sur la puissance motrice du feu, Bachelier",
        "Fermi (1937), Thermodynamics, Dover",
    ),
)

R_GAS = 8.314462618  # J / (mol * K)


@dataclass(frozen=True)
class ThermoState:
    pressure: float
    volume: float
    temperature: float


@dataclass(frozen=True)
class CarnotCycleResult:
    states: tuple[ThermoState, ThermoState, ThermoState, ThermoState, ThermoState]
    q_hot: float
    q_cold: float
    work_net: float
    delta_u_cycle: float
    delta_s_system: float
    delta_s_universe: float
    efficiency: float
    carnot_bound: float


def run_carnot_cycle(
    t_hot: float,
    t_cold: float,
    v1: float,
    v2: float,
    gamma: float = 5.0 / 3.0,
    moles: float = 1.0,
) -> CarnotCycleResult:
    """Execute the exact 4-stroke reversible Carnot cycle for an ideal gas."""
    if not (0.0 < t_cold < t_hot):
        raise ValueError("Require 0 < T_cold < T_hot")
    if not (0.0 < v1 < v2):
        raise ValueError("Require 0 < V1 < V2 for isothermal expansion")

    nR = moles * R_GAS
    cv = nR / (gamma - 1.0)

    # State 1: (P1, V1, T_H)
    s1 = ThermoState(pressure=nR * t_hot / v1, volume=v1, temperature=t_hot)

    # Stroke 1->2: Isothermal expansion at T_H from V1 to V2
    s2 = ThermoState(pressure=nR * t_hot / v2, volume=v2, temperature=t_hot)
    q12 = nR * t_hot * math.log(v2 / v1)
    w12 = q12
    du12 = 0.0
    ds12 = q12 / t_hot

    # Stroke 2->3: Adiabatic expansion T_H -> T_C (T * V^(gamma-1) = const)
    v3 = v2 * (t_hot / t_cold) ** (1.0 / (gamma - 1.0))
    s3 = ThermoState(pressure=nR * t_cold / v3, volume=v3, temperature=t_cold)
    q23 = 0.0
    du23 = cv * (t_cold - t_hot)
    w23 = -du23
    ds23 = 0.0

    # Stroke 3->4: Isothermal compression at T_C to V4 such that adiabatic compression returns to (V1, T_H)
    v4 = v1 * (t_hot / t_cold) ** (1.0 / (gamma - 1.0))
    s4 = ThermoState(pressure=nR * t_cold / v4, volume=v4, temperature=t_cold)
    q34 = nR * t_cold * math.log(v4 / v3)  # negative (heat rejected)
    w34 = q34
    du34 = 0.0
    ds34 = q34 / t_cold

    # Stroke 4->1: Adiabatic compression T_C -> T_H
    v1_ret = v4 * (t_cold / t_hot) ** (1.0 / (gamma - 1.0))
    s1_ret = ThermoState(pressure=nR * t_hot / v1_ret, volume=v1_ret, temperature=t_hot)
    q41 = 0.0
    du41 = cv * (t_hot - t_cold)
    w41 = -du41
    ds41 = 0.0

    work_net = w12 + w23 + w34 + w41
    du_total = du12 + du23 + du34 + du41
    ds_sys = ds12 + ds23 + ds34 + ds41
    ds_reservoirs = -(q12 / t_hot) - (q34 / t_cold)
    ds_univ = ds_sys + ds_reservoirs

    return CarnotCycleResult(
        states=(s1, s2, s3, s4, s1_ret),
        q_hot=q12,
        q_cold=q34,
        work_net=work_net,
        delta_u_cycle=du_total,
        delta_s_system=ds_sys,
        delta_s_universe=ds_univ,
        efficiency=work_net / q12,
        carnot_bound=1.0 - t_cold / t_hot,
    )


def selftest() -> SelftestReport:
    checks = 0
    for th, tc, gamma in ((600.0, 300.0, 5.0 / 3.0), (900.0, 300.0, 7.0 / 5.0)):
        res = run_carnot_cycle(th, tc, v1=1.0, v2=2.5, gamma=gamma)
        # Closed loop return
        assert abs(res.states[0].volume - res.states[4].volume) < 1e-12
        assert abs(res.states[0].pressure - res.states[4].pressure) < 1e-9
        # First Law: W_net = Q_H + Q_C and dU = 0
        assert abs(res.work_net - (res.q_hot + res.q_cold)) < 1e-9
        assert abs(res.delta_u_cycle) < 1e-9
        # Second Law: dS_sys = 0, dS_universe = 0
        assert abs(res.delta_s_system) < 1e-12
        assert abs(res.delta_s_universe) < 1e-12
        # Carnot efficiency theorem: eta = 1 - T_C / T_H independent of gamma
        assert abs(res.efficiency - res.carnot_bound) < 1e-12
        checks += 3

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="Closed 4-stroke cycle verified (dU=0, dS_univ=0, eta = 1 - T_C/T_H across gamma=5/3, 7/5)",
    )
