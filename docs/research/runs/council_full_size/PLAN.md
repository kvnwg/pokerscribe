# The council at full size: one small paid test

**Status:** ready to launch, not launched. The owner approved it on 23 December 2026 (decision 3 of
the engineering audit, cap $5). `LAUNCH.md` has the commands.

**The question.** The council is a set of very different models of weaker players. Our bot plays its
stored strategy. It leaves it only when every model says that another move wins more. In the lab it
gained at all 16 kinds of weaker tables and hardly ever acted against strong ones. Does that hold on
our full-size file?

**What runs.** The audit's program `x24`, unchanged
([the audit](../audit_2026_12_23/APPENDIX.md), sections 3 and 13), on Mark 3's 4,096M file (R4)
with all 200 card groups. One 64-core Spot machine. It deletes itself. Two versions play the same
deals:

- **The council** as it is. It keeps notes on each player for a session, and a gate holds it back
  until a player looks unlike us.
- **Without memory and gate.** Simpler. It keeps no notes on anyone.

At every table the kind of model that the table's players come from is left out.

| Part | Tables | Play, both halves together |
| --- | --- | --- |
| 3.1 Weaker players | doubles-small, doubles-big (copies of single real people) | 8 minutes each |
| | real-average; stations | 4 minutes; 3 minutes 20 |
| | recs, types-small, types-big | 3 minutes each |
| | real-five, recmix, mixed, sensible-tag | 2 minutes each |
| | nits, copies of our own file | 1.5 minutes each |
| 3.2 Strong opponents | a stranger with 10 card groups, Route L's 4,096M file, R4 playing only its likeliest move | 5 minutes in sessions of 300 hands, 6 in sessions of 3,000 |
| 3.3 Players who change | doubles-small, doubles-big, real-average, stations: 150 hands as themselves, then R4 | 2 minutes each |

- **Two halves on different seeds**, half 1 whole before half 2. Each half of a table is 8 processes
  with their own seeds (1,316,951 to 1,316,982, `docs/research/seeds.json`).
- **The stranger** is trained on the machine in 4 minutes with the audit's fast trainer.
- Without memory a session's length means nothing, so only the council plays the sessions of 3,000.

**Left out.** B0: the program can't seat it. The types learned from professionals: they aren't in the
repo.

## The reading (fixed before the run)

Played and priced stand side by side. Played is the result on the cards. Priced values every changed
move against the true players, which is quieter. The session is the unit for played. The program
prints no error by session for priced, so there the unit is a whole process of sessions. Priced
doesn't exist at sensible-tag and at strong opponents: the reader says "not priced".

A version **passes** if, on both halves together:

1. No table of 3.1 is clearly lost: z below -2, played or priced.
2. The average priced gain at single real people (the two doubles tables) is above +4.
3. At every strong opponent the lower 95% bound of the played gain is above -3.
4. At every table of players who change, the loss after the change is smaller than the gain before.

- **Go on** if a version passes. If both pass and the one without memory is within 2 standard errors
  of the council, build that one. "Within" means: priced, at single real people, and at no table
  of 3.1 behind by more than 2 standard errors in both halves.
- **Stop** if each version clearly loses a table in both halves. A version that does so is out.
- **Anything else** is "not yet", with the reasons, and goes to the owner.
- A missing table, or one under 20,000 hands, means "not read".
- The reader names every table where the halves differ by more than 2.5 joint standard errors. An
  average never hides a table: all are printed.

With 13 tables, a harmless version still has some chance of one false "clearly lost". It takes both
halves to stop.

## Size and cost

Measured on a free 4-core container with small files: 17 hands a second for each thread at the
doubles, 8 at recs and 9 at strong opponents, with both versions playing. R4 is a much bigger file, so
the machine may be slower for each thread. It has 64 of them. The errors come from the audit's own
runs with 200 card groups.

| Table | If each thread is half as fast | If it is a quarter as fast |
| --- | --- | --- |
| The doubles, each | 260,000 hands: ±0.8 council, ±1.1 without | 130,000 hands: ±1.2, ±1.5 |
| real-average | 120,000 hands: ±2.4 | 60,000 hands: ±3.4 |
| recs (the slowest) | 48,000 hands | 24,000 hands (the least it may have is 20,000) |
| Strong opponents, each | 88,000 hands: ±1.8 without memory | 44,000 hands: ±2.6 |

- **The weak spot is condition 3 for the version without memory.** At half speed its true gain at
  a strong opponent must be about +1.9 to pass there three times out of four, and at a quarter about
  +3.9. The council changes almost nothing there, so its error is far smaller.
- **Time:** 84 minutes of play, about 11 of loading files (46 times 10 to 15 seconds) and about 16 of
  setting up. That's about 1 hour 50 minutes.
- **Cost:** about $2.70 at $1.45 an hour. The cap is $5.
- A Spot stop loses the table in progress and the set-up time, nothing else.

## What it can and can't show

- The models of real people come from hands of 2009. They don't adapt.
- **Trade-offs.** The time a table gets is fixed, not its hands, so the cost is known beforehand. The
  stranger is a small file, weaker than R4. Its strength isn't measured apart; the column "the
  file itself" shows how the plain file does against it.
- **Free check (safeguard 2).** The audit's lab runs, at the same tables on two files with 200 card
  groups. Nothing is trained for play here.
- No held-out table and no LBR6-wide-H. A pass promotes nothing. It lets step 5.1 of the audit's
  roadmap, the council in the real code, begin.

## The dry run

The whole job ran for real on the free container, on two small lab files trained with the audit's fast
trainer (`dry_run/rehearse.py`). It built `x24`, the trainer and the card builder from this checkout.
It built and trained a stranger with 8 card groups, made the likeliest-move file, played all 23 tables
in both halves at 6 seconds each, and printed the tables and a verdict: `dry_run/reading.txt`.
Exit 0.

- **Its verdict was "not yet", and it means nothing.** Its tables have 400 to 1,200 hands, and sessions
  of 10 hands.
- **What it changed:** a whole session of 3,000 hands needs about two minutes on a thread here. Those
  tables now get three minutes a half, not under two. The clock cuts a session short: on a thread half
  as fast it would be about 2,200 hands long. The reader's hands and sessions columns show it, and the
  result must give the real length.
- **Not tested here:** the Arm machine itself, and x24 on a file as big as R4. The program has no
  code for one kind of processor, and its engine parts already run on that machine type.
- The stops, restarts, wrong files and failing tables are tested with stand-ins (`tools/council/tests`).
