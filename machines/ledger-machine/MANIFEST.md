# Ledger Machine (Chain-Agnostic Blockchain) — Manifest

Every blockchain that moves money answers the same four questions about a payment: is it yours, have you already spent it, does it add up, and what came first?

## First Principles (25%)

Digital money is a list of who holds what. Anyone can copy a list, so the list alone proves nothing. What makes it money is the rule for changing it.

Start with a rule that accepts everything and ask how it can be cheated:

- Someone spends your money. Require **authority**: the owner must sign.
- You spend the same money twice. Require **freshness**: each spend leaves a mark that can be left only once.
- You pay out more than you had. Require **conservation**: outputs cannot exceed inputs.
- Two honest copies of the list see payments in a different order and disagree. Require **order**: one shared log, where each block names the one before it.

## Brute Fact (25%)

- **Primitives:** a set of entries (owner, amount), a set of spent tags, a guarded `step`, and a hash-linked log.
- **Concrete run (`machine.py`):** Alice has 5 and pays Bob 3, keeping 2.
  1. Mallory signs a payment of Alice's coin with her own key: stopped by authority.
  2. Alice submits the same payment again: stopped by freshness.
  3. Alice turns 5 into 6: stopped by conservation.
  4. Remove any one of those laws and its attack goes through, on coins, accounts and hidden coins alike.
- **Hard boundary:** the numbers are tiny and the cryptography can be broken by hand. The machine also takes the order of blocks as given. Agreeing on that order among strangers is the job of consensus, which is not modelled.

## Abstraction (50%)

**Core lens: a chain is a choice of how to check the same laws.** The kernel never changes. Only the mark left by a spend and the way value is added up do.

- **Coins and accounts differ in the mark.** A coin ledger marks the coin itself, so two coins can be spent in parallel. An account ledger marks a counter, so payments from one account must queue.
- **Privacy changes the check, not the law.** A hidden amount is sealed in a commitment. Sealed amounts can still be added, so anyone can confirm that the books balance without seeing a number.
- **Sealing opens a new hole.** With sealed amounts, 5 can become 8 and −3, and the books still balance. A range proof, which shows each sealed amount is not negative, closes it. On a public ledger the same check is trivial because the minus sign is visible.
- **Counterexample (what is *not* this machine):** a shared spreadsheet. It has order, through its edit history, but no authority, freshness or conservation, so it relies on trusting its editors.
- **What you can predict:** to support a new chain, ask what its spend mark is, how it proves value is conserved, and which key signs. If two chains give the same answers, one adapter serves both.

## Feynman Check

- **Without jargon:** a payment counts if the owner agreed, the money was not already used, nothing was made from thin air, and everyone reads the same history.
- **Example vs. counterexample:** Bitcoin and Ethereum obey all four rules with different bookkeeping; a shared spreadsheet obeys only the last.
- **What breaks it:** drop any one rule and a specific theft becomes possible, or honest copies stop agreeing.
