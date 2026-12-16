# The multiway search's fix, option (c2): design (16 Dec 2026, $0)

Option (c2) of diagnostic (c) (PR #261, "Diagnostic (c): the report"): a multiway search that
trains the decision the searcher actually plays. This note is written before the code: the
cause as the code shows it, the fix chosen and why, the alternatives, and the cost per decision.
Its check is pre-registered separately (`PREREG.md`), before it runs.

## 1. The cause, confirmed in the code

The searcher S (`search6:`, `engine/crates/search/src/six.rs`) plays a multiway decision from
its round's solve, `MultiPlan::probs`: the average strategy of the row keyed by the decision's
node and S's exact hand. Three pieces of code decide how often that row learns.

1. **Keys** (`search/src/multi/game.rs`, `MultiGame::info_key`). In the round the solve starts
   in, a row is the node and the exact hand (`MultiGame::key(node, 0, combo)`), one of about
   1,000 live combos a seat; in later rounds the node, the cards since the root and Mark 3's
   bucket.
2. **The deal** (`MultiGame::try_deal`). Every traversal starts at a chance node that deals
   every holder a hand from its range. S holds a given hand in about one traversal in 1,000
   (D5-w: the median hand's share is 1.43 times one live combo's).
3. **Learning** (`cfr/src/batched.rs`, `Walk::external`). A row's regrets move only in its
   owner's own traversals that reach it: the owner dealt that hand, and the others' sampled
   actions on the row's line. Its average strategy moves only in the other players' traversals
   that reach it ("simple" averaging; a lone player accumulates its own, weighted by its reach).

So at 6,976 flop iterations the row S plays had a median of 3 regret updates (D6), and its
average is a blend of a few nearly untrained current strategies: close to the even spread
over the menu, a 99 bb all-in among them.

**The same holds for every other row of the round, the opponents' included.** Each opponent
row at the opponent's first decision gets about as many regret updates as S's (about 7 at the
root, fewer deeper): the same code path. This is not measured separately, but it matters for
any fix: whatever S's row learns, it learns against the solve's model of the others, and that
model's rows are as untrained as S's were. A row of S trained against opponents who shove a
quarter of the time with any hand learns to call shoves too wide.

## 2. The fix

Two switches on the multiway search (`multi=average` or `multi=final`), both off by default, so
that every name used so far plays exactly as before.

### 2.1 `mfocus=on`: S's real hand in a traversal of its own

Each iteration of the solve gets one more traversal after the players' usual ones: S's, with S
dealt its real hand and every other holder dealt from its range given S's cards (the solve's
own deal with S's hand fixed, the exact conditional distribution). In that traversal only the
rows of S's real hand in the root's round learn (its decisions and its continuation picks at
the leaves): their regrets as in S's own traversals, and their average strategy weighted by
S's own reach, as a lone player's is (`batched.rs`). Nobody else's row learns in it, and S's
later-round rows (Mark 3's buckets, shared with other hands) don't either.

Why the targets don't change. Each of S's usual traversals that deals S its real hand h adds,
in expectation, the regret of h's row times the chance of dealing h; the focused traversal
adds the same regret times one, since its other cards are drawn from the same conditional
distribution. Their sum is the regret times a constant, which regret matching ignores. The
average is the same: a lone player's reach weighting gives in expectation what simple averaging
gives, conditional on h. So the focus is an extra, importance-weighted estimate of exactly the
quantities the solve already estimates for that one row: it changes the row's noise, not what
the row converges to. Every other row sees the focus only through h's play, one combo of S's
range of about 1,000.

The row S plays then learns in every focused traversal that reaches it: all of them at the
round's first node (about 7,000 at the flop's 6,976 iterations, against about 7), and at a
deeper node the share whose sampled opponents follow the real line.

### 2.2 `mkeys=bucket`: the other hands by their bucket in the root's round

In the root's round, every hand but S's real one is known by Mark 3's bucket on the root's board
(decisions and continuation picks), as every hand already is in the later rounds. S's real hand
keeps its exact row. The opponents' rows and S's other rows then pool the live combos of a
bucket: about 100 at the free check's k10, about 5 at Route L's k200, so each gets about that
many times the updates. The solve's model of the others is then trained, at the resolution the
blueprint (and so each copy of it at the table) plays at; the row S plays stays exact.

This is not (c4). (c4) keys S's own played row by bucket, and so plays at bucket resolution,
the objection in the report. Here only the model of the others is pooled.

### 2.3 What is played

**S_fix** is `mfocus=on&mkeys=bucket`, the agent the check judges. `mfocus=on` alone is a
reported arm of the check, to see what the bucket keys add. `mkeys=bucket` alone is (c4) and
is not run.

## 3. Alternatives considered

| Alternative | Why not (now) |
| --- | --- |
| (c3) more iterations | The diagnostic's 8x twin still played exactly evenly at 44 of 59 `unmet` decisions; the median row from 3 to 50 updates needs about 16 times the iterations, and every other row stays as untrained relative to its count |
| (c4) every row by bucket | Trains the rows, but S plays its own decision at bucket resolution (10 classes at k10) |
| A re-solve rooted at the current decision | Without S's hand fixed, S's row still learns in one traversal in 1,000. With it fixed, it gains over 2.1 only the focused traversals whose opponents leave the real line before S's decision, and it needs the opponents' ranges at the decision from an earlier solve, which drops the round-start re-solving with S's earlier decisions frozen (1.6, Pluribus's) that keeps S's own range consistent. A possible later refinement of 2.1: start the focused traversal at the current decision, the opponents' hands drawn by their reach of it |
| A traversal over all of S's hands at once (a vector) | The leaves are played out by rollouts, one hand at a time: about 1,000 rollouts a leaf visit |
| (c1) `multi=off` | No multiway search: S searches only pots of two. The check measures S_fix against it |
| A Mark 3 fallback for rows under N updates | Plays close to `multi=off` (only 14 of 205 rows had 50 or more), per the report |

