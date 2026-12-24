# Can the council play on top of the outside bot's file B?

24 December 2026, $0. **Status: built, and tried on the stand-in server only. B itself was never asked.** Nothing here says how much the council wins with B.

**Yes, it can.** The council needs nothing from a file that B can't give. Two things stand between this and a real use:

1. **Speed.** Through the adapter a small trial is possible at $0. The exam isn't: its weak tables alone would take about 46 hours of 64 cores without
   memory and 245 with it. For the exam B needs a reader of our own.
2. **Where B has no stored answer, the council takes a good player for a weak one.** The cure is small and worked on a toy. It has to be built
   before the council's result on B can be trusted.

The council is the one of #351 (`claude/council-5`). "Memory" is its notes and gate. No test of it on top of B exists, and #351's own open question (an attacker
wins too much from it without memory, and can fool it with) isn't answered by another file underneath.

## 1. What the council asks of the file

| It asks for | When | Can B give it? | Questions |
| --- | --- | --- | --- |
| The chances of the hand we hold | At each decision of ours | Yes | 1 |
| The chances of **every** hand, at a move another player made ("would a copy of B do that?") | With memory: always, and again when the hand is over. Without: only when all kinds of model want another move | Yes, one hand a question | 169 before the flop, up to about 1,200 after it |
| The chances of one hand after the other, while copies of B play the hand out (the hedge) | When all kinds of model want another move, about one decision in ten | Yes | 660 to 840 each time |
| The betting tree, the card groups | Never | It can't, and needn't | 0 |

**Counted on the stand-in:** one session of 300 hands at each of the exam's three weak kinds (tuning tables), suits asked once (`?suits=on`). The range is over the kinds.

| | Without memory | With memory |
| --- | --- | --- |
| Questions a session, B alone about 650 | 137,000 to 170,000 | 778,000 to 893,000 |
| of them after the hand, for the notes | 0 | 376,000 to 487,000 |
| Questions for a decision: the middle one | 1 | 170 |
| the slowest of the quickest 90% | 1 to 900 | 1,500 to 2,000 |
| the slowest of the quickest 99% | 4,400 to 4,900 | 2,600 to 3,500 |
| the slowest | 8,600 | 5,400 |

**In time, with 0.6 ms of one core a question.** That number is still an estimate. The other session's half-time result agrees with it: about 12 million decisions of
B in at most 38 minutes, so at most 0.8 ms each if it has 4 cores, with everything else included. The stand-in bets differently from B, so read all of this as "about".

| | Without memory | With memory |
| --- | --- | --- |
| A decision: middle, 99%, slowest | under 1 ms, 3 s, 5 s | 0.1 s, 2 s, 3 s, and about 1 s more after each hand |
| A session of 300 hands | 1.7 minutes of one core | 8.7 minutes |
| **A trial as in #351** (167 sessions a kind) | **3.5 hours on 4 cores, $0** | 18 hours on 4 cores, $0 |
| **The exam's weak tables** (108,000 sessions) | 46 hours of 64 cores, about $70 | 245 hours, about $370 |

In #351 a trial of that size left an error of about 0.8 bb/100 for the three kinds together. That figure came from playing changed moves out 60 more
times, which costs extra questions here. On our own files a decision takes 2 ms, 14 at worst.

## 2. Where B has no stored answer

There B plays a simple rule: 400 random endings against the price, then one move. It still says "blueprint" (found on `claude/outside-weak-1`). For the council that
is a file that makes this one move with chance 1 and every other move never. What that does:

- **Our own move and the hedge: right.** B, and a copy of B, really would play so.
- **Judging a player: wrong, and in the dangerous direction.** The gate asks "is this player surely not like our file?". A strong player who doesn't follow the rule's
  exact line gets the smallest chance there is (0.002) for it. One or two such moves can open the gate, and an attacker can steer into
  these spots on purpose.

**Tried on a toy**, with #351's council and its memory. Our file is a formula. The five others play exactly that formula. Then our copy gets a hole: after the flop, in pots nobody raised before it, it plays a
rule like B's instead. Nobody else changes. How often the gate is open against these equally good players (24 sessions, 120 players, seed 1,316,935):

| After | 10 hands | 25 | 50 | 100 | 150 | 300 |
| --- | --- | --- | --- | --- | --- | --- |
| **The rule taken at its word, as today** | 20% | 27% | 31% | 63% | 83% | **94%** |
| With the treatment below | 0 | 0 | 0 | 0 | 0 | **0** |
| No hole, or everybody has the same one | 0 | 0 | 0 | 0 | 0 | 0 |

