# Crest

The undefeated ridge of a shared memory. Agents may gossip late and repeat themselves. Crest keeps only the claims nobody has strictly beaten, and it shouts when two such claims still stand.

## First Principles (25%)

Start from the failure, not from the algebra.

Several writers update the same fact. Messages arrive twice, or in a different order at each replica. If you keep the last message you saw, you erase a real disagreement. If you flag every pair that ever disagreed, a stale value you already replaced comes back as a ghost, and two replicas that heard the same three writes end in different states.

The thing that is actually stable is the set of claims that are still undefeated. A claim leaves that set only when some other claim is strictly newer in every writer's clock and newer in at least one. Dropping a beaten claim cannot change who is still undefeated at the end. So the order of the drops does not matter.

Read the ridge, not the pile. Empty ridge: unknown. One claim: that value. Two or more: a conflict you are not allowed to hide.

## Brute Fact (25%)

Primitives, in the witness:

- Four events. A writes `25C` at clock `A:1`, then `30C` at `A:2`. B concurrently writes `18C` at `B:1`. C writes `sensor_ok = true` at `C:1`.
- $`4! = 24`$ delivery orders. Every order folds to root `10a232cafabedc95`.
- Causal-only fold reads `VAL(30C)`. Full fold reads `TOP` with values `18C` and `30C`. `sensor_ok` stays `true`.
- Replaying `25C` and `18C` onto the finished store does not change the root.
- A resolver that does not strictly dominate both conflict values is refused. A write at `A:3,B:2` with value `22C` collapses the ridge to one value.

Hard boundary: crest will not invent the winning value, and it will not notice that two different key strings mean the same fact.

## Abstraction (50%)

Crest is a join-semilattice of maximal antichains, one cell per key. Join is union followed by deletion of strictly dominated claims. That operation is commutative, idempotent, and associative on any rank-bounded strict partial order. Vector clocks are one such order: the rank can be the sum of the counters.

Same family as a multi-value register (sibling CRDT / dotted version vector): replicas merge by set union of undefeated dots, never by timestamp. Different from last-write-wins, which is not a lattice once you care about lost updates. Different from a flat conflict bit, which is not associative if you collapse too early.

Counterexample the naive bit fails: merge `25C` with `18C` first and the conflict set still contains `25C`; merge `25C` with `30C` first and `25C` is already gone. The antichain does not have that fork.

What crest predicts, and the witness checks: any shuffle of the same finite gossip reaches one root; a strictly newer write erases its ancestor; a concurrent write remains visible; a duplicate is a no-op.

What a full memory framework still has to wrap around crest: a key extractor, a conflict resolver that emits a dominating write, and a bound on writers with cold archival of what rolls off the ridge.

## Feynman Check

You and I both edit the temperature. I change mine from 25 to 30. You set 18 without seeing my change. If we just keep "whoever we heard last," one of us silently loses. If we keep every disagreement we ever saw, my old 25 haunts the argument after I already replaced it.

Crest keeps only the notes that nobody has clearly updated. My 30 beat my 25, so 25 is gone everywhere. Your 18 never beat my 30, and my 30 never beat your 18, so both stay, and the memory says "these two disagree" instead of picking one. A third note about a different fact is untouched. Hearing the same note twice changes nothing.
