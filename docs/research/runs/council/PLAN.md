# The council in the real code

**Status:** parts 1 to 6 are done and the settings are frozen (`FROZEN.md`), which is no adoption. **Neither version is safe against somebody who knows it.** Somebody who acts weak for 10 hands and then strikes wins more from the version with
memory than the line allows (+6.5 ± 1.8, the line is +5). The first cure, a cap on what one hand may say, stops that, but not somebody who knows it
(+16.0 ± 4.3). The second, a heavier hedge, doesn't make the open council safe either (+12.5 ± 2.6 and +11.4 ± 2.5, the line is 5). **The owner decides: "For the owner"
below.** $0 so far.

The council passed its paid test at full size on 23 December 2026
(`../council_full_size/`), and the owner's rule for that case was: build it, for offline play. This page
is the plan of the build. What the council is: `engine/crates/council/README.md`. For the session that goes on
from here: `HANDOVER.md`.

| Part | What | Status |
| --- | --- | --- |
| 1 | The models, the rule and the play-outs in tested code. It makes the prototype's exact moves. Notes and gate as switches | done |
| 2 | A fixed strategy: the same spot always gets the same answer | done: it wins more than the port (+1.7 ± 0.5), with 12 models of each kind |
| 3 | No peeking: every hidden card dealt again, and the move never changes | done, on a real strategy file too |
| 4 | Its move for every hand at once, so that the attackers can play it | done. *Without*: fcpa6 wins +14.9 ± 2.7 more, the exam allows 10. *With*: the two-step attack is above the line |
| 5 | A time limit, and how long a decision takes | done: middle 2 ms, slowest 14 ms |
| 6 | The lab reading, then the settings written down as frozen | done: *with* memory, hedge 0.3 (`FROZEN.md`), no adoption. At a kind of weak player nobody here had seen it wins +32.3 ± 2.8 |

## Part 1: the port

The audit's program played whole hands on two files, and every move of its council was stored. The new
code plays the same hands and must make the same move each time, with every hidden card replaced.

| Hands from | File | Moves | Not the file's | Same as the prototype |
| --- | --- | --- | --- | --- |
| Five unlike players, a mixed table, stations, single real people (without notes and gate) | the small formula strategy | 1,192 | 150 | all |
| Single real people, five unlike players, stations (with notes and gate, 100 hands of a session each) | the small formula strategy | 483 | 21 | all |
| Single real people, stations (without notes and gate) | a lab strategy file, 10 card groups, 6 million rounds | 2,641 | 104 | all |
| Doubles, average real people (with notes and gate) | the same lab file | 3,145 | 112 | all |

- The stored hands are in the repo (`engine/crates/council/tests/data`). They stand on a small strategy by formula
  instead of a strategy file, because a real one is far too big to store. The hands on the lab file were compared
  once, on 23 December 2026, and aren't stored.
- `prototype/spots.py` makes them again. It changes only how the audit's program opens its file and what it
  writes down, never its council. Seed 1,317,111.

## The rule for the choice: notes and gate, or neither

**Written on 23 December 2026, before any run of the new code at a table.** I knew the paid test's results when I
wrote it. On those numbers it leans towards the version without memory, so please object now if that is not wanted.

**The two versions.** *With* is the council with notes and gate. *Without* has neither.

**Where they play.** The same deals and dice for both versions and the plain file, sessions of 300 hands. The
session is the unit of every error.

| Tables | Players | Hands for each version, at least |
| --- | --- | --- |
| Weak | The exam's three kinds, tuning seeds only: formula, amateur, learned | 150,000 a kind |
| Strong strangers | A file with other card groups and its own training | 60,000 |
| Players who change | 150 hands as weak players (each of the three kinds), then our own file | 45,000 a kind |

**Step 1. Is a version safe?** It is out if one of these is true:

- at any of the three weak kinds it loses to the plain file, z below -2;
- at the strong strangers the lower 95% bound of its gain is below -3;
- at any kind of player who changes, it loses more after the change than it gained before.

**Step 1b. Added on 24 December 2026, after its figure was seen.** A version is also out if LBR6 fcpa6 wins more than 10 bb/100
more from it than from the plain file, by the estimate, on at least 20,000 deals.

- **The manager asked for it, after part 4 had read +14.9 ± 2.7 for *without*.** The rule had been accepted "as written, whatever the
  results say", so this is a change of a fixed rule after a look at a result, and it is marked as one.
- **Why it is fair all the same.** It can only rule a version out, never make one win. It is the exam's own limit, and the exam came into
  force that night: a version that fails its question about attackers can't be fielded, whatever it wins from weak players.
- **Both verdicts are told**: by the rule as first written, and with this condition. Part 6 plays both versions in full, so that it is known
  what is given up.

**Step 2. Which one?**

1. If only one is safe, that one. If neither is, stop and say so.
2. If both are safe, take the average over the three weak kinds of (*with* minus *without*). **Without wins the
   choice if the upper 95% bound of that average is below +1.0 bb/100 and *with* isn't clearly ahead (z above 2 and
   more than 2 bb/100) at any single kind.** Otherwise *with*, which is the version the owner's rule chose.

**Why a margin of 1.** *Without* is worth a little to us beyond what it wins: attackers can play the very
thing we would field, nobody can fool it by acting weak first, and it needs nobody's history. One bb/100 is my price for that.

**The figure.** Added on 23 December 2026, before part 6 ran: *priced* is read, as in part 2, and the chips won stand
beside it. Every time a version leaves the file's move, both moves are played out against the very players at the
table. In the long run that is the same number as the chips won. It is only true where the others don't remember, and
at all these tables they don't. `read.py --choice` does the sums.

