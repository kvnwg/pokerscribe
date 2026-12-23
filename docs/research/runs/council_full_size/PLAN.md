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
| | real-five, recs, recmix, mixed, types-small, types-big, sensible-tag | 2 minutes each |
| | nits, copies of our own file | 1.5 minutes each |
| 3.2 Strong opponents | a stranger with 10 card groups, Route L's 4,096M file, R4 playing only its likeliest move | 5 minutes in sessions of 300 hands, 3 minutes 40 in sessions of 3,000 |
| 3.3 Players who change | doubles-small, doubles-big, real-average, stations: 150 hands as themselves, then R4 | 2.5 minutes each |

- **Two halves on different seeds**, half 1 whole before half 2. Each half of a table is 8 processes
  with their own seeds (1,316,951 to 1,316,982, `docs/research/seeds.json`).
- **The stranger** is trained on the machine in 5 minutes with the audit's fast trainer.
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

Filled in from the dry run, before launch.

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

Running.
