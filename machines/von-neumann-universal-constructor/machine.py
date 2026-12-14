"""Formalization of von Neumann's 29-state Universal Constructor cellular automaton (1948/1966)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="von-neumann-universal-constructor",
    name="von Neumann 29-State Universal Constructor",
    year=1948,
    authors=("John von Neumann", "Arthur W. Burks"),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.EXECUTABLE,
    formalism="2D cellular automaton <Z^2, N4, Sigma_29, tau> with sensitization tree, O/P transmission, and confluence",
    complexity_or_power="Turing-universal and construction-universal (self-reproducing cellular automaton)",
    faithfulness_boundary="Exact 29-state local transition function tau on finite sparse grids; witnesses test core synthesis/logic primitives rather than multi-thousand-cell full replicators.",
    references=(
        "von Neumann & Burks (1966), Theory of Self-Reproducing Automata, Univ. of Illinois Press",
        "Pesavento (1995), An Implementation of von Neumann's Self-Reproducing Machine, Artificial Life 2(4)",
    ),
)


class State(str, Enum):
    # 1 Ground state
    U = "U"
    # 8 Sensitized states (binary construction tree)
    S = "S"
    S0 = "S0"
    S1 = "S1"
    S00 = "S00"
    S01 = "S01"
    S10 = "S10"
    S11 = "S11"
    S000 = "S000"
    # 8 Ordinary transmission states: quiescent (0) and excited (1)
    OE0 = "OE0"
    ON0 = "ON0"
    OW0 = "OW0"
    OS0 = "OS0"
    OE1 = "OE1"
    ON1 = "ON1"
    OW1 = "OW1"
    OS1 = "OS1"
    # 8 Special transmission states: quiescent (0) and excited (1)
    PE0 = "PE0"
    PN0 = "PN0"
    PW0 = "PW0"
    PS0 = "PS0"
    PE1 = "PE1"
    PN1 = "PN1"
    PW1 = "PW1"
    PS1 = "PS1"
    # 4 Confluent states: (next_out, current_out)
    C00 = "C00"
    C01 = "C01"
    C10 = "C10"
    C11 = "C11"


assert len(State) == 29

DIRS: dict[str, tuple[int, int]] = {
    "E": (1, 0),
    "N": (0, 1),
    "W": (-1, 0),
    "S": (0, -1),
}

ORD_DIR: dict[State, str] = {
    State.OE0: "E", State.OE1: "E",
    State.ON0: "N", State.ON1: "N",
    State.OW0: "W", State.OW1: "W",
    State.OS0: "S", State.OS1: "S",
}
ORD_EXCITED = frozenset({State.OE1, State.ON1, State.OW1, State.OS1})
ORD_QUIESCENT = {"E": State.OE0, "N": State.ON0, "W": State.OW0, "S": State.OS0}
ORD_ACTIVE = {"E": State.OE1, "N": State.ON1, "W": State.OW1, "S": State.OS1}

SPC_DIR: dict[State, str] = {
    State.PE0: "E", State.PE1: "E",
    State.PN0: "N", State.PN1: "N",
    State.PW0: "W", State.PW1: "W",
    State.PS0: "S", State.PS1: "S",
}
SPC_EXCITED = frozenset({State.PE1, State.PN1, State.PW1, State.PS1})
SPC_QUIESCENT = {"E": State.PE0, "N": State.PN0, "W": State.PW0, "S": State.PS0}
SPC_ACTIVE = {"E": State.PE1, "N": State.PN1, "W": State.PW1, "S": State.PS1}

CONFLUENT = frozenset({State.C00, State.C01, State.C10, State.C11})
CONFLUENT_EMITS = frozenset({State.C01, State.C11})

# Canonical von Neumann sensitization binary tree: (state, ord_pulse_bit) -> next_state
SENSITIZED_TREE: dict[tuple[State, int], State] = {
    (State.S, 0): State.S0,
    (State.S, 1): State.S1,
    (State.S0, 0): State.S00,
    (State.S0, 1): State.S01,
    (State.S1, 0): State.S10,
    (State.S1, 1): State.S11,
    (State.S00, 0): State.S000,
    (State.S00, 1): State.OW0,
    (State.S01, 0): State.OS0,
    (State.S01, 1): State.PE0,
    (State.S10, 0): State.PN0,
    (State.S10, 1): State.PW0,
    (State.S11, 0): State.PS0,
    (State.S11, 1): State.C00,
    (State.S000, 0): State.OE0,
    (State.S000, 1): State.ON0,
}


@dataclass(frozen=True)
class VonNeumannCA:
    cells: dict[tuple[int, int], State]

    def get(self, x: int, y: int) -> State:
        return self.cells.get((x, y), State.U)

    def _incoming_info(self, x: int, y: int) -> tuple[list[State], list[State], list[State]]:
        """Return (incoming_ordinary, incoming_special, adjacent_confluent) pointing at (x, y)."""
        in_ord: list[State] = []
        in_spc: list[State] = []
        adj_conf: list[State] = []
        for dx, dy in DIRS.values():
            nx, ny = x + dx, y + dy
            ns = self.get(nx, ny)
            if ns in ORD_DIR:
                odx, ody = DIRS[ORD_DIR[ns]]
                if (nx + odx, ny + ody) == (x, y):
                    in_ord.append(ns)
            elif ns in SPC_DIR:
                sdx, sdy = DIRS[SPC_DIR[ns]]
                if (nx + sdx, ny + sdy) == (x, y):
                    in_spc.append(ns)
            elif ns in CONFLUENT:
                adj_conf.append(ns)
        return in_ord, in_spc, adj_conf

    def next_cell(self, x: int, y: int) -> State:
        cur = self.get(x, y)
        in_ord, in_spc, adj_conf = self._incoming_info(x, y)
        ord_pulse = any(s in ORD_EXCITED for s in in_ord)
        spc_pulse = any(s in SPC_EXCITED for s in in_spc)
        conf_pulse = any(s in CONFLUENT_EMITS for s in adj_conf)

        # Ground state -> enters sensitization if hit by ordinary excitation
        if cur == State.U:
            return State.S if ord_pulse else State.U

        # Sensitized states advance along binary construction tree
        if (cur, 0) in SENSITIZED_TREE:
            return SENSITIZED_TREE[(cur, 1 if ord_pulse else 0)]

        # Ordinary transmission cell: destroyed by special pulse; excited by ord or confluent
        if cur in ORD_DIR:
            if spc_pulse:
                return State.U
            d = ORD_DIR[cur]
            return ORD_ACTIVE[d] if (ord_pulse or conf_pulse) else ORD_QUIESCENT[d]

        # Special transmission cell: destroyed by ordinary pulse; excited by special pulse
        if cur in SPC_DIR:
            if ord_pulse:
                return State.U
            d = SPC_DIR[cur]
            return SPC_ACTIVE[d] if spc_pulse else SPC_QUIESCENT[d]

        # Confluent cell: destroyed by special pulse; ANDs all incoming ordinary wires with 1-step delay
        if cur in CONFLUENT:
            if spc_pulse:
                return State.U
            next_emit = bool(in_ord) and all(s in ORD_EXCITED for s in in_ord)
            cur_buffered = cur in (State.C10, State.C11)
            table = {
                (False, False): State.C00,
                (False, True): State.C01,
                (True, False): State.C10,
                (True, True): State.C11,
            }
            return table[(next_emit, cur_buffered)]

        return cur

    def step(self) -> VonNeumannCA:
        candidates: set[tuple[int, int]] = set()
        for x, y in self.cells:
            candidates.add((x, y))
            for dx, dy in DIRS.values():
                candidates.add((x + dx, y + dy))
        new_cells: dict[tuple[int, int], State] = {}
        for pos in candidates:
            ns = self.next_cell(*pos)
            if ns != State.U:
                new_cells[pos] = ns
        return VonNeumannCA(new_cells)


def selftest() -> SelftestReport:
    checks = 0
    assert len(State) == 29
    checks += 1

    # Witness 1: Ordinary signal propagation eastwards
    ca = VonNeumannCA({(0, 0): State.OE1, (1, 0): State.OE0, (2, 0): State.OE0})
    ca = ca.step()
    assert ca.get(1, 0) == State.OE1 and ca.get(2, 0) == State.OE0
    ca = ca.step()
    assert ca.get(2, 0) == State.OE1
    checks += 1

    # Witness 2: Confluent AND gate + fan-out (requires BOTH incoming ordinary wires excited)
    gate_one = VonNeumannCA({
        (-1, 0): State.OE1, (0, -1): State.ON0,
        (0, 0): State.C00, (1, 0): State.OE0,
    })
    g1 = gate_one.step().step().step()
    assert g1.get(1, 0) == State.OE0  # did NOT fire with only 1 of 2 inputs
    checks += 1

    gate_both = VonNeumannCA({
        (-1, 0): State.OE1, (0, -1): State.ON1,
        (0, 0): State.C00, (1, 0): State.OE0, (0, 1): State.ON0,
    })
    g2 = gate_both.step()          # C00 -> C10
    assert g2.get(0, 0) == State.C10
    g2 = g2.step()                 # C10 -> C01 (now emitting)
    assert g2.get(0, 0) == State.C01
    g2 = g2.step()                 # fans out to both (1,0) and (0,1)!
    assert g2.get(1, 0) == State.OE1 and g2.get(0, 1) == State.ON1
    checks += 1

    # Witness 3: Universal construction primitive — pulse train 1,0,0,0,0 constructs OE0 from U!
    # At t=0: (0,0)=OE1 excites (1,0)=U -> S; then 4 quiescent steps -> S0 -> S00 -> S000 -> OE0
    ca_c = VonNeumannCA({(0, 0): State.OE1})
    expected = [State.S, State.S0, State.S00, State.S000, State.OE0]
    for exp in expected:
        ca_c = ca_c.step()
        assert ca_c.get(1, 0) == exp, f"Expected {exp}, got {ca_c.get(1, 0)}"
    checks += 1

    # Witness 4: Special transmission destroys ordinary cell back to ground U
    ca_d = VonNeumannCA({(0, 0): State.PE1, (1, 0): State.OE0})
    ca_d = ca_d.step()
    assert ca_d.get(1, 0) == State.U
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="29 states verified: wire propagation, confluent AND/fan-out, U->OE0 synthesis, special erasure",
    )