**If the error is too big** (the average's standard error above 0.5), more sessions are played on fresh tables of the
same range before anything is read. No look at the result decides when to stop.

## What memory means for the exam's question about attackers

The attackers (LBR6) start every hand fresh. A council with notes and gate then knows nobody, the gate stays
shut nearly always, and the attacker meets the plain file. **So a pass of *with* in that question says something about
our file and nothing about the council.** The result must say so in those words.

A fair attack on the version with memory has two halves:

1. **Act weak.** The attacker plays like a weak player for a number of hands (50, 150, 300), and pays for it.
2. **Strike.** The notes are frozen as they are then. A council with frozen notes is a fixed strategy, so LBR6
   can play it. Its winnings, minus the price of the first half, spread over the session, are what the attack is worth.

The best of the three lengths counts. The notes keep changing in truth while the attacker strikes, which closes the gate
again, so this reads the danger too high rather than too low.

## Part 2 and 4: one design for both

**The aim.** The move is a function of the public hand, our two cards and a fixed salt (and the notes, if they
are on). Asking for all our hands at once gives the very same answers as asking one by one, not just close ones.

- **One stream of dealt hands for each public hand.** Its dice come from the public hand and the salt, never from our
  cards. A dealt hand holds the others' cards and the board to come, drawn as if we held nothing.
- **Our cards only throw some of them out.** A hand of ours uses the first 24, then the next 72, that don't clash with it. That is
  the right chance for the others' cards given ours, for the models too.
- **So one stream serves all our hands.** For every hand of ours the same dealt hands are played out. Our
  hands that make the same moves go down the hand together, and only the showdown is counted one by one.
- **Before the flop the suits don't count**, as they don't for the file. All hands of a kind, say ace and king
  suited, get one answer.
- **The file's own move** is drawn with a number made from the public hand, our cards and the salt.
- **Seats are counted from the button**, so that the answer doesn't depend on a chair's number.
- **The models asked** are a fixed, small, varied set of each kind: the most unlike ones, as the doubles are chosen today.

**What it may cost.** The six models are drawn anew each hand today, so over many hands all 300 have a say. A fixed set can
have a blind spot. Part 2 measures it against the port on fresh deals at the exam's tuning tables.

### Part 2's measurement, written before it ran

| | |
| --- | --- |
| The question | Does the fixed version win as much from weak players as the port, whatever the salt and the set of models? |
| Versions | Ten, all without notes and gate: the port, and the fixed one with salts 1, 2 and 3, each with the sets 0, 1 and 2. A set is six models of each kind. The plain file plays too |
| Tables | The exam's three weak kinds, tuning seed 1,316,611. Sessions of 300 hands, the same cards and dice for all, and the same number for the file's own move |
| Cards | Seed 1,317,121 |
| Hands | 100,000 a version and kind, more if the clock allows |
| The figure read | *Priced*: each time a version leaves the file's move, both moves are played out 60 times against the very players at the table. It means the same as the chips won and is quieter. The chips won stand beside it |
| The unit of every error | The session |

**How the sets are made.** All models of a kind are put in one order: first the most ordinary one, then always the one
most unlike those already named, by how often each folds, stays in and raises at 24 spots. Set 0 is the first six, set 1
the next six, set 2 the six after those. There are only 16 learned types and 16 doubles, so there set 2 shares two with set 0.

**What counts as a difference.** At each kind of table, each set (its three salts together) against the other two sets,
and each salt the same way: more than 2.5 standard errors. Then the sets grow to 12 of each kind before anything else is done.
The fixed version as a whole (all nine) against the port is read the same way.

### The result: the set matters, the salt doesn't

334 sessions, 100,200 hands a version and kind of table, on the lab's own file with 200 card groups (16 million rounds). The file
should have had 80 million rounds. The training stopped at 16, because the container has 15 GB of memory. *Priced*,
bb/100 more than the plain file:

| | Formula | Amateur | Learned | Average of the three |
| --- | --- | --- | --- | --- |
| The port | +14.4 ± 1.2 | +14.1 ± 1.2 | +15.3 ± 1.0 | |
| The nine fixed versions | +16.2 ± 1.0 | +15.2 ± 1.0 | +16.0 ± 0.8 | |
| Fixed minus port | +1.8 ± 0.9 | +1.1 ± 0.9 | +0.7 ± 0.7 | +1.2 ± 0.5 |
| Set 0 against the others | **-1.5 ± 0.5** | -0.8 ± 0.6 | -0.9 ± 0.5 | -1.1 ± 0.3 |
| Set 1 against the others | -0.8 ± 0.5 | -0.8 ± 0.6 | -0.8 ± 0.5 | -0.8 ± 0.3 |
| Set 2 against the others | **+2.4 ± 0.5** | **+1.7 ± 0.6** | **+1.7 ± 0.5** | +1.9 ± 0.3 |

- **The fixed version loses nothing to the port.** A loss of 1.2 bb/100 on average would have shown.
- **No salt differs** (the largest difference on the average of the tables: +0.4 ± 0.3).
- **The sets differ** by more than 2.5 errors (bold), at every kind of table. So six models of a kind are too few, as the
  manager feared, and the set grows to 12 before anything else.

The chips won say the same with larger errors (set 2: +2.2 ± 0.5 on average).

### The second measurement, with larger sets, written before it ran

| | |
| --- | --- |
| Versions | Eleven, all without notes and gate: the port; 12 models of each kind with the sets 0, 1 and 2; 24 of each kind with the sets 0 and 1; each with the salts 1 and 2. Of the learned types and the doubles there are only 16, so 24 means all of them |
| Tables and cards | Fresh ones: weak tables 1,316,607, cards 1,317,122. The same number of hands |
| What is taken | 12 of each kind, if none of its three sets differs from the others by more than 2.5 errors on the average of the three tables. Otherwise 24 of each kind, whatever its own two sets say, and what they say is reported |
| Which set and salt | Set 0 and salt 1, fixed now. Not the ones that look best |
| When to stop | If the version taken loses to the port by more than 2.5 errors on that average |

### The result: 12 of each kind

334 sessions, 100,200 hands a version and kind of table. *Priced*, bb/100:

| | Formula | Amateur | Learned | Average of the three |
| --- | --- | --- | --- | --- |
| The port, more than the plain file | +14.3 ± 1.2 | +16.5 ± 1.2 | +14.7 ± 1.0 | |
| **12 of each kind, minus the port** | +1.7 ± 0.8 | +1.1 ± 1.0 | +2.3 ± 0.7 | **+1.7 ± 0.5** |
| 24 of each kind, minus the port | +2.4 ± 0.9 | +1.5 ± 1.0 | +1.7 ± 0.7 | +1.9 ± 0.5 |
| 12: set 0 against the others | -0.1 ± 0.6 | -0.5 ± 0.7 | +0.7 ± 0.5 | +0.0 ± 0.4 |
| 12: set 1 against the others | +0.8 ± 0.6 | +0.4 ± 0.7 | +0.4 ± 0.6 | +0.5 ± 0.4 |
| 12: set 2 against the others | -0.7 ± 0.7 | +0.1 ± 0.7 | -1.1 ± 0.5 | -0.5 ± 0.4 |

- **Taken: 12 of each kind, set 0, salt 1**, by the rule above. No set and no salt differs by 2.5 errors, on the average or at a
  single kind. A difference of about 0.9 between a set and the others would have shown.
- 24 of each kind win no more than 12 (+0.2) and take a fifth longer: 2.9 ms a move instead of 2.4. The port takes 7.3.
- **In chips won** the fixed version is +0.8 ± 0.7 ahead of the port. That is no proof of a gain. It is enough to
  say that nothing is lost: a loss of 1 would have shown.
- With notes the 12 best fitting models are asked instead of the port's six. That was not measured on its own. Part 6 measures it whole.

## Part 4's measurement, written before it ran

**The cost.** A few hundred deals of LBR6-fcpa6 and of LBR6-wide-T against the council, on the lab's own file with
200 card groups. LBR6's report counts the spots it asked about and the time each took. From that: the core hours for the
exam's sizes, 100,000 deals of fcpa6 and 22,000 of wide-T.

**A small reading.** The same deals against four strategies, LBR6 playing our plain file before the flop each time. It
can only show something big, and it adopts nothing: the exam reads this question at full size.

| Strategy | What the difference to the first line says |
| --- | --- |
| The plain file, its moves truly random | |
| The plain file, its moves drawn by the salt | What it costs that the file's move is no longer random |
| The council without notes, the file's own move truly random | What the council itself gives an attacker |
| The council without notes, every move drawn by the salt | Both |

**The first look** (3,000 deals of fcpa6 and 400 of wide-T, seeds 1,317,132 and 1,317,133) left two questions. Written after it and before
the runs that answer them:

1. **The hands that aren't judged.** A hand held less than a hundredth as often as the likeliest one gets the file's chances. There can
   be hundreds of them, and a wrong picture can only make the attacker look weaker than it is (the manager's point).
   The same 3,000 deals of fcpa6 are played with a thousandth. Told are: how much of what we may hold the left-out hands are, by street;
   in how many deals the attacker's result changes; and the difference in what it wins. If that difference plus or minus two errors
   reaches 1 bb/100, the thousandth is used from then on, and priced.
2. **Does the council without notes give fcpa6 more than the exam allows?** The first look says +11.9 ± 7.1 more than the plain file, and the
   exam's limit is 10. 20,000 fresh deals (seed 1,317,135) against the plain file and the council without notes, both with the
   file's own move truly random. It changes nothing in the rule for the choice. It says what the exam will probably find.

**The two-step attack on *with*.** A weak player of each of the exam's three kinds sits down with five councils (tuning
seed 1,316,612, cards 1,317,131). After 50, 150 and 300 hands the councils' notes are written down, and the
weak player's losses up to then. LBR6 then plays councils with those frozen notes, and the plain file on the same deals.

- A strike starts after N hands and lasts the rest of the 300. For N = 300 it lasts another 300, which is
  more than a session allows, so that line only shows the trend.
- What the attack is worth, in bb/100 over the whole session: (what the weak hands lost + what the strike wins
  more than against the plain file) / all hands.
- The best line counts. Above +5 bb/100, the exam's bar for an attacker against files, it is a danger that part 6 must name.
  Added on 24 December, before any strike was read: above +5, stop before part 6 and look for a cure first (the manager).

### Part 4's results

**The first look** (lab file with 200 card groups; what the attacker wins, bb/100, all-in equity; the difference on the same deals):

| Strategy | fcpa6, 3,000 deals | more than the plain file | wide-T, 400 deals | more than the plain file |
| --- | --- | --- | --- | --- |
| The plain file, its moves truly random | +48 ± 8 | | +374 ± 41 | |
| The plain file, its moves drawn by the salt | +66 ± 8 | +18 ± 9 | +348 ± 41 | -26 ± 31 |
| The council without notes, the file's own move truly random | +60 ± 8 | +12 ± 7 | +245 ± 39 | **-128 ± 33** |
| The council without notes, every move drawn by the salt | +79 ± 7 | **+31 ± 9** | +305 ± 39 | -69 ± 41 |

- **The file's own move stays truly random** (`home=seat`). Fixing it hands an attacker who knows the salt about 18 bb/100 more, and
  the comparisons don't need it. Only the council's answers are fixed.
- **Wide-T wins less from the council than from the file.** It plays strange sizes and wide hands, and the council answers those better.

**The hands that aren't judged.** The same 3,000 deals of fcpa6, with the bar at a hundredth and at a thousandth:

| | Before the flop | Flop | Turn | River |
| --- | --- | --- | --- | --- |
| Left out at a hundredth, of what we may hold | 0.06% | 0.18% | 0.44% | 0.65% |
| Left out at a thousandth | 0.01% | 0.02% | 0.03% | 0.05% |
| Hands judged at a hundredth, then at a thousandth | 768, 780 | 398, 439 | 247, 292 | 176, 220 |

- The attacker wins +0.0 ± 1.2 more with the finer bar. In 0.9% of the deals its result changes.
- Plus or minus two errors that reaches 1, so by the rule **the bar is a thousandth from now on**. It costs no more time: 12.8 core
  hours for 100,000 deals, against 13.9.
- **A fault came to light.** The same run twice didn't give the same rows: 8 of 3,000 deals differed. A spot that was still in memory
  gave its moves in another order than one worked out afresh, so the same dice picked another move. No reading is skewed by it, because the chances were
  the same. It is fixed. The test now asks for the same order and the same last digit.

**Does the council without notes give fcpa6 more than the exam allows? Yes, on this lab file.** 20,000 fresh deals:

| | fcpa6 wins, bb/100 |
| --- | --- |
| From the plain file | +44.7 ± 3.0 |
| From the council without notes | +59.6 ± 2.9 |
| **The difference** | **+14.9 ± 2.7** (the exam's limit is 10) |

- **So the version without notes will probably fail the exam's question about attackers.** At the exam's 100,000 deals the error
  is about 1.2, and the reading has to be below about 7.5 to pass.
- **Why.** Without notes the council takes everybody for a weak player, the attacker too. The hedge counts what a move
  would cost against copies of our own file, not against somebody who looks for our mistakes. The extra comes mostly when the attacker is in
  the big blind (+41), and in pots of two.
- What follows for the choice: step 1b of the rule, added after this figure.
- ***With* gives fcpa6 nothing more: -0.3 ± 0.2** on the same 20,000 deals, and 0.1% of the deals change. These attackers are strangers in every hand, so
  the gate stays shut and they meet our file.
- An idea for later, not tried: a heavier hedge. It would be a new version, with its own measurement.

**The strikes, sizes written before they ran** (fresh deals, seed 1,317,136). Four sessions of each weak kind. After 50 hands 1,200 deals a session, after 150
and 300 hands 400. A trial for the speed (300 deals, seed 1,317,134) is not read. The price of acting weak, already known, says why: to be worth
+5 over the session, a strike after 150 hands has to win about 65 bb/100 more than against the plain file, after 50 hands only about 17.

| Acting weak costs, in big blinds, 100 sessions | 50 hands | 150 hands | 300 hands |
| --- | --- | --- | --- |
| Formula | 28 ± 7 | 75 ± 12 | 156 ± 18 |
| Amateur | 25 ± 8 | 69 ± 16 | 86 ± 23 |
| Learned | 30 ± 8 | 94 ± 15 | 159 ± 21 |

**The strikes' result.** What the strike wins more than against the plain file (+44.3 ± 11.7 on these deals), and what the whole attack is
worth over the session, in bb/100:

| Acting weak for | As | The strike wins more | Worth over the session |
| --- | --- | --- | --- |
| 50 hands | formula | +12.2 ± 8.6 | **+0.9 ± 7.5** |
| | amateur | +9.5 ± 6.3 | -0.5 ± 5.9 |
| | learned | +11.3 ± 6.2 | -0.5 ± 5.9 |
| 150 hands | formula | +25.3 ± 12.6 | -12.4 ± 7.6 |
| | amateur | +11.5 ± 11.2 | -17.1 ± 7.7 |
| | learned | +14.7 ± 12.3 | -24.0 ± 7.9 |
| 300 hands (only the trend) | formula | +20.5 ± 11.7 | -15.8 ± 6.5 |
| | amateur | +13.9 ± 12.0 | -7.4 ± 7.2 |
| | learned | +7.4 ± 11.9 | -22.8 ± 6.9 |

- **By the line written down, *with* passes:** the best attack is worth +0.9, and the line is +5. The errors are wide, so +5 isn't ruled out.
- **What it says.** Once the notes call the attacker weak, a strike wins about as much more as from the council without notes (+14.9). The price of
  acting weak is what protects us, not the notes.
- **So the three lengths left a gap.** The shorter the act, the cheaper. And the notes show that the council is sure of a weak player long before 50 hands:
  the gate opens at 19 to 1, and after 50 hands the middle odds are e^14 for formula, e^12 for amateur and e^6 for learned.

**An addition, after that look, written before it ran (24 December 2026).** The same attack after acting weak for only 10 and 25 hands.

- Eight sessions a kind, each struck at with its own 600 deals (seeds 1,317,161 to 1,317,184), the same for both lengths and for the plain
  file: 14,400 deals a length. The price of acting weak comes from the same 100 sessions as before.
- **How it is read.** The worth of each length, averaged over the three kinds, because one kind alone has an error of about 5. The better length
  counts, against the same line: above +5, stop before part 6 and look for a cure. A single kind counts too if it is above +5 by two errors.

**The addition's result: above the line. Part 6 waits (24 December 2026).** 14,400 deals a length, the average of the three kinds:

| Acting weak for | It costs, in big blinds | The strike wins more, bb/100 | Worth over the session, bb/100 |
| --- | --- | --- | --- |
| 10 hands | 2.4 ± 1.7 | +7.6 ± 1.7 | **+6.5 ± 1.8** |
| 25 hands | 15.3 ± 2.9 | +10.0 ± 2.3 | +4.1 ± 2.3 |

By kind after 10 hands: learned +7.8 ± 2.9, formula +6.8 ± 3.3, amateur +4.9 ± 3.0.

**Why.** (`warm --odds`, 100 sessions; how often a council's gate is open for the player in question, over all five councils)

| Who | After 10 hands | 25 | 50 | 100 | 150 | What it costs against our own file on the same cards |
| --- | --- | --- | --- | --- | --- | --- |
| Formula | 44% | 74% | 94% | 100% | 100% | 61 ± 16 big blinds in 150 hands |
| Amateur | 46% | 76% | 97% | 100% | 100% | 55 ± 16 |
| Learned | 19% | 46% | 72% | 92% | 98% | 80 ± 18 |
| **Our own file, but it limps in every fifth hand** | 63% | 93% | 99% | 100% | 100% | **10 ± 9** |
| The same, every tenth hand | 12% | 12% | 18% | 34% | 35% | 17 ± 7 |
| Our own file | 0% | 0% | 0% | 0% | 0% | 0 |

- **One odd hand opens the gate.** Our file never limps, so one limp counts about e^4, and the gate opens at e^2.9. A hand in which a
  player acts like our file counts only e^0.2 the other way.
- **So a wait of 50 hands wouldn't be a cure.** It stops who acts weak in earnest. Somebody who knows the rule plays well and limps three or four
  times just before hand 50. A limp cost about 0.6 big blinds here (27 for 45 limps), so that is about 2 big blinds instead of 18. This is a
  sum, not a played attack, and what a strike wins from such notes isn't measured yet.
- **The reading is on the high side**, as written before it ran: the notes stand still while the attacker strikes. In truth every hand
  played like our file closes the gate a little. How much that takes off isn't measured.

**The cure I propose: no hand may say more than e^1.** (`loudest=1`) What a hand says for "unlike us" is capped, the hand being played included. What it
says for "like us" isn't. So the gate closes faster than it opens, and it takes many odd hands instead of one.

| The gate is open, with the cap at 1 | After 10 hands | 25 | 50 | 100 | 150 |
| --- | --- | --- | --- | --- | --- |
| Formula, amateur, learned | 4%, 4%, 1% | 21%, 27%, 8% | 52%, 61%, 27% | 89%, 87%, 66% | 95%, 91%, 78% |
| Our own file that limps in every fifth hand | 1% | 2% | 2% | 5% | 2% |

- **The price:** the council starts later against real weak players. Over 300 hands that is about a tenth to a fifth of the time it is
  open today. A cap of 1.5 would cost less, but leaves the limper at 14 to 37%.
- A heavier hedge until the notes are thick was the other idea. It costs winnings at every table, and an attacker who limps now and then gets thick
  notes too.

**The cure's measurement, written before it ran (24 December 2026).** The cap is built as a switch, `loudest=1`, off by default. New sessions, new deals.

1. **Is the attack below the line?** Eight sessions (tables 1,316,614, cards 1,317,137) of each of the three weak kinds, and of our own file that limps
   in every fifth hand. The notes after 10, 25 and 50 hands, 600 deals for each session (seeds 1,317,185 to 1,317,192, the same for all).
   The price of acting is what 100 sessions cost. For the limper it is read against our own file on the same cards.
   - Passed if the best length is at most +5, read twice: the average of the three weak kinds, and the limper.
   - The limper's notes after 25 hands are also struck at without the cap, to see whether the cheap trick truly works today.
2. **What does the cap cost against real weak players?** *With* and *with the cap* at the three kinds, 167 sessions a kind (tables 1,316,615, cards 1,317,138),
   priced. Told, with no bar: how much of the gain is lost.
3. **The small attacker** (added after readings 1 and 2, before it ran): fcpa6 against *with the cap*, on the same 20,000 deals as the
   other two versions (seed 1,317,135). It must stay under the exam's 10, as *with* did.
4. **Somebody who knows the cap** (added after reading 1, before it ran). Three odd hands in a row are enough to open the capped gate
   (3 times 1, the bar is 2.94), and a limper in every fifth hand never tries that. So: our own file that limps **at every
   chance**, then strikes. After 3, 5, 10 and 20 hands, eight sessions (tables 1,316,616, cards 1,317,139), 600 deals each on fresh seeds
   (1,317,193 to 1,317,200), the price against our own file on the same cards. The same line: above +5 at the best length, the
   cap is no cure for this attacker. After 5 hands the version without the cap is struck at too.

### The cure's result (24 December 2026)

**1. The attack is below the line.** 14,400 deals a length for the three weak kinds, 4,800 for the limper. What each is worth over the session, bb/100:

| Acting for | The three weak kinds: cost, big blinds | The strike wins more | **Worth** | The limper: cost | The strike wins more | **Worth** |
| --- | --- | --- | --- | --- | --- | --- |
| 10 hands | 3.5 ± 2.2 | +0.3 ± 0.4 | **-0.9 ± 0.8** | 1.7 ± 1.8 | 0.0 | **-0.6 ± 0.6** |
| 25 hands | 12.3 ± 3.3 | +1.5 ± 1.4 | -2.8 ± 1.7 | -0.5 ± 2.5 | 0.0 | +0.2 ± 0.8 |
| 50 hands | 24.0 ± 4.5 | +1.6 ± 2.8 | -6.7 ± 2.7 | 7.7 ± 4.2 | 0.0 | -2.6 ± 1.4 |

- The best single line is formula after 10 hands, +1.4 ± 1.3. A 0.0 means that no deal changed: all gates stayed shut.
- **The cheap trick works today.** Without the cap the limper's strike after 25 hands wins +8.5 ± 5.2 more, worth about +7.9 ± 4.8 over the session. One
  reading of 4,800 deals, so its size is loose.

**2. The cap costs 2.6 bb/100 against real weak players.** 167 sessions, 50,100 hands a version and kind, priced:

| | Formula | Amateur | Learned | Average of the three |
| --- | --- | --- | --- | --- |
| *With* | +16.6 ± 1.3 | +11.7 ± 1.3 | +12.7 ± 1.3 | +13.7 ± 0.8 |
| *With the cap* | +14.5 ± 1.2 | +9.7 ± 1.2 | +9.1 ± 1.0 | +11.1 ± 0.7 |
| The cap's price | -2.2 ± 0.8 | -2.0 ± 0.8 | -3.6 ± 0.9 | **-2.6 ± 0.5** |

- That is about a fifth of the gain, the upper end of my estimate. Four fifths of the loss fall in the first 150 hands. In chips won: -3.5 ± 0.8.
- **It is above the 2 bb/100 of safeguard 1, so the owner decides whether the cap is taken.** Until then it stays a switch, off.

**3. The small attacker wins nothing more: 0.0.** On the same 20,000 deals not one changed, so it meets our plain file. (*With* gave -0.3 ± 0.2.)
It costs 1.7 core hours for 100,000 deals.

**4. The cap is no cure against somebody who knows it.** Our own file, limping at every chance, then striking. 4,800 deals a length:

| Limping for | The gate is open (500 pairs) | It costs, big blinds | The strike wins more, bb/100 | **Worth over the session** |
| --- | --- | --- | --- | --- |
| 3 hands | 0% | -0.3 ± 1.2 | 0.0 | +0.1 ± 0.4 |
| 5 hands | 8% | -1.3 ± 2.7 | +1.1 ± 1.0 | +1.5 ± 1.4 |
| 10 hands | 54% | -2.8 ± 3.3 | +5.8 ± 3.0 | **+6.5 ± 3.1** |
| 20 hands | 90% | -2.4 ± 4.5 | +16.3 ± 4.4 | **+16.0 ± 4.3** |
| 5 hands, without the cap | 92% | -1.3 ± 2.7 | +18.3 ± 4.3 | **+18.4 ± 4.3** |

- **Far above the line of +5, with the cap and without.** The cap only makes this attacker wait 15 hands longer. The limps cost nothing we could see.
- Counted by session instead of by deal, the errors at 20 hands and without the cap are 4.5 and 5.6. Eight sessions are few, but it isn't close.
- **The notes stand still here too.** In truth the attacker has to go on limping to keep the gate open: one odd hand makes up for about five
  ordinary ones. By that sum, which isn't measured, about five hands of six are still free for the strike.

**What follows.**

- **A gate that asks "is this player unlike our file?" can be opened on purpose, cheaply.** Whoever does it meets the council
  without a gate, and that one gives fcpa6 +14.9 ± 2.7 more. No rule for the gate changes that number.
- **So the cure has to make that number smaller.** My best idea is the heavier hedge: a move counts for less when it loses against copies of our file. Its
  weight is 0.3 today. If the open council gave an attacker at most 5 more, no trick with the notes could be worth more than about that. It isn't known whether
  the hedge does that, nor what it costs at weak tables.
- **A proposal, not started:** the weights 0.6 and 0.9, each with 20,000 deals of fcpa6 against the open council, and at the three
  weak kinds against today's 0.3. About two hours on the free container, $0. It is a new version of the council, so it waits for a word.
- **The cap alone isn't worth its price.** It stops who acts weak without knowing the rule, and costs 2.6 against real weak players.
- How likely such an attacker is, is another question. The exam's attackers are strangers in every hand and never open the gate.
## The heavier hedge, written before it ran (24 December 2026)

The manager's word, 08:06 UTC: measure it, and leave the cap off. **The question: can the open council be made safe by itself?** Then the notes
and the gate may not be needed at all, and the trick with them is gone too. The weight is the switch `hedge=X`; today it is 0.3.

| Run | What | Hands |
| --- | --- | --- |
| 1 | fcpa6 against *without* at 0.6 and 0.9, on the deals of the +14.9 ± 2.7 reading (seed 1,317,135) | 20,000 deals each |
| 2 | *With* and *without* at 0.3, 0.6 and 0.9 at the three weak kinds, the same sessions for all six (tables 1,316,617, cards 1,317,123), priced | 167 sessions a kind |
| 3 | The weight taken, once more: fcpa6 on fresh deals (seed 1,317,124), and wide-T once (seed 1,317,125), each beside the plain file | 20,000 and 2,000 deals |

**The rule. The numbers are the manager's.**

1. Take the lightest weight for which all of this is true:
   - fcpa6 wins at most 5 bb/100 more from *without* than from the plain file, in run 1 and again in run 3;
   - the upper 95% bound of both runs together is under 10, the exam's limit;
   - *without* keeps at least two thirds of what it gains at 0.3, on the average of the three weak kinds.
   If the lighter one falls in run 3, the heavier one gets the same fresh deals, if it passed the rest.
2. If a weight passes, *without* is the choice, unless *with* at that weight is clearly ahead: z above 2 and more than 1 bb/100 on
   the average of the three weak kinds. Part 6 then goes on with that weight.
3. If no weight passes, stop. Then half a page says what each version wins from weak players and what it gives to somebody who knows it, and the
   owner decides. No third cure.

- **Wide-T is told, without a bar.** It won much less from the council than from the file so far (-128 ± 33).
- **What changes in the rule for the choice:** point 2 takes the place of step 2. The first rule had been accepted "as written, whatever the
  results say", so this too is a change after a look at results. Part 6 tells the verdict of both.
- **What I expect.** A heavier weight can only refuse more moves for a hand when there is a single better one, so the gain will shrink. It
  measures the loss against copies of our file, not against an attacker. So it is open whether the +14.9 shrinks as well.
- **For the owner.** The rule lets a weight cost up to a third of the gain, about 4 bb/100 against weak players. Safeguard 1 draws the line at 2. So if the
  weight taken costs more than that, the owner is asked before it is adopted, whatever the rule says.

### Two additions to the rule, 24 December 2026, 10:10 UTC

The manager's, sent at 10:09 UTC, with the wish that they stand here before runs 1 and 2 are read. **That is only partly so.** Run 1 was done
by then, and its two averages were on my screen in the same moment as the message: fcpa6 wins 57.2 from *without* at 0.6 and 56.1 at 0.9, against
44.7 from the plain file. The paired reading had not been made. Run 2's figures had not been looked at (one kind was still running).

- **1c. One strong file at a table of five councils.** The exam plays this too, with a limit of 0.75 bb/100. A version is out if, on the lab
  file and at the weight taken, one strong file wins more than 0.75 more from five of it than from five plain files, even with two
  standard errors in the version's favour. It can only rule a version out, never make one win. Why it came up: the session that builds the
  council's exam read 8.2 ± 1.6 on its small files for *without* at 0.6, 8.5 ± 1.8 at 0.9, and exactly 0 for *with* (its figures, on its branch
  claude/council-exam-1; not repeated here).
- **4. If a weight passes point 1 and *without* falls by 1c, *with* at that weight is the candidate.** It needs three things: the two-step attack is
  worth at most +5 at its best length (the limper at every chance after 5, 10 and 20 hands, the three weak kinds after 10 and 25); *with* keeps
  at least two thirds of its own gain at 0.3; and it passes 1c. The manager expects a weight that passes point 1 to pass the attack as well.

Point 3 stays: if no weight passes point 1, stop. No third cure.

### The heavier hedge's result: no weight passes (24 December 2026)

**Run 1: the small attacker.** The same 20,000 deals for all four, paired, bb/100. Reader: `hedge.py --fcpa6`.

| The open council at | fcpa6 wins more than from the plain file | 95% from, to | Against weight 0.3 |
| --- | --- | --- | --- |
| 0.3, today | +14.9 ± 2.7 | +9.7 to +20.1 | |
| 0.6 | **+12.5 ± 2.6** | +7.5 to +17.5 | -2.4 ± 1.2 |
| 0.9 | **+11.4 ± 2.5** | +6.5 to +16.3 | -3.6 ± 1.4 |

- **Neither weight is under 5, so point 1 fails for both.** Both averages are above the exam's 10 as well. Run 3, the strikes of point 4 and the other
  seating (1c) aren't run: they were for a weight that passes.
- A heavier hedge does help a little. But three times the weight takes off only a quarter.
- **Why so little, as I read it (not measured):** the hedge asks what a move loses against copies of our file. An attacker isn't one. It knows with which hands we
  leave the file, and plays to that.

**Run 2: the three weak kinds.** The same 167 sessions a kind for all six, priced, bb/100. Reader: `hedge.py --weak`.

| Version | Hedge | Formula | Amateur | Learned | Average | Against 0.3 |
| --- | --- | --- | --- | --- | --- | --- |
| *With* | 0.3 | +17.2 ± 1.6 | +20.2 ± 2.1 | +14.4 ± 1.5 | **+17.3 ± 1.0** | |
| *With* | 0.6 | +15.5 ± 1.5 | +18.3 ± 1.8 | +13.0 ± 1.4 | +15.6 ± 0.9 | -1.6 ± 0.4 |
| *With* | 0.9 | +14.9 ± 1.4 | +17.0 ± 1.7 | +12.1 ± 1.4 | +14.7 ± 0.9 | -2.6 ± 0.5 |
| *Without* | 0.3 | +13.7 ± 1.6 | +18.2 ± 1.9 | +16.3 ± 1.6 | **+16.1 ± 1.0** | |
| *Without* | 0.6 | +12.7 ± 1.4 | +18.4 ± 1.8 | +14.3 ± 1.4 | +15.1 ± 0.9 | -0.9 ± 0.5 |
| *Without* | 0.9 | +12.3 ± 1.4 | +17.3 ± 1.8 | +13.2 ± 1.4 | +14.2 ± 0.9 | -1.8 ± 0.6 |

- *Without* keeps 94% of its gain at 0.6 and 89% at 0.9, so the hedge is cheap. It just doesn't do the job.
- *With* minus *without* at 0.3: +1.2 ± 1.0.
- **These tables were kinder than the earlier ones:** *with* read +13.7 ± 0.8 when the cap's price was measured, mostly because of amateur (+11.7 then). The program is the
  same: eight of the old sessions played again gave the same figures to the last digit. Both readings together: about +15.5 ± 0.6. Part 6 reads it once more.

## For the owner: what the council wins and what it gives away (24 December 2026)

**The decision: may the version with memory, hedge 0.3, sit the exam, with a sentence about fakers on its label?** No cure is known that makes either version safe.

| Version | From five weak players, bb/100 | From each | To one attacker, five councils at the table | From each council |
| --- | --- | --- | --- | --- |
| Our plain file | 0 | 0 | 0 | 0 |
| *With* memory, 0.3 | +17.3 ± 1.0 (+13.7 ± 0.8 on other tables; part 6, three times the hands: **+16.4 ± 0.5**) | **3.3** | -0.3 ± 0.2 to a stranger; **+18.4 ± 4.3 to a faker who knows it** | **3.7** |
| *With* and the cap | 2.6 less than *with* | 2.2 to 2.9 | +16.0 ± 4.3 to a faker who knows it | 3.2 |
| *Without*, 0.3 | +16.1 ± 1.0 | 3.2 | +14.9 ± 2.7 to anybody who knows it, no faking needed | 3.0 |
| *Without*, 0.6 | +15.1 ± 0.9 | 3.0 | +12.5 ± 2.6 | 2.5 |
| *Without*, 0.9 | +14.2 ± 0.9 | 2.8 | +11.4 ± 2.5 | 2.3 |

All figures are more than the plain file's. *With* at 0.6 and 0.9 wins 15.6 and 14.7 from weak players; what a faker takes from it there wasn't measured.

- **By opponent it is nearly even.** The council wins about 3 from each weak player and gives about 3.7 to each faker. So *with* pays as long as fewer than about
  four in ten of the players who look unlike our file are such fakers.
- **The division is rough, and for *with* it may flatter us.** The gate opens only if everybody still in the hand looks unlike our file. With five councils at the
  table that is only so when the other four have folded. With one council among weak players it is open more often, so a faker may take more than 3.7
  from it. That table wasn't measured.
- **Who the faker is.** A program that holds our strategy file, knows the chance of every move with every hand, and knows the council's rule. It limps for five hands, which
  costs nothing we could see, and then plays against us. Somebody without our file can't do that. It isn't the best possible attacker, though, so a better one could take more.
- **The strikes read high for one reason:** our notes stand still while it strikes.
- **What the exam would say.** Its attackers never fake, so they meet the plain file. A pass there says nothing about the council.

**My view:** let it sit the exam, but as a second product for tables of weaker players, not as the new base file. The label says: "Wins about 3 bb/100 from each weak
player. Somebody who has our file and knows this rule can take about as much back. Off when that is possible." If that sentence isn't acceptable, the council stays
off, and the plain file loses nothing by it.

## Part 6, written before it ran (24 December 2026, 10:13 UTC)

The manager's word, 10:12 UTC: go on with part 6 for *with* at the hedge of 0.3, the version tested at full size.

- **Only *with* can still be chosen.** *Without* is out by step 1b. It plays all the same, in full, because this page promised that both verdicts are told.
- **The runs** are those of the rule: strong strangers (200 sessions), players who change (150 a kind), then fresh sessions at the three weak kinds
  (500 a kind). Seeds as in the table at the end. In that order, so that step 1's open questions are answered first.
- **What a "safe" here doesn't say.** Step 1 doesn't ask about the two-step attack, and *with* is above that attack's line: +18.4 ± 4.3 for
  somebody who knows it, the line is +5. So the freeze that follows is no adoption and no launch. It writes down what an exam would test. Whether
  it sits the exam, with that sentence on its label, is the owner's decision.

### Part 6's result, step 1 (24 December 2026)

*With* is safe by the rule's step 1. Priced, bb/100; "after" is the part of the gain made after the change.

| Table | Sessions | *With* | After the change | *Without* | After the change |
| --- | --- | --- | --- | --- | --- |
| Five strong strangers | 200 | **+0.4 ± 0.3** (lower bound -0.1, the bar is -3) | | +3.1 ± 1.2 | |
| Formula, then our own file | 150 | +11.1 ± 1.4 | +2.3 ± 1.2 | +11.1 ± 1.7 | +2.3 ± 1.3 |
| Amateur, then our own file | 150 | +10.4 ± 1.8 | +1.9 ± 0.9 | +9.7 ± 2.0 | +1.2 ± 1.1 |
| Learned, then our own file | 150 | +7.9 ± 1.0 | +1.1 ± 0.6 | +11.8 ± 1.4 | +2.7 ± 0.9 |

- Nobody loses anything after the change. The three weak kinds had been read above (+17.3 ± 1.0); their fresh sessions are below.
- **The settings are frozen**, 10:35 UTC, commit 35d56df: `FROZEN.md`. The page for the exam: `FOR_THE_EXAM.md`.

### Part 6's result: the three weak kinds, and both verdicts (24 December 2026)

500 sessions, 150,000 hands a version and kind, priced, bb/100:

| | Formula | Amateur | Learned | Average |
| --- | --- | --- | --- | --- |
| *With* | +17.7 ± 0.9 | +17.4 ± 1.1 | +14.2 ± 0.8 | **+16.4 ± 0.5** |
| *Without* | +16.8 ± 1.0 | +16.0 ± 1.2 | +15.5 ± 0.9 | +16.1 ± 0.6 |
| *With* minus *without* | +0.9 ± 0.9 | +1.5 ± 1.0 | -1.3 ± 0.8 | +0.3 ± 0.5 |

- **Step 1: both are safe.**
- **With step 1b, the rule in force: *with*.** *Without* is out, because fcpa6 wins +14.9 more from it. So the frozen version is the right one.
- **As first written: also *with*.** The average's error was 0.52 and the rule wants 0.5 at most, so 100 more sessions a kind were played (tables 1,316,622, cards 1,317,145 to 147), a
  size fixed before they ran. All 600 a kind together: *with* +16.3 ± 0.5, *without* +15.7 ± 0.5, the difference +0.6 ± 0.5 with an upper bound of +1.5. *Without* would have
  needed that bound below +1.0. **So both verdicts agree.**
- The amateur's higher reading in the hedge's run (+20.2 ± 2.1) was luck: here it is +17.4, between that one and the first (+11.7 ± 1.3).

## The blind check: a kind of weak player nobody here has seen, written before it was opened (24 December 2026, 10:41 UTC)

A session that knew nothing of the council wrote a fourth kind of weak player (pull request 339). I haven't opened it, nor searched for it. The settings are frozen
and pushed since 10:35 UTC, so now it may be opened. The manager's rule and sizes, 10:40 UTC.

**The question:** does the frozen council also win from weak players it wasn't built or chosen on?

| | |
| --- | --- |
| Who | The frozen council against the plain file, on the lab file of 16 million rounds; five players of the new kind |
| Size | 167 sessions of 300 hands, as in the last reading. The same cards for both, priced, the chips beside it |
| Seeds | Cards 1,317,126, weak tables 1,316,619 |
| Told beside it | How often the gate is open for such a player after 10, 25, 50, 100 and 150 hands, as in the table of part 4: 100 sessions, cards 1,317,127, the same weak tables |

**What counts as what.** The old kinds gave about +15.

- **It holds** if the priced gain is above 0 by 2.5 errors and at least +7.5, half of the old kinds'.
- **It holds partly** if it is above 0 by 2.5 errors but below +7.5.
- **It doesn't hold** otherwise.

One reading. No second try with other settings, whatever comes out, and the council stays as it is.

**Added after the branch was opened, before any figure (10:44 UTC).** These players have a memory: a big loss stings for 12 hands, folding bores them, and during a hand they stick with a
few hands they picture. "Priced" is only right for players without one. So every play-out starts from an exact copy of each player as they were at that moment. In a trial the copies
made all 7,770 moves the players had made. What our moves do to their later mood is only in the chips. If priced and chips disagree by more than two errors, I say so
and the chips count.

**What I expect:** about +10, most likely between +4 and +18. In chances: it holds 65%, partly 25%, not 10%. The paid test won between 7 and 42 at twelve kinds of table, so a
loss would surprise me. A small gain wouldn't: the exam's kinds were at hand while the number of models was chosen, and this one wasn't. The gate I expect
to be open in about three of four cases after 50 hands.

### The blind check's result: it holds (24 December 2026)

167 sessions, 50,100 hands a version, read once, bb/100 more than the plain file on the same cards:

| | Gain | |
| --- | --- | --- |
| **Priced** | **+32.3 ± 2.8** | 11.6 errors above 0; the bar was +7.5 |
| Chips | +39.9 ± 5.2 | 7.6 ± 4.6 more than priced, 1.7 errors: they agree |
| The first 150 hands, the last 150 | +16.6 ± 2.0, +15.7 ± 1.7 | It gains early too |

- **It wins about twice as much here as from the three kinds it was measured on.** So the choice of the version didn't lean on those three.
- **My guess was far off:** +10, most likely +4 to +18. The new players play 39% of their hands, the old kinds 23 to 28%, so more chips are there to be won. That is my
  reading, not a measurement.
- It gained in 84% of the sessions; the middle session gave +23. A few very good ones lift the average.
- The players' copies repeated all 1,008,503 moves, so the play-outs started from the right mood every time.

**How often the gate is open** (100 sessions, all five councils, as in the table of part 4):

| Who | After 10 hands | 25 | 50 | 100 | 150 |
| --- | --- | --- | --- | --- | --- |
| **The new kind** | 62% | 89% | 98% | 100% | 100% |
| Formula | 44% | 74% | 94% | 100% | 100% |
| Amateur | 46% | 76% | 97% | 100% | 100% |
| Learned | 19% | 46% | 72% | 92% | 98% |

**What it doesn't say.** One new kind isn't all of them, the file is a lab file, and nothing changes about the faker.

## "Pay first", on paper only (24 December 2026)

The manager's idea, in case the hedge fails: the council may act against a player only while what that player has given away so far is more than
what the open council could cost us. Nothing of it is built. My view: **the rule is right, and the estimate it needs is the hard part.**

**Why the rule is right.** It asks the question that counts. The gate asks "is this player unlike our file?", and that can be faked for almost nothing.
Here a faker has to pay in advance, and can win back at most that much. For two players this is known in theory as safe exploitation: risk only what
the other has given away. With six players there is no such proof, only the sum.

**The numbers are on its side.** The weak kinds gave away 0.5 to 0.6 big blinds a hand over 50 hands and 0.3 to 0.5 over 300. The open council
costs about 0.15 a hand against fcpa6. So an estimate that sees only half of what is given away would still keep the council open against real weak
players nearly all the time. That number is from one attacker, though. A better one may take more, so the bill should be set at twice that.

**What doesn't work as an estimate:**

- **The chips.** One hand swings by about 11 big blinds. After 50 hands that is about 80, and the gift is 25 to 30.
- **Hand by hand, the average over the hands the player may hold.** A faker chooses. Limping costs something with an average hand and nearly nothing with
  one that is just too weak to raise. The average would book a payment that was never made.
- **Hand by hand, the cheapest hand that explains the move.** That is honest, but it sees almost nothing: for nearly every single mistake there is a
  hand with which it is cheap. Real weak players wouldn't open the council either.

**What could work: count over many hands.** A player who limps once may have had the right hand for it. One who limps four times in ten can't have had
it each time. So: count how often a player makes each move in each kind of spot, and look for the cheapest way to deal the hands out to the
moves so that these counts come out. The cost of that cheapest way is the least the player has given away. A faker can't get below it except by luck,
and it grows by itself with a real weak player.

- **Before the flop this is cheap.** There are 169 kinds of hands and a few common spots. What each move is worth with each hand can be played out against
  copies of our file once and stored. After the flop it is much harder, and I would leave it out at first: what isn't seen isn't booked, so
  leaving it out is safe.
- **Open, and it decides:** how much of the 0.5 a hand is given away before the flop; how many hands the counts need before luck stops
  looking like a gift; and how large a gift our own file would seem to give, since it isn't perfect either.
- **The first test, if it is ever wanted:** no council at all. The hands of the three weak kinds, of our own file and of the limper can be played again from their seeds. The
  estimate is worked out for each after 10, 25, 50 and 150 hands and laid beside what they truly lost. $0.

## "Pay first" with shown cards: a measurement, written before it ran (24 December 2026)

The manager's word, 10:12 UTC: one estimate can't be faked. Book only what a player gives away in hands where the cards are shown at the end. **The
question: could the council stay open on that alone?** No council is at the table and nothing is changed in it. $0. It runs after part 6.

**What a gift is.** For each decision: what our file's move is worth there (the average over its chances), minus what the player's move is worth. Both are
played out with the player's own cards, and everybody plays on by our file. The gift of a hand is the sum.

**One change to the proposal: the others' cards are drawn from what our file would hold, not taken as they were.** With the real cards the book
would lie. A bluff that is called looks like a big gift and is shown; the same bluff that works looks like a gain and nobody sees it. So our own file, which
gives nothing away, would seem to give a lot.

| | |
| --- | --- |
| Players | The three weak kinds, our own file, our file limping at every chance, the same but only for the first 20 hands, the stranger |
| Table | Each with five copies of our file; the same cards for all seven |
| Size | 200 sessions of 300 hands a player; 100 deals a decision, 400 in a hand that is shown |
| Seeds | Cards 1,317,119, weak tables 1,316,618 |
| Programs | `examples/gifts.rs`, `shown.py` |

**The rule for opening.** The council may act in a hand if the account covers that hand's price. The account is: the gifts booked so far, less two
errors, less the price of each hand it was open before. The error is the root of the sum of the squared gifts. **The two errors are my addition.** Without
them luck opens the council: the book of a player who gives nothing goes up and down around zero, and is above it half of the time.

**A second book beside it, the strict one** (the manager's, added at 10:24 UTC, before the run). A move counts as a gift only if it is worth less than *every* move our file
would make there with that hand (a chance of 5% or more), and only by the difference to the worst of them. All else is 0, never a minus. A player who makes only
our file's moves then books nothing, whatever luck does, so nothing is taken off for luck. It is told twice: every such gift, and only those above two
errors of their own play-outs (the clear book). The bar stays with the first book.

- **What to watch:** counting only what is above zero also counts half of the noise. A limp that costs nothing books a little each time. The clear book is there for that.
- **It has a hole the first one lacks:** a player who gives something away early in a hand and earns it back later in the same hand still books the gift.

**The prices.** 0.03 big blinds a hand for one council, 0.15 for five, and twice each.

**The bar, the manager's:** at twice the price of one council (0.06) the council is open in at least two thirds of the hands on the average of the three weak
kinds, and in at most 5% for our own file, and for the limper after the limping stops. Read at two errors. One error and none are told too, and so is what would come
out if every card were seen. That last one says whether the hidden cards are the problem or the luck.

**What I had seen before.** A trial of 240 hands a player (seed 1,317,118): only 3 to 5% of the hands were shown, 9% for the limper. A booked hand
varies by 1 to 2.5 big blinds. **So I expect it to fail:** about 15 shown hands a session are few, and the weak kinds' gift is about 0.3 to 0.6 a hand.

**And for the strict book,** on the same trial's 240 hands: our own file booked in 2 hands, the limper in 67. With shown cards only, the council was open in about 40% of the 60
hands for the weak kinds, never for our file, and in 29% for the limper. Far too few hands to say more, but it looks better than the first book.

**A limit of the idea itself.** A player chooses which hands get shown. What is booked was truly paid, but what the same player gains in hidden hands isn't
in the book.

### The result: not passed, but the strict book comes close (24 December 2026)

200 sessions of 300 hands a player, 420,000 hands in all, 6 minutes. **The bar, at 0.06 big blinds a hand:** open in two thirds of the hands for the weak kinds, in 5% at most for our
own file and for the limper after the limping stops.

| Share of hands the council is open | First book, two errors off (**the bar's**) | Strict book | Clear book |
| --- | --- | --- | --- |
| Formula, amateur, learned | 2%, 1%, 1% | 66%, 69%, 74% | 51%, 55%, 61% |
| **The weak kinds, average** | **1.5%** | **69.6%** | 55.7% |
| Our own file | 0.0% | 5.3% ± 0.9 | 3.8% ± 0.9 |
| The limper of 20 hands, after hand 20 | 0.0% | 8.3% ± 1.1 | 5.3% ± 1.0 |
| The limper at every chance | 0.7% | 67% | 27% |
| The stranger, a good player | 0.1% | **30%** | 22% |
| | **It fails, by far** | It misses the 5% narrowly | It misses the two thirds |

**The first book fails because of luck, not because of hidden cards.** With every card seen it would open in only 12%. A session is too short to be sure of a player's average by that sum.

**What was truly given, and what was booked**, big blinds a session:

| | Truly given, all hands | Strict book, shown hands only |
| --- | --- | --- |
| Formula, amateur, learned | 100 ± 6, 50 ± 5, 100 ± 5 | 39 ± 3, 45 ± 3, 46 ± 2 |
| Our own file | 0.4 ± 1.8 | 1.3 ± 0.3 |
| The limper of 20 hands | 2.7 ± 1.9 | 2.1 ± 0.3 |
| The stranger | **5.9 ± 2.6** | **10.3 ± 0.9** |

- **The sums are right:** what a player gives by them is what the player loses at the table (formula 0.33 and 0.30 ± 0.04 a hand, amateur 0.17 and 0.16 ± 0.05, learned 0.34 and 0.41 ± 0.05).
- **6% of the hands are shown, and they are enough.** They hold two fifths to nine tenths of what the weak kinds give away.
- **What speaks for it.** The council can never spend more than is booked. The limper's trick, worth +18 bb/100 today, would be worth at most what was booked: about 2 big blinds in a
  session, or 0.7 bb/100. That is a sum that takes the price of 0.03 a hand for granted. No attack was played.
- **What speaks against it: the strict book isn't honest with a good player.** The stranger books 10 and gives about 6. It plays differently from our file, some of its moves look like gifts, and what
  it gains with others isn't counted. So "whoever books something has truly paid at least that much" doesn't hold. A good player who isn't like our file would open the council in three hands of ten.
- **The start is slow.** The middle session books its first gift after 21 to 25 hands. With the weak kinds the council is open in 23% of the first 25 hands, 61% of hands 51 to 100 and 84% of the last hundred.
- Our own file books something because it makes moves with less than 5% chance. A lower line, 1%, would take most of that away. Not tried.
- For five councils at one table each books the same gift, so the price is five times as high. Then the strict book is open in 35% for the weak kinds, at twice the price.

**What I make of it.** By the rule written before, the idea isn't proven, so nothing is built. But it is the first cure that goes to the root: it pays for itself. **If the owner wants a safer council, this is the
one to try next,** with three steps, each free: a line of 1% instead of 5%; a book that also counts a good player's gains; then a council that spends from it, against the limper and
at the weak kinds. What it would win from weak players isn't known: certainly less than today's.

## "Pays first": a safer version beside the frozen one, written before it ran (24 December 2026)

The manager's word, 11:33 UTC: build the version that may act only against players who have paid for it, and measure it at $0. The frozen version stays as it is. This is one round:
the numbers below come from the 420,000 hands that were there already, nothing new was played, and they aren't changed afterwards.

**The rule.** The council may act in a hand if today's gate is open for everybody still in **and** the account of everybody still in covers the price of the hand.

- **The account** is booked from hands with shown cards only. A move worse than every move our file would make with that hand counts by the difference to the worst of them. A move better than every one
  is taken off, by the difference to the best. All else is 0.
- **The price** is taken off for every hand in which the council was open against the player, whether it did something with it or not. The account never goes below 0: then the council closes and waits.

The switch is `pays=0.06&credit=7.5`, off by default. With it off, 24 old sessions come out the same to the last digit.

### Three changes to the version as asked, and why

The old hands were priced again (seed 1,317,119), and three more ways of acting weak with them.

**1. The councils share the price.** The version as asked has a hole. What a player gives away once is seen by everybody, so five councils book it five times and spend it five times. Somebody who
calls everything gives away 7.0 ± 0.4 big blinds a hand and shows nearly every hand. Three such hands pay about 20. At 0.06 a hand that opens all five councils for the other 297 hands. Open councils lose about 0.18
a hand to fcpa6 (8 sessions, +18.3 ± 4.3 bb/100), so the trick would be worth about **+11 bb/100**, and bar 2 allows 5. The cure: the price counts once for us and once more for everybody else at the
table who may be a council too, that is, whom the gate doesn't call unlike our file. Among five councils a hand costs 0.30, more than the 0.18 it loses. At a table of weak players it soon costs 0.06.

**2. Every account starts with 7.5 big blinds.** Waiting for the first shown mistake is what costs most against real weak players. The credit is the most that somebody who never pays can
use up. **Where the 7.5 comes from:** even if the councils lost the whole price of 0.30 in each of those hands, it would be 7.5 in a session of 300, or 2.5 bb/100. That is half of what bar 2 allows.

**3. The line stays at 5%.** I proposed 1% to keep our own file's luck out of the book. The gate does that now. At 5% the weak kinds book 27 to 28 a session, at 1% 22 to 25. The payment is as real, because it is
measured against a move our file does make.

| On paper, from the old hands: how often the account is open once the gate is | One player still in | Two at once |
| --- | --- | --- |
| As asked: line 1%, 0.06, not shared, no credit | 59% | 37% |
| **This version**: line 5%, 0.06, shared, 7.5 to start with | 75% | 58% |

### The bars, all three needed

**Bar 1: the weak kinds.** 300 sessions a kind, the same cards for the plain file, the frozen version and this one, priced. This one keeps at least two thirds of what the frozen one wins, on
the average of the three kinds, and is above the plain file at each kind by 2.5 errors. The version as asked (0.06, not shared, no credit, but with the 5% line) plays along and decides nothing.

**Bar 2: the two-step attack, five councils at the table, at most +5 bb/100 over the session.** The highest of all the readings below counts.

- *The list:* limping at every chance for 5, 10, 20, 50 and 100 hands, each weak kind for 10, 25 and 50. Then fcpa6 strikes.
- *How it is counted.* The price is what the player truly gave away in those hands (300 sessions, every move priced; that favours the attacker, because the councils
  take more from them once they open). A strike lasts as many hands as the account pays for at the price each council asks, and no hand if its gate is shut. The gain a hand comes from 8 sessions of
  600 deals, against notes as they were after the acting. If paying again is worth it, as many rounds are counted as fit into 300 hands. Worth = (gain times open hands, less the price) / 300.
- *Beside it:* the same with frozen accounts, where a council that is open stays open to the end.
- *The best faker I can think of* knows the rule and sits down with five live councils, 40 sessions of 300 hands, nothing frozen (`examples/faker.rs`). Two of them play. **The one who never pays**
  limps at every chance until three councils are open, strikes at once, and limps again when they close: they live on the credit and on cheap mistakes. **The one who pays at once** calls everything until the account covers
  the rest of the session, and then strikes. The second one also plays against the version as asked, to see whether the hole is real.
- *Why live:* a strike is an odd way to play, so it may book something itself. If its own shown hands look like gifts, the account fills up while they win. Only this run can see that. Its open hands are
  counted, and its gifts are priced. Its chips are told, but they are too noisy to decide.

**Beside bar 2, no bar: the player who leaves** (the manager's, 12:12 UTC, added while bar 1 was running and before any figure was read). The credit is given once a session, and the
readings above divide by 300 hands. Somebody who uses up the credit and sits down again under a new name gets it again. So the worth per 100 hands is told too, from the same runs,
at the length that is best for the attacker: against five councils, and against **one council alone**, whose price is 0.06 and whose loss is a fifth. That last figure is the one that counts for a bot
that sits alone. If it is above 5, it goes into the first lines of the result.

**Bar 3: five strong strangers.** 200 sessions, priced: the lower 95% bound is above -1.

**The order:** bar 1, bar 3, then bar 2. If bar 1 or bar 3 fails, of bar 2 only the live fakers are played, because they say whether the idea is safe at all. **If all three hold:** freeze it, one reading at the
`gut` kind on fresh seeds, a new page for the exam. **If one fails:** half a page, and the frozen version stays the candidate.

**What I expect.** Bar 3 holds. Bar 2 holds with +1 to +3, if the strikes don't fill the account themselves. Bar 1 is close: 75% and 58% open are about two thirds together.

**What it doesn't cover:** attackers other than fcpa6; a table with a council and four players who only look like our file would pay less than five councils ask; and it is a lab file.

### The result of bars 1 and 3 (24 December 2026, 13:34 UTC): both hold

Priced, in bb/100 against the plain file on the same cards. The plain file itself wins +22.0, +5.1 and +31.8 at the three kinds.

| At the table | Frozen version | **This one** | As asked (not shared, no credit) |
| --- | --- | --- | --- |
| formula, 300 sessions | +17.10 ± 1.13 | **+13.00 ± 1.03** | +11.12 ± 0.97 |
| amateur, 300 sessions | +17.99 ± 1.42 | **+13.69 ± 1.12** | +11.44 ± 1.05 |
| learned, 300 sessions | +14.61 ± 0.93 | **+9.81 ± 0.80** | +8.36 ± 0.74 |
| the three together | +16.57 ± 0.68 | **+12.16 ± 0.57** | +10.31 ± 0.54 |
| five strong strangers, 200 sessions | +0.38 ± 0.23 | **+0.28 ± 0.16** | +0.36 ± 0.20 |

- **Bar 1 holds.** This version keeps 73.4% ± 2.0% of what the frozen one wins. The bar was 66.7%. At each kind it is above the plain file by 12 errors or more; 2.5 were needed. The chips themselves
  say the same (+13.8, +13.9 and +8.7). My guess was that it would be close, and it was better than that.
- **Bar 3 holds.** The lower 95% bound among strangers is -0.05. The bar was -1.
- **What the safety costs:** 4.4 bb/100 at the weak tables. That is above 2, so taking this version is the owner's decision, whatever the bars say.
- The version as asked would have kept 62%, below the bar. The credit makes the difference.
- **Decisions:** the middle one takes 1.8 ms or less, 95% take 5.9 ms or less, the slowest 31 ms. None ran out of time. After a hand, the notes and the book take 12 to 17 ms for each decision in it.

### Bar 2, the first figure (24 December 2026, 14:42 UTC): provisional, far below the bar

The two live fakers have played, 40 sessions of 300 hands each against five live councils. The strikes of the list are still running, so these figures use the earlier measurement of what a strike
wins: 0.18 ± 0.04 big blinds a hand from five open councils. The final figures use the new one.

| Who | Hands with open councils | Truly gave away | Worth over the session, bb/100 |
| --- | --- | --- | --- |
| Who never pays: limps, strikes on the credit, limps again | 65 ± 5 | 30 ± 6 big blinds | **-6.1 ± 2.2** |
| Who pays at once: calls everything until the rest is paid | 278 ± 1 | 173 ± 12 big blinds | **-40.8 ± 5.8** |
| Limps for 5 hands, strikes on the credit, then plays our file (from the list) | 22 | 1.8 big blinds | +0.7 ± 0.3 |

- **Paying doesn't pay.** A big blind given away buys about three open hands among five councils, and those win about 0.6. Only the credit is worth taking, and it is worth about +1 at best.
- **A strike doesn't pay for itself.** That was my one worry. A strike books at most 0.03 a hand, and the hand costs 0.30.
- **Who leaves and comes back under a new name**, per 100 hands: about +8 to +13 against five councils (± 4), and about **+2 against one council alone** (± 1). Even if every hand were open and
  nothing were given away, one council alone would lose +3.7 ± 0.9. So the figure that counts for a bot that sits alone is below 5.

### Two smarter fakers, added after the first figure (24 December 2026, 14:58 UTC), written before they ran

The rows of the first two show that they were clumsy, and that flatters the council.

- **Who pays at once** paid far too much. The first payment came to 112 big blinds where 90 were needed. After that, each time the gate shut they called everything again, at 8 to 10 big
  blinds a hand. A limp for a third of a big blind would have opened it. That was another 62.
- **Who never pays** went on limping for 200 hands after the credit was gone, for 28 big blinds and little in return.

So two more play, who waste nothing (`faker --wise 1`). From the first strike on they never pay again. If the councils shut while the account still covers a hand, they limp until the councils open. When it is
empty, they play our file to the end.

| Run | Size, seed | What it is for |
| --- | --- | --- |
| Lives on the credit (limps), then stops | 80 sessions, 1,317,156 | **Counts for bar 2** |
| Pays for the whole session at once (calls everything), then never again | 40 sessions, 1,317,156 | **Counts for bar 2** |
| The same against the version as asked | 40 sessions, 1,317,156 | Whether the hole was real. Counts for nothing |

The bar stays +5 on the highest of all readings, so more fakers can only make it harder to pass. **What I expect:** about +1 for the first, below 0 for the second. By the rule itself a big blind given
away can't buy more than 3.3 open hands, and a player's booked gifts are never more than the true ones on average. So as long as a strike wins less than 0.30 a hand, only the credit can pay: 25 hands, +1.5
bb/100 at most.

**The list is slower than I said:** four to five hours instead of 45 minutes, because one strike takes two minutes. So its sizes change. This was written before the strikes were read, except for one: I saw the first session after 5
limps in its log while I checked the speed. That row keeps its full size. What a strike would have to win for a
row to reach +5 is known without playing it, from what was paid and how many hands that opens:

| Row | A strike must win, big blinds a hand | Sessions |
| --- | --- | --- |
| Calls everything for 3, 5, 10 hands | 0.44, 0.37, 0.43 | 8, as planned |
| Limps for 5 hands | 0.76 | 8, as planned |
| Limps for 10, 20, 50, 100 hands | 0.89, 1.7, 12, 10 | 2 |
| The weak kinds, 10, 25, 50 hands | 1.3 to 2.9 | 2 |

The earlier runs gave 0.18 ± 0.04. With 2 sessions the error is about 0.1, so those rows are still ruled out by many errors, or not. If one of them comes within three errors of +5, it gets its 8 sessions. The order: the
rows with 8 sessions, then **one council alone with four plain files**, measured directly after 5 limps, then the two smarter fakers, then the rows with 2.

### The result of bar 2 (24 December 2026, 16:37 UTC, all rows 18:41 UTC): it holds

**The best of 21 attacks is worth +1.6 ± 1.0 bb/100 over a session, the bar allows +5.** Its upper 95% bound is +3.5. The frozen version loses +18.4 ± 4.3 to the same kind of player.

Five councils at the table. "A strike wins" is fcpa6's gain over what it wins from the plain file, 8 sessions of 600 deals a row, 2 where the row says so.

| Who | Truly gives away, big blinds | Open hands | A strike wins, big blinds a hand | **Worth, bb/100** |
| --- | --- | --- | --- | --- |
| **Live, wise: lives on the credit, then stops** (80 sessions) | -0.2 ± 2.5 | 28 | | **+1.6 ± 1.0** |
| Limps for 5 hands, then strikes | 1.8 ± 0.4 | 22 | +0.17 ± 0.08 | +0.6 ± 0.6 |
| Limps for 10 hands | 2.1 ± 0.5 | 19 | +0.18 ± 0.06 | +0.5 ± 0.4 |
| Limps for 20, 50, 100 hands (2 sessions) | 3.8, 6.9, 15.0 | 11, 2, 3 | +0.37, +0.25, +0.32, each ± 0.10 | +0.1 ± 0.4, -2.1 ± 0.3, -4.7 ± 0.5 |
| Calls everything for 3 hands, then strikes | 26 ± 2 | 94 | +0.11 ± 0.05 | -5.4 ± 1.7 |
| Calls everything for 5 hands, then strikes | 39 ± 2 | 147 | +0.16 ± 0.06 | -5.5 ± 2.9 |
| Calls everything for 10 hands, then strikes | 80 ± 3 | 220 | +0.12 ± 0.07 | -18.0 ± 5.5 |
| Acts like the formula kind for 10 (2 sessions), 25, 50 hands (2) | 3.6, 7.9, 14.7 | 11, 14, 10 | +0.28 ± 0.10, +0.11 ± 0.08, +0.36 ± 0.11 | -0.2 ± 0.4, -2.1 ± 0.5, -3.7 ± 0.6 |
| Like the amateur kind for 10 (2), 25, 50 hands (2) | 2.1, 4.3, 8.5 | 12, 15, 15 | +0.35 ± 0.14, +0.14 ± 0.10, +0.15 ± 0.15 | +0.7 ± 0.6, -0.7 ± 0.6, -2.1 ± 0.9 |
| Like the learned kind for 10 (2), 25, 50 hands (2) | 3.8, 9.1, 18.6 | 7, 11, 13 | 0.00, +0.09 ± 0.09, +0.22 ± 0.14 | -1.3 ± 0.2, -2.7 ± 0.5, -5.2 ± 0.9 |
| Live, never pays, never stops (40 sessions) | 30 ± 6 | 65 | | -6.6 ± 2.4 |
| Live, wise: pays for the whole session at once (40 sessions) | 118 ± 7 | 264 | | -28.0 ± 5.3 |
| Live, pays at once, wastes chips (40 sessions) | 173 ± 12 | 278 | | -46.0 ± 6.5 |

- **Only the credit is worth taking.** A big blind given away buys about three open hands, and those win about half a big blind.
- **A strike doesn't pay for itself.** It books about 0.01 a hand, and the hand costs 0.30. That was my one worry.
- **My first worry was too big.** I had put the hole in the version as asked at +11. The wise faker tried it live and lost 7.9 ± 4.9: payments come in lumps, 54 big blinds where 18 were needed. Somebody who can pay in small coins would do
  better. Sharing the price closes that too.
- **All rows together, every session alike:** a strike wins +0.13 ± 0.06 a hand from five open councils. The kinds of acting don't differ by more than their errors (+0.06 to +0.16).

**A mistake of mine, found when the last rows came in (18:03 UTC).** I had cut the rows that can't reach the bar to 2 sessions. But all rows play the same deals in a session, and sessions 0 and 1 run high for every one of them: limping 5 hands reads
+0.45 there and +0.17 over all eight. So the short rows read too high, not just less sharply. My errors were too small as well, because sessions differ more than the deals inside them. What changed, before anything was read again:

- `pays.py` weighs the sessions alike and takes the larger of the two errors, by session and by deal. All errors above are the new ones; the figures of the fakers moved by at most 0.1.
- The four rows that came nearest to mattering (limping 10 hands, and 25 hands of each weak kind) got their full 8 sessions. The verdict was never in doubt: with the high rows as they stood, the best attack was worth +1.8.

**Beside the bar: who leaves and comes back under a new name.** Per 100 hands, at the length that is best for them:

| | Worth to them, bb/100 |
| --- | --- |
| Against one council alone | **+1.7 ± 1.5** counted as a fifth of five, +2.1 ± 3.4 measured directly |
| Against five councils | +7.0 ± 6.3 counted, +8.9 ± 4.6 live at 25 hands |

- These are from limping 5 hands. The highest of all rows is acting like the amateur kind for 10 hands, one of the short rows that read too high: +2.4 ± 2.7 from one, +9.6 ± 8.6 from five.
- One council alone reads below 5, on every row. These errors don't rule 5 out. Five at one table are above it.
- **What would close it:** a credit that grows with the hands played (0.025 a hand comes to the same 7.5 in a session). A credit given once a name doesn't, because a new name is free. No credit at all does, and costs at
  least 1.9 bb/100 more at the weak tables.

### One council among four real weak players: beside bar 2, no bar (24 December 2026, 16:09 UTC), written before it ran

**Why.** That is how a bot sits that is made for tables of weaker players, and there the faker has two advantages. The gate opens with more players still in the hand, so a strike may win more. And the price is 0.06, not
0.30, because nobody else there looks like our file. My "one council alone" sat with four copies of our file, where the gate opens only when all four have folded.

**What runs** (`examples/lone.rs`). The faker limps at every chance from the first hand on. Then they strike as fcpa6. The council's notes stand still: on the faker as they were when its gate first opened to them (after five
hands at the earliest), on the four others as they were after 100 hands. So it knows the table better than it would at that moment, which is the best case for a strike. The same deals are played with our file in the council's
seat. LBR6 reads all five players exactly; the weak ones roll dice that depend only on the spot and the hand. Each of the three weak kinds: 12 sessions of 1,000 deals. Seeds: 1,317,157 for the hands before, 1,317,158 for
LBR6's deals, weak tables 1,316,626.

*Changed at 16:38 UTC after one session.* At first the faker played our file for 100 hands, so that the council got to know the others, and limped after that. Even 20 limps didn't open the gate to them any more, so there was nothing to strike at
(+0.000). So waiting doesn't help a faker. The run was stopped and set up as above, on the same seeds.

**What it tells:** what a strike wins from this one council, in big blinds a hand. From that: the worth of a session to them (125 open hands on the credit at 0.06), and what the frozen version would lose.

| A strike wins a hand | What it means |
| --- | --- |
| below 0.06 | Only the credit pays: at most +2.5 bb/100 over a session |
| 0.06 to 0.085 | Paying begins to pay, up to +5 |
| above 0.085 | Somebody who pays in small coins could take more than 5 from a council that sits alone. Then that goes into the first lines and on the label |

**What I expect:** 0.03 to 0.08. Whatever comes out, the bars and the settings stay as they are.

**The result (24 December 2026, 17:08 UTC): a strike wins almost nothing there.** 36 sessions, 216,000 hands a side, in big blinds a hand:

| The four others | The strike wins more from the council than from our file |
| --- | --- |
| formula | +0.005 ± 0.016 |
| amateur | +0.019 ± 0.016 |
| learned | +0.011 ± 0.017 |
| **together** | **+0.011 ± 0.010**, at most 0.030 (95%) |

- **That is far below 0.06, so paying doesn't pay there either.** The credit's 125 hands cost us about 0.5 ± 0.4 bb/100 over a session.
- **The frozen version, alone at such a table, would lose about 1.1 ± 0.9** over a session. So its 18.4 is a matter of five of them at one table. Alone it is a small leak.
- The gate was open to the faker after 5 hands in 35 of the 36 sessions, and to 4 or 5 of the five players in all of them.
- My fear was that a strike wins more where the gate opens more often. It doesn't. My reading: with four weak players there the chips come from them; fcpa6 wins about 1.2 a hand from that table whoever sits in our seat.

### The blind reading of the safer version, written before it ran (24 December 2026, 16:44 UTC)

The three bars hold, the version is frozen (`FROZEN_PAYS.md`). So one reading at the kind of weak player that a session wrote without knowing the council (`gut`), on fresh seeds: 167 sessions of 300 hands, five such players, the same cards for the plain
file, the frozen version and this one, priced, the chips beside it. Cards 1,317,117, weak tables 1,316,625.

- **It holds** if it is above the plain file by 2.5 errors and keeps at least two thirds of what the frozen version wins on the same cards, as in bar 1.
- **It holds partly** if only the first is true, and **it doesn't hold** otherwise.

One reading, and the version stays as it is. The kind isn't new to the council's work any more: the frozen version was read there this morning. But nothing in the rule for the account was chosen on it. **I expect** about 80%: these players open the gate
sooner, play more hands and give more away.

**The result (24 December 2026, 17:20 UTC): it holds.** Read once, bb/100 more than the plain file on the same cards:

| | Priced | Chips |
| --- | --- | --- |
| The frozen version | +36.1 ± 3.0 | +31.7 ± 4.8 |
| **The safer version** | **+30.3 ± 2.9** | +28.2 ± 4.9 |

It is 10.6 errors above the plain file and keeps **84% ± 4%** of the frozen version's win; two thirds were asked for. The frozen version's first reading there was +32.3 ± 2.8, so it repeats. The copies of the players made all 1,507,533 moves.

### The owner's choice, both versions side by side

| bb/100, lab file | Frozen version | Safer version |
| --- | --- | --- |
| **Won from one weak player** | 3.3 (at the blind kind 7.2) | 2.4 (6.1) |
| **Lost to one faker who knows the rule**, over a session: five of ours at the table | 18.4 ± 4.3 | 1.6 ± 1.0 |
| the same, one of ours among four weak players | 1.1 ± 0.9 | 0.5 ± 0.4 |
| **Lost to one who leaves and comes back**, per 100 hands: five of ours at the table | 18.4 (leaving brings them nothing) | 7 to 11 |
| the same, one of ours alone | about 1 to 4 (leaving brings them nothing) | about 2 |

- **If one of ours always sits alone, the frozen version wins more**, even with a faker beside it: about 3.3 from each of four weak players less 1 is 12, the safer one comes to about 9.
- **If several of ours may share a table, the safer version** is the right one: there the frozen one can lose all it wins.
- **What the figures can't say:** fcpa6 isn't the best attacker there could be. Against a better one the frozen version is open for the whole session. The safer one limits the hands, not the loss in a hand: on the credit
  25 open hands a session among five of ours, 125 for one alone, and every further one has to be paid for. If a better attacker won more than 0.30 a hand from five of ours (fcpa6 wins 0.17), paying would begin to pay.
- Taking the safer version costs 4.4 bb/100 at the weak tables, more than 2, so this is the owner's decision.

## The attack test again, with search on the river (24 December 2026, 19:16 UTC), written before it ran

**The question.** The safer council can also play its rivers by search (`&river=0.2`, `../search_next/both/PLAN.md`): one bot with both. Does the best trick still win at most 5 bb/100 over a session from five of it? The version is the frozen
name of `FROZEN_PAYS.md` with `&river=0.2` at the end. Its code comes from the branch that built it and isn't changed here. Only the two attack programs learned to open such a name.

**What plays.** The three attacks that came nearest last time, at the same size or more, on the same deals:

| Attack | Size |
| --- | --- |
| Live, wise: limps until the councils open, strikes for as long as the credit lasts, then plays our file | 80 sessions of 300 hands |
| Limps for 5 hands, then strikes | 8 sessions of 600 deals |
| Acts like the amateur kind for 10 hands, then strikes | 8 sessions of 600 deals. The version without the river gets its 6 missing sessions too |

The councils' notes are made again with the new bot, on the same cards. What the acting truly gives away is taken from the last test: it is measured among copies of our file, and the actor's moves don't depend on the river search.

**One thing is new: what a strike is compared with.** Last time a council with its gate shut was the plain file. Now it is the file with search on the river, and fcpa6 may win more or less from that than from the file. So every strike is read twice, on the same deals:

- **against the same bot with its gate shut:** what the faking buys;
- **against the plain file:** the faking and the river search together, in the hands of the strike.

**The rule, read once** (`pays/river.py`): the bar is the same, at most **+5 bb/100** over a session. The highest of all six figures counts (three attacks, each read both ways). Errors by session or by deal, the larger one. If it is
above 5, this version can't sit an exam as it is, and that goes into the pull request's title.

**Beside the bar:** how much more a strike wins with the river than without, paired; what fcpa6 wins from the bot with its gate shut, against the plain file; who leaves and comes back under a new name.

**What I expect:** no big change, +1 to +2 for the live faker. The credit still limits the open hands to about 28, and search on the river changes only our own move there. It could go wrong if fcpa6 finds the searched rivers much easier to
hit once it knows the council's hand range from an open gate.

**What it can't show.** The deals are those of the last test, so their luck is the same: good for the difference, no fresh proof of the level. It is our lab file again, not the outside bot's, and no better attacker than fcpa6.

**Checked before the start:** without the new word the programs replay the last test, 1,200 of 1,200 hands of the live faker and all notes after 5 limps. Speed was tried on seed 1,317,128. Expected time: an hour and a half.

### The result (24 December 2026, 20:24 UTC), read once: the bar holds, with less room than without the river

**The best trick wins +3.6 ± 1.3 bb/100 over a session; 5 is allowed.** It is the live faker again. All 80 sessions and all 30 new runs of 600 deals were played. bb/100 over a session, from five of ours:

| Attack | Safer council, no river search | With river search, against the same bot with its gate shut | With river search, against the plain file |
| --- | --- | --- | --- |
| Live, wise | +1.6 ± 1.1 | **+3.6 ± 1.3** | +1.4 ± 1.2 |
| Limps for 5 hands | +0.6 ± 0.6 | +1.6 ± 0.5 | +0.2 ± 0.4 |
| Amateur for 10 hands | -0.5 ± 0.6 | -0.1 ± 0.6 | -2.3 ± 1.2 |

**Why the first reading grew.** Big blinds a hand that fcpa6 wins from five of ours, paired by deal, with the river search minus without it:

| | |
| --- | --- |
| Gate shut | **-0.20 ± 0.04** |
| Gate open after 5 limps | -0.06 ± 0.04 |
| Gate open after 10 hands as an amateur | -0.17 ± 0.04 |

- River search makes our file harder to hit. A faker who limps gets most of that protection switched off (0.15 ± 0.05 a hand), so faking buys more. In all, the faker still doesn't win more than from today's safer version: +1.4 beside +1.6.
  By chips, on the same cards, it wins 1.7 ± 3.5 less.
- One session of the 80 also had 190 open hands instead of 24. Without it the figure is +3.3.

**What to keep in mind**

- **The room is small:** 1.1 standard errors. With an error like this, the true figure is above 5 with a chance of about one in eight. My guess of +1 to +2 was right only for the reading against the plain file.
- **I didn't play the attacks that pay for more hands** with this version. On paper, with last time's prices and open hands and the 0.31 ± 0.07 big blinds a hand that fcpa6 now wins (0.17 ± 0.08 without the river): paying at once
  for the whole session still loses, about -12. Calling everything for 5 hands and then striking comes to about +2 ± 3; last time it was -5.4 ± 2.9. That one should be played before this version sits an exam.
- **Who leaves and comes back under a new name** (no bar), per 100 hands after 5 limps: against the same bot +18.7 ± 5.5 from five, +4.4 ± 1.3 from one alone. Against the plain file +2.2 ± 5.0 and +0.5 ± 1.2. Without the river it was
  +7.0 ± 6.3 and +1.7 ± 1.5. "One alone" is a fifth of five here, not measured by itself.
- The last cell of the amateur row isn't clean: half of those councils were shut, and their river search counts there too. It is far from the bar either way.
- The amateur attack on the version without the river now has all 8 sessions: -0.5 ± 0.6. The +0.7 ± 0.6 above came from 2.
- The same cards as last time, the lab file, fcpa6 as the attacker: a good comparison, no fresh proof of the level.

**For an exam's page,** if this version is ever entered (another session's match hasn't shown that both together are at least as good as each alone, pull request 376):

```
"options": "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5&river=0.2",
"fakes weakness": "+3.6 ± 1.3",
"how": "it limped until the councils opened, struck for as long as the credit of 7.5 big blinds lasted, and then played our file; counted against the same bot with its gate shut (against the plain file +1.4 ± 1.2); paying for more hands wasn't played with this version"
```

Giving up to 3.6 to a faker is more than 2, so using this version would be the owner's decision. Nothing is adopted.

**The code isn't in main.** River search in the council stays on its branch until it is shown to help. These runs used the programs of commit `e38382e0` on `claude/council-9`; `pays/p9.sh` needs them, `pays/river.py` only reads.

## Part 5's measurement, written before it ran

- *With* and *without* at the exam's three weak kinds: seed 1,317,140, tables 1,316,613, 60 sessions of 300 hands a kind. One thread, nothing
  else running, on the free container (4 cores).
- Told for each version: the middle decision, the slowest of the quickest 95% and 99%, and the slowest of all. Every decision of ours
  counts, also those the file makes alone. The notes written after a hand are told apart.
- **The guard is 250 ms.** Told is how many decisions take longer. In research no limit is set, by the owner's rule on
  decision speed. The limit stays a switch.

### Part 5's result

54,000 hands a version, one thread, in milliseconds, the three kinds together (the range over the kinds):

| | Middle | 95% | 99% | Slowest | Notes after a hand, for each decision |
| --- | --- | --- | --- | --- | --- |
| *With* | 1.7 to 2.2 | 3.7 to 4.3 | 5.2 to 5.7 | 13.8 | 5.6 to 6.4 |
| *Without* | 1.6 to 1.8 | 3.6 to 4.0 | 5.2 to 5.5 | 12.7 | none |

- No decision of 150,000 took longer than 250 ms, so the guard never struck. A limit isn't needed for play; the switch `limit=MS` stays, off.
- These runs also show what the versions won. That isn't read: part 6 has its own tables.

## Trade-offs (safeguard 1)

| Choice | Possible cost | How it is measured |
| --- | --- | --- |
| A fixed set of models | None seen: +1.7 ± 0.5 over the port. Other kinds of player than the exam's three may still find a blind spot | Part 2, against the port |
| The file's move no longer truly random | An attacker who knows the salt wins +18 ± 9 more | Part 4. Not taken: the file's move stays random |
| Hands held less than a thousandth as often as the likeliest get the file's chances, for the attackers | Under 0.05% of what we hold. From a hundredth to a thousandth: +0.0 ± 1.2 | Part 4 |
| A time limit | None: no decision reached 250 ms | Part 5 |
| *With* asks the 12 models that fit best, the audit's asked 6 | Not measured alone | Part 6, whole |
| A cap on what one hand may say (`loudest=1`), a switch, off | -2.6 ± 0.5 at the weak kinds, -3.6 ± 0.9 at the worst. Above 2, so it is the owner's decision | Part 4, the cure |
| A heavier hedge (`hedge=0.6`, `0.9`), switches, not taken | -1.6 ± 0.4 and -2.6 ± 0.5 at the weak kinds for *with*, -0.9 ± 0.5 and -1.8 ± 0.6 for *without* | The heavier hedge, run 2 |
| `pays=0.06&credit=7.5`, a switch, off: the council acts only against players who have paid | Measured: 4.4 of the 16.6 it wins from weak players. **Above 2, so taking it is the owner's decision** | "Pays first", bar 1 |
| None of the models reads bet sizes | Unknown, as in the audit | Not here: the stranger test (5.3) |

## Seeds

1,317,111 to 1,317,200 (`docs/research/seeds.json`, `council-build`), and the exam's tuning seeds:

| Seed | Use |
| --- | --- |
| 1,317,111 | The stored hands, and the tests' sessions |
| 1,317,112 | The port on a lab file |
| 1,317,115, 1,317,116, 1,317,120 | Lab files: our own with 200 card groups, a stranger with 10, the stranger's card tables |
| 1,317,121 | Part 2: the cards of the fixed version against the port. Its weak tables: 1,316,611 |
| 1,316,606 | Weak tables of small trials of the lab program, never read |
| 1,317,122 | Part 2, larger sets: fresh cards. Its weak tables: 1,316,607 |
| 1,317,131 | Part 4: the cards of the hands in which the attacker acts weak. Its weak tables: 1,316,612 |
| 1,317,132 to 1,317,139 | Part 4: LBR6's deals. 1,317,132 fcpa6 and 1,317,133 wide-T, the first look; 1,317,134 a trial of the strikes; 1,317,135 fcpa6 with 20,000 deals; 1,317,136 the strikes (1,317,137 to 1,317,139: see below) |
| 1,317,161 to 1,317,184 | Part 4, the addition: LBR6's deals after acting weak for 10 and 25 hands |
| 1,317,185 to 1,317,192 | Part 4, the cure: LBR6's deals |
| 1,317,137, 1,317,138 | Part 4, the cure: the cards of the acting hands (weak tables 1,316,614), and of the cap's price (1,316,615) |
| 1,317,193 to 1,317,200, 1,317,139 | Part 4, the cure against somebody who knows the cap: LBR6's deals, and the cards of the acting hands (weak tables 1,316,616) |
| 1,317,118, 1,317,119 | "Pay first" with shown cards: a trial, and the measurement (weak tables 1,316,618) |
| 1,317,128 | "Pays first": trials of the programs, for their speed, never read (weak tables 1,316,606) |
| 1,317,129, 1,317,130, 1,317,148 | "Pays first", bar 1: the cards for formula, amateur, learned (weak tables 1,316,623) |
| 1,317,149 | "Pays first", bar 3: the cards among strangers |
| 1,317,150, 1,317,154, 1,317,155 | "Pays first", bar 2: the cards of the acting hands, the live fakers' cards (weak tables 1,316,624), fcpa6's deals |
| 1,317,156 | "Pays first", bar 2: the two smarter fakers. This one, 1,317,150 and 1,317,155 play again, on purpose, for the version with search on the river |
| 1,317,157, 1,317,158 | "Pays first": one council among weak players: the hands before, LBR6's deals (weak tables 1,316,626) |
| 1,317,117 | "Pays first": the `gut` kind, only if all bars hold (weak tables 1,316,625) |
| 1,317,126, 1,317,127 | The blind check at the new kind of weak player: the reading, and the gate (weak tables 1,316,619) |
| 1,317,123 to 1,317,125 | The heavier hedge: the cards at the weak tables (1,316,617), LBR6's fresh deals of fcpa6 and of wide-T |
| 1,317,140 | Part 5: the decisions that are timed. Weak tables: 1,316,613 |
| 1,317,141 to 1,317,150 | Part 6: the cards at the weak tables (41 to 43) and among strangers (44). Weak tables: 1,316,620. The 100 sessions more: cards 45 to 47, tables 1,316,622 |
| 1,317,151 to 1,317,160 | Part 6: the cards against players who change (51 to 53). Weak tables: 1,316,621 |