## 4. Consequences

- **The solve depends on S's hand.** A multiway round's solve is cached by the public state,
  S's seat and S's hand; so are the ranges and solves of later rounds that read a focused
  round. Play still depends only on the public state, the seat and the hand, so a match repeats
  exactly on any number of threads.
- **Range questions** (LBR6, and A6's condition that what LBR6 reads of S is what S plays, hand
  by hand): kept exact. A question about a range asks each hand's own solve. That costs one
  multiway solve for each hand asked at each searched multiway decision: an LBR6 run against
  S_fix (LBR6 asks about S's whole range, about 1,000 hands) would solve each such decision
  about 1,000 times. This check doesn't use LBR6. Before any gate's exploiter condition runs
  LBR6 on S_fix, that cost goes to the manager and Kevin (a cheaper exact form would need a
  solve whose focus is the whole range, which is what 2.1 avoids).
- **L3's X** (`adapt=on`) with `mfocus=on` is refused for now: X reads S's multiway rounds by
  S's solves (`Search6::multiway_reading`), which would need its hand passed in.
- **Ranges.** S's own range after a focused round is read by the solve it played from: its real
  hand by the row it played, its other hands by their rows (bucket rows with `mkeys=bucket`).
  The others' ranges by their rows (bucket rows with `mkeys=bucket`).
- **`unmet` and `pruned`.** The real hand's row at the round's first node is always met with the
  focus; a deeper row on a line the opponents' sampled play never takes can still be unmet, and
  Mark 3 plays it, as before. A real hand pruned from S's range in the solve (under 0.1% of its
  largest weight) is not focused: Mark 3 plays it, as before.
- **Work.** The focused traversal's states count in the solve's work, so a work cap (`mwork`)
  reaches fewer iterations. The check runs without work caps, as the free check did.
- **Counts.** The agent's report gains `multiway_row_updates`: for each multiway decision played
  from a solve, the regret updates its row had, in D6's classes (0, 1 to 2, 3 to 9, 10 to 49,
  50 or more), counted by the solver (an option of `cfr::BatchedMccfr` that counts each
  information set's updates; it changes no sum).

## 5. Cost per decision

- An iteration of a multiway solve is one traversal per player, three to six. The focus adds one
  traversal of S's, about as costly as S's usual one: a solve costs about (P + 1) / P as much,
  1.33 times with three players and 1.25 with four. The bucket keys add 1,326 bucket look-ups a
  solve.
- In the diagnostic's runs the multiway solves were about 24% of S's time (1,000 deals: S
  2,400 s, S_off 1,833 s), so a deal of S_fix should take about 6% to 8% longer than S's. The
  check reports the measured wall time of each arm.
- Range questions: section 4.

## 6. Tests (regression, `engine/crates/search/tests/multi_focus.rs` and `cfr/tests/batched.rs`)

- Without the switches nothing changes, bit for bit: a multiway solve's table, and a match of
  the agent with `multi=average` and with `multi=off` (pots of two searched), against hashes
  made by the code before the fix (committed first, c1b98fa); `cfr`'s S3a runs keep their
  hashes.
- `cfr`: a focused traversal learns only where the game says, the same run on any number of
  threads, and the update counts.
- The row S plays at a multiway decision learns: its regret and average updates with the focus,
  against the same solve without it.
- The bucket keys: S's real hand exact, every other hand of the root's round by its bucket.
- Seated in the arena with the fix: legal actions only, the same match on 1 and 3 threads.
- What a range question reads is what S plays, hand by hand, with the fix.

## 7. The check

`PREREG.md`, written and committed before it runs. The free check's Vlm 1,024M file is not
readable here (encrypted for another container's key), so the base is built here at $0: Vlm's
spec (the crossover's `Vlm_a`, merged limps, six-lean, k10, the free check's training seed
1,302,939) trained on 4 threads to 128M iterations. It differs from Route L's base and from
the free check's 1,024M Vlm; the check first measures whether S's multiway loss shows on it.