- **The open gate alone cost nothing there.** The council even won 14 ± 3 bb/100 more than the plain file, because the rule plays badly and these five don't
  strike back. The harm comes from somebody who does: without the gate an attacker wins 14.9 ± 2.7 more from the council (#351), and 10 are allowed.
- **With the treatment** the council left that table nearly alone: -0.04 ± 0.04, a change in very few hands.
- That hole is far bigger than B's at the exam's weak tables, where 0.2 to 0.3% of B's decisions have no stored answer. It is nearer to a table of
  calling stations (34%), and an attacker can choose such spots.

**The simplest safe treatment, my proposal:**

1. **See it.** An answer with exactly one listed move isn't a stored one. The other branch's adapter already counts by that sign.
2. **Then the council is quiet.** If a player still in made a move at a spot where B has no stored answer for more than one in twenty of the hands that player could hold, B's own
   move is made for the rest of the hand. The same if our own hand has no stored answer.
3. **And it learns nothing from it.** Such a hand isn't written into the notes on that player.

- **Why it is safe:** in such a hand the council does nothing. An attacker who steers there meets plain B.
- **One thing to watch:** a hand that isn't written down can't speak for "like our file" either, so the gate can open a little sooner elsewhere. On the toy that is
  probably the -0.04. The stricter form writes down what speaks for "like our file" and leaves out only the rest.
- **What it costs:** the council's gain in those hands. Small at the exam's kinds, because the spots are rare there. Large at tables of callers. Not measured on B.
- **"One in twenty" is a guess.** It should be read once on B: how often does it strike at the tuning tables? If that is under 1 decision in 100, it doesn't matter.
- **It costs no more questions.** The answers are the ones the council has asked for anyway.
- `?suits=on` stays exact too: only the rule looks at the names of the suits, and it no longer counts.

**What it leaves lying:** at the amateur tables the few hands with a missing answer cost B 2.7 ± 0.2 bb/100 (half-time result). Being quiet doesn't mend that. Another move
than the rule's there would, for example our own file's, but that is a change of the base and not of the council.

## 3. The smallest working version

`council::outside::open("127.0.0.1:PORT?suits=on&OPTIONS")` (`engine/crates/council/src/outside.rs`, 40 lines) seats the council on any bot the adapter speaks to. Nothing the running
measurement uses was changed.

| Checked on the stand-in | Main's council | #351's council |
| --- | --- | --- |
| Whole sessions of 300 hands: illegal moves | none in 2 (with memory, without) | none in 8 (two seeds, with memory and without) |
| Refused questions, unusable answers | none in these 2 | none in the 2 where they were counted |
| The same results on 1 and on 4 threads | yes | yes |
| The same with `?suits=on` and `off` | yes | yes |

`engine/crates/council/tests/outside.rs` keeps this checked on main's council, with 300 hands without memory and 60 with it, so that it takes about a minute. The checks with #351's council
ran in a scratch copy with both branches in it. That council isn't on main yet. The test runs there with `&salt=1&home=seat` added.

`council_on_b/` holds what the counts and the toy came from: two small programs, the trial of the treatment as a patch on #351's council, and `results.txt`.

## 4. What is still to build, in this order

1. **The treatment of section 2**, after #351 is merged, with a test. `council_on_b/treatment.patch` shows the four small places, but asks only "is anything stored in this
   situation?". The version for B has to count hands.
2. **A name for it**, so that the exam and the attackers can seat it. `council:` opens strategy files only.
3. **The trial at $0**, without memory, where B runs: 167 sessions a kind on tuning tables. **Plain B must sit as the council with `kinds=none&notes=off&gate=off`**: then both draw their
   moves with the same number. B's own seat draws with a number of its server, and the comparison gets noisier. (`kinds=none` alone asks B for notes it
   never uses.)
4. **Our own reader of B's file**, before any exam and before fcpa6 plays against the council on B. `WHY_AND_WHAT_NOW.md`, section 2, lists what it takes.

**For long runs:** the adapter keeps answers across sessions and drops the older half when there are too many. The hedge asks one hand at a time in many
situations, and each situation takes some 5 KB, so expect up to about 3 GB of memory (worked out, not measured).
