# The house's cut: what does it cost never to have practised it? (30 December 2026, $0)

## Like you're five

At a real table the house takes a few chips out of every pot for itself. Our bot has never seen that: in all its practice the whole pot went to the winner. A pot is worth a little less when somebody nibbles at it, so perhaps our bot goes into too many small ones. We make two bots that learned in exactly the same way, one with the nibbling and one without, put each into the same chair with the same cards at a table where the house does nibble, and count who has more chips at the end.

**What came out:** the nibbling does take a lot from us, about 8 blinds in 100 hands. But having practised with it hardly helps. Among strong players that know the nibbling, the bot that practised it wins half a blind more. At tables with weak players it even wins 3 blinds less, because it stays out of pots that weak players would have paid into. So we leave our bot as it is.

**Status: ANSWERED, 30 December 2026, 15:54 UTC. Both bars are missed, so by the stop rule there is no step 2.** Every count was read once, when it was complete.

## The answer

In bb/100 for one chair, one standard error, the mean of the two pairs. 24,000 sessions of 300 hands in each row, no move that isn't allowed.

| What the file that practised the cut wins more | At a table with the cut, net | By pair | At a table without a cut |
| --- | ---: | ---: | ---: |
| Among five strangers that know the cut (`scut`) | **+0.47 ± 0.20** | +0.58, +0.35 | -1.16 ± 0.21 |
| Among five strangers that never practised it (`splain`) | -0.47 ± 0.22 | -0.59, -0.36 | **-2.08 ± 0.23** |
| At the weak tables, the three kinds together | **-3.00 ± 0.24** | -2.72, -3.29 | **-4.40 ± 0.25** |
| `formula` | -4.03 ± 0.37 | -3.42, -4.63 | -5.29 ± 0.38 |
| `amateur` | -3.34 ± 0.45 | -3.43, -3.25 | -4.61 ± 0.46 |
| `learned` | -1.65 ± 0.43 | -1.32, -1.98 | -3.31 ± 0.44 |

1. **The price of never having practised the cut is about half a blind among strangers that know it, and nothing at all elsewhere.** Less two errors it is +0.07 there, and the bar was 1. At the weak tables the bar was +2, and the figure is 3 below nothing.
2. **The other way round: no, one can't always use the file that knows the cut.** At a table without one it loses 2.08 ± 0.23 among strangers and 4.40 ± 0.25 at the weak tables. With two errors on top that is far over the limits of 1 and 2.
3. **What the house takes** from our chair, and what is left:

| Table | The house takes from `plain` | from `cut` | `plain` without a cut | `plain` with it, net |
| --- | ---: | ---: | ---: | ---: |
| Five `scut` | 7.6 | 6.0 | +2.1 | -5.5 |
| Five `splain` | 8.8 | 7.2 | +1.9 | -6.8 |
| `formula` | 7.6 | 6.3 | +28.3 | +20.7 |
| `amateur` | 7.1 | 5.9 | +13.2 | +6.1 |
| `learned` | 8.9 | 7.3 | +33.3 | +24.3 |

**What that says about real tables.** With this cut, a chair has to win about 8 blinds in 100 hands from the others just to come out level. These small files don't among strong strangers, with the cut practised or without. They do at every weak kind. Which table one sits at matters far more here than which of the two files one has.

**Why practice with the cut doesn't help** (what the figures suggest, not tested): the file that knows the cut pays the house 1.3 to 1.7 less, so it plays fewer or smaller pots. Among players who do the same that is just worth it. Against people who give chips away, the pots it stays out of were worth more than the nibble.

**What this doesn't say:**
- It is about small files (30 card groups, short practice) without the council and without the thinking. A stronger file may show another figure. The rule stops here because nothing seen comes near the bars.
- It is about one cut: 5%, at most 3 blinds. A higher cap would weigh more.
- The error is that of the cards. Two trainings of each sort agree in every row in which they were compared, but they are only two.
- **Our thinking can't take the cut into its sums today:** the solver supports it on the turn and the river, but where the thinking looks ahead with our file's own values (the flop, and the turn played live) it refuses a table with a cut, and the bot's name has no word to say it. So our best bot thinks about every pot as if it were whole. What that costs wasn't measured.

## The plan, written before any counted hand (10:15 UTC)

**The cut** is `Rake::K1`: 5% of a pot, at most 3 big blinds, nothing in a hand that ends before the flop.

