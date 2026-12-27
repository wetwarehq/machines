# Ledger Machine (Chain-Agnostic Blockchain)

- **Slug:** `ledger-machine`
- **Year:** 2008
- **Authors:** Satoshi Nakamoto (hash-linked ledger); the generalization over coins, accounts and hidden amounts is this repository's
- **Category:** `foundational`
- **Formalization Tier:** `bounded`
- **Computability Power:** Finite-state for a bounded supply; each step is decidable in time linear in transaction size.

## Formal Definition

A ledger is a guarded state machine replayed from a shared log:

```math
M = \langle S, T, \mathsf{tag}, \mathsf{A}, \mathsf{F}, \mathsf{C}, \delta, s_0 \rangle
```

A state $`s = (E, N) \in S`$ holds entries $`E`$ (each with an owner key and an amount) and the set $`N`$ of tags already spent. A transaction $`t \in T`$ is applied only when three laws hold:

```math
\mathsf{step}(s, t) = \begin{cases} (\delta(E, t),\; N \cup \mathsf{tag}(t)) & \text{if } \mathsf{A}(s,t) \wedge \mathsf{F}(s,t) \wedge \mathsf{C}(s,t) \\ \bot & \text{otherwise} \end{cases}
```

1. **Authority** $`\mathsf{A}`$: every input carries a valid signature by its owner over the whole transaction.
2. **Freshness** $`\mathsf{F}`$: the spend has not happened before.
3. **Conservation** $`\mathsf{C}`$: no value is created.

**Order** is the fourth law. It acts on the log rather than on a single step: block $`b_i`$ names $`\mathsf{hash}(b_{i-1})`$, and the state is the fold of $`\mathsf{step}`$ over the log.

A chain family is a choice of $`(\mathsf{tag}, \mathsf{F}, \mathsf{C}, \delta)`$. Authority and $`\mathsf{step}`$ are shared:

| Family | Tag of a spend | Freshness | Conservation |
|---|---|---|---|
| Coins (Bitcoin style) | coin id | id not in $`N`$ | $`\sum \text{in} = \sum \text{out}`$, all $`\ge 0`$ |
| Accounts (Ethereum style) | (account, nonce) | nonce is the next unused one | $`0 \le \text{sent} \le \text{balance}`$ |
| Hidden coins (Confidential Transactions style) | coin id | id not in $`N`$ | $`\prod C_{\text{in}} = \prod C_{\text{out}}`$ and a range proof per output |

Hidden amounts are Pedersen commitments $`C = g^v h^r`$ in a group of prime order $`q`$. They multiply as their values add, so balance can be checked without opening them. Values wrap modulo $`q`$, so each output also proves $`0 \le v \lt 2^4`$ with one OR-proof per bit, and the number of inputs and outputs is capped so that no total can reach $`q`$.

## Faithfulness Boundary

- **No security.** The group has order $`q = 1019`$. Discrete logarithms, forged signatures and forged proofs are all found by brute force.
- **Consensus is omitted.** The log is given. How replicas agree on it (proof of work, proof of stake, voting) is outside this machine.
- **Not modelled:** fees, issuance after $`s_0`$, smart contracts, several assets, and networking.
- **Hidden means amounts only.** Owners and the coin being spent stay visible. Hiding those needs ring signatures or membership proofs with a nullifier as the tag.
- **Minimality is shown by witness, not proved.** For each family and each of the three step laws, one concrete attack is rejected by that law and accepted when only that law is removed.

## Executable Witness

`machine.py` checks that:
1. One `step` function runs valid payments on all three families.
2. Theft, double spend and inflation are each stopped by exactly the law named, and each succeeds once that law is dropped (9 attacks).
3. A hidden payment of $`5 \to 8 + (-3)`$ balances as a product of commitments and is caught only by the range proof.
4. The commitment to 5 can be opened to each value from 0 to 15 with some blind, so it reveals nothing about the amount.
5. From balances $`(4, 0)`$, trying every transfer from $`-1`$ to 5 reaches exactly the 5 splits of the supply.
6. Two valid payments of the same coin give different states in different orders, and editing an old block breaks the hash link.

## References

- S. Nakamoto, *Bitcoin: A Peer-to-Peer Electronic Cash System* (2008).
- C. P. Schnorr, *Efficient Signature Generation by Smart Cards*, J. Cryptology 4 (1991), 161–174.
- T. P. Pedersen, *Non-Interactive and Information-Theoretic Secure Verifiable Secret Sharing*, CRYPTO '91.
- R. Cramer, I. Damgård & B. Schoenmakers, *Proofs of Partial Knowledge and Simplified Design of Witness Hiding Protocols*, CRYPTO '94.
- G. Maxwell, *Confidential Transactions* (2015).
- G. Wood, *Ethereum: A Secure Decentralised Generalised Transaction Ledger* (2014).
