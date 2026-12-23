# Four proposed changes to how a new base is judged (22 Dec 2026, for Kevin)

**Nothing here is adopted.** Every gate, bar and size in force stays as it is until Kevin decides.
Anything he approves applies only to tests registered afterwards. It would not touch the 2,048M
repeat (read, failed), Mark 3's 4,096M test (`runs/s1b/blueprint2/m4r/`, registered), or any older
result. The proposals come from the outside review of 22 Dec (`RECHECK_2026-12-22.md`).

## What is judged today

- **Choosing a base** (rules `a0` and `final`): the seven tuning tables, twice, and two exploiters
  (fcpa6, wide-T) measured against R+. The tables are all rule bots. The arena is played and
  reported but decides nothing.
- **S1b's full gate** (ROADMAP section 3, `runs/s1b/AMENDMENT.md`): already wider. It has the arena
  among five B0, the held-out tables, one seat among five Mark 3, and three exploiters against a fixed
  anchor, R0.

So most of the review's concern is about the first step, not the full gate.

## 1. Judge a base on a varied set of opponents, not only on weak bots

**Recommended: yes.**

- 98% of the 2,048M file's gain in its repeat came from one table of calling stations; the other
  six added about nothing. For the 4,096M file it was 73% and 61% of the two readings.
- We already play a better reading and ignore it. In A0, one seat among five R+ over 3M deals
  gave **+1.24 ± 0.17** for the 2,048M file and **+1.46 ± 0.17** for the 4,096M file. The 150,000-hand
  tables gave an SE of 0.33. The arena reading took about 1 core-hour, about $0.02.
- **Proposed shape**: the main strength condition becomes the candidate's gain over the incumbent in
  the same seat, equal weights over (a) five of the incumbent, (b) five B0, (c) a mixed table of
  strong files from different trainings. The seven tuning tables become a separate no-worse
  condition (x - 2.5 SE > -2.0). Both repeat on fresh deals. Lineups and weights are fixed first.
- **Cost**: roughly $5 to $15 a candidate, nearly all of it B0, a slow rule engine: ROADMAP 3.1
  prices one reading at 2 bb/100 at $2 to $4, both files must play it, and it repeats. Pairing the
  two files deal by deal should lower this; the pilot would measure it.
- **Against it**: files from our own trainings share a style, so (a) and (c) may reward beating
  ourselves. That is why B0 and the tables stay in.
- This would have treated the 2,048M file differently. That isn't a reason to re-read it: the rule
  was fixed first and it failed.

## 2. Test both seatings

**Recommended: yes for blueprints; a small collapse check for searchers.**

- Today: one candidate among five incumbents. Added: one incumbent among five candidates, which can
  show a weakness that only appears when several copies play each other. The arena does this already
  (`--lineup 0,1,1,1,1,1`).
- **Cost**: about $0.02 for blueprints. A searcher needs five searchers a table, about 200
  core-seconds a deal on the roadmap's central estimate: about $3 for 2,000 deals, SE about 7 bb/100.
  That sees a collapse, not a small loss.
- The size of loss that blocks is not proposed yet. It needs a free lab pilot first.

## 3. Keep one fixed reference for exploitability

**Recommended: yes.**

- Each exploiter limit is relative to the incumbent (10 and 20 bb/100). If the incumbent is replaced
  several times, each new one could be a little easier to exploit and still pass.
- S1b's gate already avoids this with its fixed anchor, R0. **Proposed**: whatever becomes the
  incumbent later, every candidate is also held to the same limits against R+, for good.
- **Cost**: R+'s row on the test's own deals, about $0.06 at the new sizes. While R+ is the
  comparator it is played anyway.
- **Against it**: it is stricter over time. A much stronger agent that is somewhat easier to exploit
  would come to Kevin instead of passing.

## 4. Make fcpa6 a diagnostic instead of a veto

**Recommended: not now.**

- *For the change.* fcpa6 plays the incumbent's own preflop, so it can't punish a preflop weakness.
  At lab scale it ranks the limping file as easier to exploit (+5.77 ± 1.43) where the two exploiters
  with their own preflop rank it harder (wide-T -29.86 ± 6.60, ABR6 -10.33 ± 4.20).
- *Against.* The hole it finds is real: in limped flops of three or more, +6.34 ± 0.40. Given the
  target's own preflop it finds more, not less (+11.45 ± 1.54).
- *The deciding point.* fcpa6 is one of the two conditions that stopped Route L. Dropping a test just
  after it fails a file we like is the wrong order, even for good reasons.
- **Proposed instead**: keep the veto. Look again once ABR6, the learned exploiter, has passed its
  check on Mark 3 (about $1.60, already an open question for Kevin) and can take its place.

## If Kevin says yes to 1, 2 and 3

The next steps are free: a lab pilot of the new conditions on files we already have, then the exact
lineups, weights, sizes and limits written down for his approval before any judged hand. The
rule goes into ROADMAP section 3 only then.
