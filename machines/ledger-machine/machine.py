"""Formalization of the Ledger Machine: the minimal laws shared by any blockchain."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
import hashlib
from itertools import product
from math import prod

from common.protocol import (
    FormalizationTier,
    MachineCategory,
    MachineSpec,
    SelftestReport,
)

SPEC = MachineSpec(
    slug="ledger-machine",
    name="Ledger Machine (Chain-Agnostic Blockchain)",
    year=2008,
    authors=("Satoshi Nakamoto",),
    category=MachineCategory.FOUNDATIONAL,
    tier=FormalizationTier.BOUNDED,
    formalism="Replicated state machine whose step is guarded by Authority, Freshness and Conservation over a hash-linked Order",
    complexity_or_power="Finite-state per bounded supply; the guard is decidable in time linear in transaction size",
    faithfulness_boundary="Toy 11-bit group, no security. Order is given, not agreed: consensus, fees, issuance and contracts are omitted.",
    references=(
        "Nakamoto (2008), Bitcoin: A Peer-to-Peer Electronic Cash System",
        "Schnorr (1991), Efficient Signature Generation by Smart Cards, J. Cryptology 4",
        "Pedersen (1991), Non-Interactive and Information-Theoretic Secure Verifiable Secret Sharing, CRYPTO '91",
        "Cramer, Damgard & Schoenmakers (1994), Proofs of Partial Knowledge, CRYPTO '94",
        "Maxwell (2015), Confidential Transactions",
        "Wood (2014), Ethereum: A Secure Decentralised Generalised Transaction Ledger",
    ),
)

# Order-Q subgroup of Z_P^* with P = 2Q + 1. Small enough to break by hand.
P, Q = 2039, 1019
G, H = 4, 9
VALUE_BITS = 4

AUTHORITY, FRESHNESS, CONSERVATION = "authority", "freshness", "conservation"
LAWS = (AUTHORITY, FRESHNESS, CONSERVATION)


class Rejected(Exception):
    """A transaction broke the named law."""


def digest(*parts: object) -> str:
    return hashlib.sha256(repr(parts).encode()).hexdigest()


def scalar(*parts: object) -> int:
    return int(digest(*parts), 16) % Q


# --- Authority: Schnorr signatures ---


@dataclass(frozen=True)
class Signature:
    commitment: int
    response: int


def public_key(secret: int) -> int:
    return pow(G, secret, P)


def sign(secret: int, message: str) -> Signature:
    nonce = scalar("nonce", secret, message)
    commitment = pow(G, nonce, P)
    challenge = scalar(commitment, public_key(secret), message)
    return Signature(commitment, (nonce + challenge * secret) % Q)


def verify(public: int, message: str, sig: Signature) -> bool:
    challenge = scalar(sig.commitment, public, message)
    return pow(G, sig.response, P) == sig.commitment * pow(public, challenge, P) % P


# --- Hidden amounts: Pedersen commitments with bitwise range proofs ---


def commit(value: int, blind: int) -> int:
    return pow(G, value % Q, P) * pow(H, blind % Q, P) % P


@dataclass(frozen=True)
class BitProof:
    """OR-proof that `commitment` opens to 0 or 1, without saying which."""

    commitment: int
    announcements: tuple[int, int]
    challenges: tuple[int, int]
    responses: tuple[int, int]


def prove_bit(bit: int, blind: int) -> BitProof:
    c = commit(bit, blind)
    targets = (c, c * pow(G, -1, P) % P)
    fake = 1 - bit
    nonce = scalar("bit-nonce", c, blind)
    fake_challenge, fake_response = scalar("fc", c, blind), scalar("fr", c, blind)
    announce = [0, 0]
    announce[bit] = pow(H, nonce, P)
    announce[fake] = pow(H, fake_response, P) * pow(targets[fake], -fake_challenge, P) % P
    challenges, responses = [0, 0], [0, 0]
    challenges[fake], responses[fake] = fake_challenge, fake_response
    challenges[bit] = (scalar(c, *announce) - fake_challenge) % Q
    responses[bit] = (nonce + challenges[bit] * blind) % Q
    return BitProof(c, tuple(announce), tuple(challenges), tuple(responses))


def check_bit(proof: BitProof) -> bool:
    c = proof.commitment
    targets = (c, c * pow(G, -1, P) % P)
    return sum(proof.challenges) % Q == scalar(c, *proof.announcements) and all(
        pow(H, proof.responses[i], P) == proof.announcements[i] * pow(targets[i], proof.challenges[i], P) % P
        for i in (0, 1)
    )


def prove_range(value: int, blind: int) -> tuple[BitProof, ...]:
    """Prove 0 <= value < 2**VALUE_BITS for commit(value, blind)."""
    if not 0 <= value < 2**VALUE_BITS:
        raise ValueError("value is out of range")
    blinds = [scalar("bit-blind", value, blind, i) for i in range(1, VALUE_BITS)]
    first = (blind - sum(b << (i + 1) for i, b in enumerate(blinds))) % Q
    return tuple(prove_bit(value >> i & 1, b) for i, b in enumerate([first, *blinds]))


def check_range(commitment: int, proof: tuple[BitProof, ...]) -> bool:
    return (
        len(proof) == VALUE_BITS
        and all(check_bit(bit) for bit in proof)
        and prod(pow(bit.commitment, 1 << i, P) for i, bit in enumerate(proof)) % P == commitment
    )


# --- The kernel: state, transaction and guarded step ---


@dataclass(frozen=True)
class Entry:
    """A coin or an account. `amount` is a number, or a commitment on a hidden ledger."""

    key: str
    owner: int
    amount: int


@dataclass(frozen=True)
class State:
    entries: tuple[Entry, ...]
    spent: frozenset[str] = frozenset()

    def get(self, key: str) -> Entry | None:
        return next((entry for entry in self.entries if entry.key == key), None)


@dataclass(frozen=True)
class Tx:
    """Consumes `inputs`, creates or credits `outputs`. `nonce` is used by account ledgers only."""

    inputs: tuple[str, ...]
    outputs: tuple[tuple[int, int], ...]
    nonce: int = 0
    range_proofs: tuple[tuple[BitProof, ...], ...] = ()
    signatures: tuple[Signature, ...] = ()

    def body(self) -> str:
        return digest(self.inputs, self.outputs, self.nonce, self.range_proofs)


@dataclass(frozen=True)
class Ledger:
    """One chain family: how it tags a spend, balances value and rewrites state."""

    name: str
    tags: Callable[[Tx], tuple[str, ...]]
    fresh: Callable[[State, Tx], bool]
    conserved: Callable[[State, Tx], bool]
    apply: Callable[[State, Tx], tuple[Entry, ...]]


def authorized(state: State, tx: Tx) -> bool:
    owners = [entry.owner for key in tx.inputs if (entry := state.get(key))]
    return (
        len(owners) == len(tx.inputs) == len(tx.signatures) > 0
        and all(verify(owner, tx.body(), sig) for owner, sig in zip(owners, tx.signatures))
    )


def step(ledger: Ledger, state: State, tx: Tx, laws: tuple[str, ...] = LAWS) -> State:
    """Apply `tx` if it obeys `laws`. Dropping a law is only for showing that it is needed."""
    guards = {
        AUTHORITY: lambda: authorized(state, tx),
        FRESHNESS: lambda: ledger.fresh(state, tx),
        CONSERVATION: lambda: ledger.conserved(state, tx),
    }
    for law in LAWS:
        if law in laws and not guards[law]():
            raise Rejected(law)
    return State(ledger.apply(state, tx), state.spent | set(ledger.tags(tx)))


# --- Coin ledgers (public and hidden) ---


def coin_fresh(state: State, tx: Tx) -> bool:
    return len(set(tx.inputs)) == len(tx.inputs) and not state.spent & set(tx.inputs)


def coin_apply(state: State, tx: Tx) -> tuple[Entry, ...]:
    # Spent coins stay listed, so only the freshness law stops a second spend.
    made = tuple(Entry(digest(tx.body(), i), owner, amount) for i, (owner, amount) in enumerate(tx.outputs))
    return state.entries + made


def input_amounts(state: State, tx: Tx) -> list[int]:
    return [entry.amount for key in tx.inputs if (entry := state.get(key))]


def public_conserved(state: State, tx: Tx) -> bool:
    amounts = [amount for _, amount in tx.outputs]
    return min(amounts, default=0) >= 0 and sum(input_amounts(state, tx)) == sum(amounts)


def hidden_conserved(state: State, tx: Tx) -> bool:
    amounts = [amount for _, amount in tx.outputs]
    # Totals of Q or more would wrap, and equal products would no longer mean equal sums.
    most = (Q - 1) // (2**VALUE_BITS - 1)
    return (
        max(len(tx.inputs), len(amounts)) <= most
        and prod(input_amounts(state, tx)) % P == prod(amounts) % P
        and len(tx.range_proofs) == len(amounts)
        and all(check_range(amount, proof) for amount, proof in zip(amounts, tx.range_proofs))
    )


# --- Account ledgers ---


def account_tags(tx: Tx) -> tuple[str, ...]:
    return tuple(f"{key}#{tx.nonce}" for key in tx.inputs)


def account_fresh(state: State, tx: Tx) -> bool:
    used = sum(tag.rpartition("#")[0] == tx.inputs[0] for tag in state.spent)
    return len(tx.inputs) == 1 and tx.nonce == used


def account_conserved(state: State, tx: Tx) -> bool:
    amounts = [amount for _, amount in tx.outputs]
    owners = [entry.owner for entry in state.entries]
    return (
        min(amounts, default=0) >= 0
        and sum(amounts) <= sum(input_amounts(state, tx))
        and all(owners.count(owner) == 1 for owner, _ in tx.outputs)
    )


def account_apply(state: State, tx: Tx) -> tuple[Entry, ...]:
    sent = sum(amount for _, amount in tx.outputs)
    entries = [replace(e, amount=e.amount - sent) if e.key in tx.inputs else e for e in state.entries]
    for owner, amount in tx.outputs:
        entries = [replace(e, amount=e.amount + amount) if e.owner == owner else e for e in entries]
    return tuple(entries)


COINS = Ledger("coins", lambda tx: tx.inputs, coin_fresh, public_conserved, coin_apply)
HIDDEN = Ledger("hidden coins", lambda tx: tx.inputs, coin_fresh, hidden_conserved, coin_apply)
ACCOUNTS = Ledger("accounts", account_tags, account_fresh, account_conserved, account_apply)


def signed(tx: Tx, *secrets: int) -> Tx:
    return replace(tx, signatures=tuple(sign(secret, tx.body()) for secret in secrets))


# --- Order: a hash-linked log ---


@dataclass(frozen=True)
class Block:
    parent: str
    txs: tuple[Tx, ...]

    def id(self) -> str:
        return digest(self.parent, [(tx.body(), tx.signatures) for tx in self.txs])


def extend(chain: tuple[Block, ...], *txs: Tx) -> tuple[Block, ...]:
    return (*chain, Block(chain[-1].id() if chain else "genesis", txs))


def replay(ledger: Ledger, state: State, chain: tuple[Block, ...]) -> State:
    parent = "genesis"
    for block in chain:
        if block.parent != parent:
            raise Rejected("order")
        for tx in block.txs:
            state = step(ledger, state, tx)
        parent = block.id()
    return state


# --- Witness ---

ALICE, BOB, MALLORY = 11, 22, 33
PK_A, PK_B, PK_M = map(public_key, (ALICE, BOB, MALLORY))


def rejected_by(ledger: Ledger, state: State, tx: Tx) -> str | None:
    try:
        step(ledger, state, tx)
    except Rejected as error:
        return str(error)
    return None


def hidden_tx(coin: str, blind: int, values: tuple[tuple[int, int], ...]) -> Tx:
    """Spend one hidden coin into (owner, value) outputs whose blinds sum to `blind`."""
    blinds = [scalar("out", coin, i) for i in range(1, len(values))]
    blinds.insert(0, (blind - sum(blinds)) % Q)
    outputs = tuple((owner, commit(value, b)) for (owner, value), b in zip(values, blinds))
    # An out-of-range value has no honest proof; the best a cheat can do is reuse another.
    proofs = tuple(prove_range(v if 0 <= v < 2**VALUE_BITS else 0, b) for (_, v), b in zip(values, blinds))
    return Tx((coin,), outputs, range_proofs=proofs)


def scenarios() -> list[tuple[Ledger, State, Tx, dict[str, tuple[State, Tx]]]]:
    """Per ledger: a start state, a valid payment, and one attack that breaks only the named law."""
    coins = State((Entry("a", PK_A, 5),))
    pay = signed(Tx(("a",), ((PK_B, 3), (PK_A, 2))), ALICE)
    steal = Tx(("a",), ((PK_M, 5),))
    mint = signed(Tx(("a",), ((PK_A, 6),)), ALICE)

    accounts = State((Entry("alice", PK_A, 5), Entry("bob", PK_B, 0), Entry("mallory", PK_M, 0)))
    send = signed(Tx(("alice",), ((PK_B, 2),)), ALICE)
    grab = Tx(("alice",), ((PK_M, 2),))
    overdraw = signed(Tx(("alice",), ((PK_B, 6),)), ALICE)

    blind = 77
    hidden = State((Entry("a", PK_A, commit(5, blind)),))
    veiled = signed(hidden_tx("a", blind, ((PK_B, 3), (PK_A, 2))), ALICE)
    veiled_steal = hidden_tx("a", blind, ((PK_M, 5),))
    veiled_mint = signed(hidden_tx("a", blind, ((PK_A, 8), (PK_A, -3))), ALICE)

    def attacks(ledger: Ledger, state: State, good: Tx, theft: Tx, inflation: Tx) -> dict[str, tuple[State, Tx]]:
        return {
            AUTHORITY: (state, signed(theft, MALLORY)),
            FRESHNESS: (step(ledger, state, good), good),
            CONSERVATION: (state, inflation),
        }

    return [
        (COINS, coins, pay, attacks(COINS, coins, pay, steal, mint)),
        (ACCOUNTS, accounts, send, attacks(ACCOUNTS, accounts, send, grab, overdraw)),
        (HIDDEN, hidden, veiled, attacks(HIDDEN, hidden, veiled, veiled_steal, veiled_mint)),
    ]


def reachable_accounts(supply: int) -> set[tuple[int, int]]:
    """Every balance pair reachable from (supply, 0), offering every amount from -1 to supply + 1."""
    secrets = {"alice": ALICE, "bob": BOB}
    seen: set[tuple[int, int]] = set()
    queue = [(supply, 0)]
    while queue:
        pair = queue.pop()
        if pair in seen:
            continue
        seen.add(pair)
        state = State((Entry("alice", PK_A, pair[0]), Entry("bob", PK_B, pair[1])))
        for (sender, secret), amount in product(secrets.items(), range(-1, supply + 2)):
            receiver = PK_B if sender == "alice" else PK_A
            tx = signed(Tx((sender,), ((receiver, amount),)), secret)
            if rejected_by(ACCOUNTS, state, tx) is None:
                after = step(ACCOUNTS, state, tx)
                queue.append((after.entries[0].amount, after.entries[1].amount))
    return seen


def selftest() -> SelftestReport:
    checks = 0

    def check(condition: bool, what: str) -> None:
        nonlocal checks
        if not condition:
            raise AssertionError(what)
        checks += 1

    check(pow(G, Q, P) == pow(H, Q, P) == 1 and G != 1 != H, "generators have order Q")

    for ledger, start, good, attacks in scenarios():
        check(rejected_by(ledger, start, good) is None, f"{ledger.name}: valid payment accepted")
        for law, (state, attack) in attacks.items():
            check(rejected_by(ledger, state, attack) == law, f"{ledger.name}: attack stopped by {law}")
            others = tuple(other for other in LAWS if other != law)
            step(ledger, state, attack, laws=others)
            check(True, f"{ledger.name}: attack succeeds without {law}")

    # The hidden mint balances as a product; only the range proof exposes it.
    _, start, _, attacks = scenarios()[2]
    _, mint = attacks[CONSERVATION]
    check(start.entries[0].amount == prod(c for _, c in mint.outputs) % P, "hidden mint balances")

    for value in range(2**VALUE_BITS):
        check(check_range(commit(value, 5), prove_range(value, 5)), "range proof is complete")
    check(not check_range(commit(-3, 5), prove_range(0, 5)), "borrowed range proof fails")
    # Perfect hiding: every value has a blind giving the same commitment.
    check(all(any(commit(v, b) == commit(5, 77) for b in range(Q)) for v in range(16)), "commitment hides value")

    check(reachable_accounts(4) == {(a, 4 - a) for a in range(5)}, "supply is invariant and never negative")

    twins = State((Entry("alice", PK_A, 5), Entry("bob", PK_B, 0), Entry("bob-2", PK_B, 0)))
    to_twins = signed(Tx(("alice",), ((PK_B, 2),)), ALICE)
    check(rejected_by(ACCOUNTS, twins, to_twins) == CONSERVATION, "one payment cannot credit two accounts")

    # 68 * 15 + 4 = 5 + Q, so this product balances although 1019 units appear from nowhere.
    hidden = scenarios()[2][1]
    wrap = signed(hidden_tx("a", 77, (*(((PK_A, 15),) * 68), (PK_A, 4))), ALICE)
    check(hidden.entries[0].amount == prod(c for _, c in wrap.outputs) % P, "wrapped mint balances")
    check(rejected_by(HIDDEN, hidden, wrap) == CONSERVATION, "wrapped total is rejected")

    nested = State((Entry("a", PK_A, 5), Entry("a#1", PK_B, 5)))
    nested = step(ACCOUNTS, nested, signed(Tx(("a#1",), ((PK_A, 1),)), BOB))
    check(rejected_by(ACCOUNTS, nested, signed(Tx(("a",), ((PK_B, 1),)), ALICE)) is None, "nonces are per account")

    # Order: two valid payments of one coin conflict, so replicas must share one log.
    start, to_bob = scenarios()[0][1:3]
    to_mallory = signed(Tx(("a",), ((PK_M, 5),)), ALICE)
    one, other = extend((), to_bob), extend((), to_mallory)
    check(replay(COINS, start, one) != replay(COINS, start, other), "different orders diverge")
    check(replay(COINS, start, one) == replay(COINS, start, one), "one log gives one state")
    for ledger, state, good, _ in scenarios():
        chain = extend(extend((), good))
        tampered = (replace(chain[0], txs=()), *chain[1:])
        try:
            replay(ledger, state, tampered)
            check(False, "tampered history accepted")
        except Rejected as error:
            check(str(error) == "order", f"{ledger.name}: tampered history breaks the hash link")

    return SelftestReport(
        slug=SPEC.slug,
        passed=True,
        checks=checks,
        summary="Coins, accounts and hidden coins run on one kernel; dropping any law lets its attack through.",
    )


if __name__ == "__main__":
    print(selftest())
