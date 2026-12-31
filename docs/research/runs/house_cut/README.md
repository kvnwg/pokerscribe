# The house's cut: what does it cost never to have practised it? (30 December 2026, $0)

## Like you're five

At a real table the house takes a few chips out of every pot for itself. Our bot has never seen that: in all its practice the whole pot went to the winner. A pot is worth a little less when somebody nibbles at it, so perhaps our bot goes into too many small ones. We make two bots that learned in exactly the same way, one with the nibbling and one without, put each into the same chair with the same cards at a table where the house does nibble, and count who has more chips at the end.

**Status: the plan is written, the files are being trained, nothing is counted yet.**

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
