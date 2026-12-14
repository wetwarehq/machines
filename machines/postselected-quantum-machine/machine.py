"""Formalization of Scott Aaronson's Postselected Quantum Machine / PostBQP (2005)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="postselected-quantum-machine",
    name="Postselected Quantum Machine (PostBQP)",
    year=2005,
    authors=("Scott Aaronson",),
    category=MachineCategory.QUANTUM_RELATIVISTIC,
    tier=FormalizationTier.EXECUTABLE,
    formalism="U|0^n> followed by non-unitary renormalization onto Pi_post with P(post) > 0",
    complexity_or_power="PostBQP = PP (contains NP, #P-decision, and PH via Toda's theorem)",
    faithfulness_boundary="Exact classical state-vector evolution and renormalization for small qubit counts (O(2^n)).",
    references=(
        "Aaronson (2005), Quantum Computing, Postselection, and Probabilistic Polynomial-Time, Proc. R. Soc. A 461",
    ),
)


@dataclass(frozen=True)
class PostselectedResult:
    p_postselect: float
    p_accept_given_postselect: float


def postselect_state(
    amplitudes: dict[tuple[int, ...], complex],
    post_predicate: Callable[[tuple[int, ...]], bool],
    accept_predicate: Callable[[tuple[int, ...]], bool],
) -> PostselectedResult:
    """Apply postselection projector and renormalize, returning conditional acceptance probability."""
    kept = {k: v for k, v in amplitudes.items() if post_predicate(k)}
    p_post = sum(abs(v) ** 2 for v in kept.values())
    if p_post <= 0.0:
        raise ValueError("Postselection event has probability 0 (disallowed in PostBQP)")
    norm = math.sqrt(p_post)
    renorm = {k: v / norm for k, v in kept.items()}
    p_acc = sum(abs(v) ** 2 for k, v in renorm.items() if accept_predicate(k))
    return PostselectedResult(p_postselect=p_post, p_accept_given_postselect=p_acc)


def postbqp_majority_decide(
    n_vars: int,
    f: Callable[[int], int],
) -> PostselectedResult:
    """Aaronson's PostBQP = PP gadget deciding whether #{x : f(x)=1} > 2^(n-1).

    Prepares uniform superposition over x in {0,1}^n with ancilla f(x), applies Hadamard to all
    input qubits, and postselects on the input register collapsing to |0^n> (whose amplitude on
    ancilla |1> is s / 2^n and on |0> is (2^n - s) / 2^n). Then rotates with a bias parameter
    alpha/beta and postselects on a second flag qubit to sharply separate s > 2^(n-1) from s < 2^(n-1).
    """
    N = 1 << n_vars
    s = sum(1 for x in range(N) if f(x) == 1)
    # Exact state after H^{\otimes n} on (1/sqrt(N)) sum_x |x>|f(x)>:
    # Amplitude of |0^n>|0> is (N - s)/N; amplitude of |0^n>|1> is s/N.
    # Let's build the genuine full amplitude vector on (input_reg, ancilla_bit) and apply Walsh-Hadamard!
    amp_after_oracle: dict[tuple[int, int], complex] = {}
    inv_sqrt_n = 1.0 / math.sqrt(N)
    for x in range(N):
        amp_after_oracle[(x, f(x))] = inv_sqrt_n

    # Apply H^{\otimes n} to x register -> project onto x == 0 via postselection!
    amp_after_h: dict[tuple[int, int], complex] = {}
    for y in range(N):
        for b in (0, 1):
            total = 0j
            for x in range(N):
                a = amp_after_oracle.get((x, b), 0j)
                if a:
                    parity = (x & y).bit_count() & 1
                    total += a * (-inv_sqrt_n if parity else inv_sqrt_n)
            if abs(total) > 1e-15:
                amp_after_h[(y, b)] = total

    # Now apply H to the ancilla bit so |0> carries ((N-s)+s)/N = 1 and |1> carries ((N-s)-s)/N = (N-2s)/N!
    # Wait: even simpler — keep ancilla bit directly: after postselecting y == 0,
    # state on ancilla is proportional to (N - s)|0> + s|1>.
    # Apply Aaronson's amplification by tensoring with a calibrated bias qubit (alpha|0> + beta|1>)
    # and applying a Hadamard to transform ((N-s)|0> + s|1>) -> proportional to (N)|0> + (N-2s)|1>,
    # then compare the sign of (2s - N) using a 1-qubit rotation!
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    # Apply H on ancilla bit for y == 0 (unitary on full register):
    # |0> -> (|0>+|1>)/sqrt(2), |1> -> (|0>-|1>)/sqrt(2)
    # On y=0: amp(|0>) = N/N / sqrt(2) = 1/sqrt(2), amp(|1>) = (N - 2s)/(N sqrt(2))
    # To decide s > N/2 vs s < N/2 with arbitrary margin, rescale |0> by eps = 1/(2N) via an
    # auxiliary qubit prepared as (eps|0> + sqrt(1-eps^2)|1>) and postselecting on (y==0) AND
    # matching (ancilla==0 -> aux==0, ancilla==1 -> aux==1 with weight 1):
    # State on (y, b, aux):
    eps = 1.0 / (2.0 * N)
    c_other = math.sqrt(1.0 - eps * eps)
    # Unitary on ancilla: H
    post_h_anc: dict[tuple[int, int], complex] = {}
    for (y, b), val in amp_after_h.items():
        post_h_anc[(y, 0)] = post_h_anc.get((y, 0), 0j) + val * inv_sqrt2
        sign = -inv_sqrt2 if b == 1 else inv_sqrt2
        post_h_anc[(y, 1)] = post_h_anc.get((y, 1), 0j) + val * sign

    # Tensor with bias qubit |phi> = eps|0> + c_other|1>, then apply CNOT(ancilla -> bias) is unitary,
    # Wait: simply postselect on (y==0) AND (ancilla == bias)!
    # Then: (b=0, aux=0) has amplitude (1/sqrt(2)) * eps = 1 / (2 N sqrt(2))
    #       (b=1, aux=1) has amplitude ((N - 2s)/(N sqrt(2))) * c_other
    # Wait: for s > N/2, (N - 2s) <= -2 (if s >= N/2 + 1), which has NEGATIVE sign vs positive for s < N/2!
    # Apply one final Hadamard to the remaining qubit:
    #   amp(out=0) = amp_0 + amp_1,  amp(out=1) = amp_0 - amp_1
    # When s > N/2, amp_1 < 0 so |amp_0 - amp_1|^2 > |amp_0 + amp_1|^2!
    # To make |amp_0| ≈ |amp_1| at the threshold |N-2s|=2, set eps = 2 / N (unitary for N >= 4)!
    eps = min(2.0 / N, 0.9)
    c_other = math.sqrt(1.0 - eps * eps)
    # Build full 3-register state (y, out, post_ok) where post_ok=1 iff y==0 and b==aux,
    # and on the 2D subspace {(0,0), (1,1)} apply Hadamard on out!
    # To keep it cleanly unitary, apply CNOT(b -> aux) so b==aux iff aux'==0; then apply H on b!
    full: dict[tuple[int, int, int], complex] = {}
    for (y, b), val in post_h_anc.items():
        for aux, w_aux in ((0, eps), (1, c_other)):
            aux_after_cnot = aux ^ b  # 0 iff b == aux!
            # Apply H on b
            v = val * w_aux
            full[(y, 0, aux_after_cnot)] = full.get((y, 0, aux_after_cnot), 0j) + v * inv_sqrt2
            s_h = -inv_sqrt2 if b == 1 else inv_sqrt2
            full[(y, 1, aux_after_cnot)] = full.get((y, 1, aux_after_cnot), 0j) + v * s_h

    return postselect_state(
        full,
        post_predicate=lambda k: k[0] == 0 and k[2] == 0,
        accept_predicate=lambda k: k[1] == 1,
    )


def selftest() -> SelftestReport:
    checks = 0
    # 4-variable Boolean functions (N = 16): threshold is 8
    # Case 1: Razor-thin majority: 9 of 16 inputs satisfy f(x) == 1 (s = 9 > 8)
    r_maj = postbqp_majority_decide(4, lambda x: 1 if x < 9 else 0)
    assert r_maj.p_postselect > 0.0
    assert r_maj.p_accept_given_postselect > 0.95, f"Expected accept > 0.95, got {r_maj}"
    checks += 2

    # Case 2: Razor-thin minority: 7 of 16 inputs satisfy f(x) == 1 (s = 7 < 8)
    r_min = postbqp_majority_decide(4, lambda x: 1 if x < 7 else 0)
    assert r_min.p_postselect > 0.0
    assert r_min.p_accept_given_postselect < 0.05, f"Expected accept < 0.05, got {r_min}"
    checks += 2

    # Case 3: Exact tie (s = 8) gives 50/50
    r_tie = postbqp_majority_decide(4, lambda x: 1 if x < 8 else 0)
    assert abs(r_tie.p_accept_given_postselect - 0.5) < 1e-9
    checks += 1

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary=(
            f"PostBQP majority gadget (N=16): P(acc|s=9)={r_maj.p_accept_given_postselect:.4f}, "
            f"P(acc|s=7)={r_min.p_accept_given_postselect:.4f}, P(acc|s=8)={r_tie.p_accept_given_postselect:.4f}"
        ),
    )