**The files.** The recipe of `../stack_sizes/README.md` to the letter (`programs/train.sh`): tree `six-mwi` with merged limps, 100 blinds, 30 card groups, 20 million rounds, 128 hands a deal. Only the word `rake` differs.

| File | Practised with the cut | Card groups | Training seed |
| --- | --- | --- | ---: |
| `plain`, `cut` | no, yes | `k30` | 1,321,181 both |
| `plain2`, `cut2` | no, yes | `k30` | 1,321,182 both |
| `splain`, `scut` | no, yes | `k30s`, the strangers' own (1,321,184) | 1,321,183 both |

**Two pairs, not one.** One training's luck was 0.10 ± 0.47 bb/100 in the stack sizes' check, so it could be as large as 1, and 1 is the bar here. The brief asked for two files; the second pair costs only time.

**One count gives both tables.** A plain file doesn't look at the cut, so it plays the same hand to the last chip with it and without. `exam play --rake 5,3,nfnd` (new, off without the word) therefore writes the result net of the cut, what the house took from our chair, and the result without the cut. All-in hands are paid by equity, the cut taken off each run-out.

| Count | The five others | Cards (stream) | Sessions of 300 hands | Expected error of the price |
| --- | --- | ---: | ---: | ---: |
| `scut` | strangers that know the cut: a good player at a real table does | 1,321,191 | 24,000 | about 0.2 |
| `splain` | strangers that never practised it | 1,321,192 | 24,000 | about 0.2 |
| `formula`, `amateur`, `learned` | the weak kinds, tuning players 1,316,672 to 674 | 1,321,193 | 8,000 each | about 0.2 for their mean |

Arms in every count: `plain`, `cut`, `plain2`, `cut2`. All files read bets with `read=never-all-in+near-all-in+tiny-first`. The errors are guessed from the stack sizes' 30 to 47 bb/100 a session.

**What is read** (`programs/read.py`, each count once, when it is complete):

1. **The price of never having practised the cut:** what `cut` wins more than `plain`, net, at tables with the cut, the mean of the two pairs. Among strangers it is read at `scut`; at the weak tables as the mean of the three kinds.
2. **The other way round:** the same difference at tables without a cut, at `splain` and at the weak tables. Can one always use the file that knows the cut?
3. **What the house takes** from our chair in bb/100, everywhere.

**The bars.**

- **Step 2 happens only if** the price less two of its errors is at least 1 bb/100 among strangers, or at least 2 at the weak tables, **and** both pairs have it above nothing. The error is that of the count; the two pairs beside each other show the luck of training.
- **The stop rule:** if both stay under, the page is written and nothing more is played.
- The file that knows the cut may be called safe at a table without one if what it loses there plus two errors is under 1 among strangers and under 2 at the weak tables.
- No count is made longer because of what it says. The price at `splain` with the cut is shown beside and decides nothing.

**Step 2, if it comes:** the thinking told and not told about the cut on `plain`, then the council told and not told. Its sizes and bars are written here before its first counted hand (cards 1,321,194 to 199).

**Practice** (never counted): cards 1,321,211 to 1,321,220, to time the programs and to check that the results without the cut are those of the same table played without the word.

**The practice (11:17 to 11:21 UTC, 200 sessions at `formula` and at five `plain`):** the results without the cut are to the last digit those of a run without the word; net and what the house took add up to the result without the cut; no move that isn't allowed. A pair is off by 40 to 41 bb/100 a session, as guessed. Only checks and spreads were looked at, no mean was printed. With a training beside it, 100 sessions of two files took 30 to 35 seconds, so the five counts take perhaps 3 to 6 hours. The sizes and bars stay as written. The error of the three weak kinds together takes them as independent, though they share the cards; the players differ.

**A stop (12:22 UTC):** the disk was full when `splain` was to be written, so that training is played again from its start with the same command, after `cut2`. Nothing else was touched by it, and no count had begun. The counts begin about half an hour later, at about 14:00 UTC.

## What may hide something

- **Small files.** 30 card groups and short practice. What a weak file gets wrong hides part of what a better one would do with the cut, or adds to it.
- **At `scut` the strangers are right for the cut and we aren't.** At a real table many others aren't either. `splain` shows that case.
- **The thinking and the council aren't in step 1.** They could take some of the price back, or not. That is step 2.
- **Only one cut.** Small stakes often have a higher cap in blinds, high stakes a lower one. K1 is one usual shape.
- **The weak players don't change for the cut.** They don't know of it, as most people wouldn't.
- **The equal trainings share their first cards** (one seed for a pair), but with four threads they part soon. They are two trainings, not one.
