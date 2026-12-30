# The sealed people, once: do people whom nobody has met pay the new council more?

**Status, 30 December 2026, 08:30 UTC: opened once and read once. It passes.** People whom nobody has met pay the chosen new council, B, **10.1 ± 2.1 bb/100 more** than today's (4.8 errors, 2.5 were asked). $0. Nothing is adopted by it.

## The answer

The same seat at the same 1,000 tables, five of the sealed people of seed 1,317,861 at each, 300 hands. The bots don't think here.

| | bb/100 | More than today's council |
| --- | ---: | ---: |
| Today's council | +37.7 ± 2.1 | |
| **B, the careful one (`trim-rise-0.02`, chosen)** | **+47.8 ± 2.3** | **+10.1 ± 2.1** |
| A, the brave one (`lent-rise-0.02`, beside it) | +44.0 ± 2.3 | +6.3 ± 2.2 |
| The file alone, with its mend | +23.5 ± 2.0 | -14.2 ± 1.2 |

- **Real people pay it less than the exam's weak tables do** (there +21.7 ± 0.8). Whoever tells the owner what the new one brings against people says about 10, not about 20.
- **The brave one isn't ahead of the careful one here:** B less A is +3.8 ± 2.1 (by the ten blocks), on the exam's weak tables it was -10.0 ± 0.8.
- By blocks of 100 tables B is ahead in all ten: +8.9, +16.1, +6.3, +6.0, +11.2, +5.8, +6.3, +10.1, +25.9, +4.1. A is behind in two of ten.
- Reading: [`reading.txt`](reading.txt), by `tools/council/sealed.py` as it was written on 25 December (its last row, "without the fifth kind", is A here: the program's words are older than this use). Rows: [`rows/`](rows/), names: [`versions.json`](versions.json). The means of the ten blocks, reckoned a second time by another few lines, give the same: +10.08 ± 2.08 and +6.33 ± 2.07.
- **The seed 1,317,861 is open from now on.** The other nineteen (1,317,862 to 1,317,880) stay closed. **Put right at 09:30 UTC:** the seeds are twenty sets of tables, not twenty groups of people. All twenty draw their players from the same sealed people (`engine/crates/folk/data/folk-sealed.bin`), so with this reading those people have been met once, by three forms, and only the tables of the other nineteen seeds are new. So nobody builds or chooses on seed 1,317,861 either, although it is open: the climb, for one, stays with the open people. The next version that is asked here meets the same people at new tables, and that has to be said beside its figure.

## Before it (as it stood at 04:45 UTC)

They were to be played after the exam was read ([`../../exam/braver/PLAN.md`](../../exam/braver/PLAN.md)), only for what passes there, once.

**Like you're five.** We kept twenty envelopes with real people's ways of playing closed since the 25th of December. Nobody has played against them, not even to try. When the new bot has passed its exam, we open one of them and look whether it wins more from these people than today's bot. An envelope can be opened only once, because after that we have seen what is inside.

## The plan (written before the exam is read and before the envelope is opened)

- **Who sits there:** five people of the folk's seed 1,317,861 at each of 1,000 tables, 300 hands each, and one of ours. The folk are made of single real players from old public hand histories, nameless ([`engine/crates/folk/README.md`](../../../../../engine/crates/folk/README.md)). The other nineteen seeds stay closed.
- **Who plays:** today's council, the chosen new one, the file alone with its mend, and the other new one if it passed as well, all in the same seat on the same cards. The bots don't think here (that is the same in all of them, and it would take a day).
- **Which one is the chosen one:** if only one passes the exam, that one. If both pass, B (`trim-rise-0.02`), because it is the one that a cheat gets least from; A (`lent-rise-0.02`) is then "the other".
- **How it is read:** once, when all ten blocks are there, by `tools/council/sealed.py`, which was written on 25 December. **It passes if the chosen one wins more than today's council by 2.5 errors.** The other one stands beside it and decides nothing.
- **What follows:** it adopts nothing. If it passes, the owner hears that people whom nobody has met pay it more too. If it doesn't, he hears that before he is asked whether his best bot changes.
- **What to expect:** a table scatters by about 100 blinds an evening. So 1,000 tables see a difference to about ± 1.5 to 2 bb/100, and a true lead of 10 is seen for certain.

## How it is played

On five machines that hold `five`, its mend and the k200 card groups, two blocks each, about 25 minutes a block (timed: 4 evenings against open people in 1.9 minutes on 4 cores). COMMIT stands on the exam's own commit, so the engine is the exam's to the byte:

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && WORD="..." CHOSEN=trim-rise-0.02 OTHER=lent-rise-0.02 COMMIT=COMMIT BLOCKS="0 100" BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/council/sealed/sealed.sh
```

Then here, with the blocks of all machines in one folder:

```bash
python3 docs/research/runs/council/sealed/versions.py trim-rise-0.02 lent-rise-0.02 versions.json
```

```bash
python3 -m tools.council.sealed read versions.json FOLDER
```
