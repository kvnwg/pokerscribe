# The sealed people, once: do people whom nobody has met pay the new council more?

**Status, 30 December 2026, 04:45 UTC: ready, and nobody has opened them.** They are played after the running exam is read ([`../../exam/braver/PLAN.md`](../../exam/braver/PLAN.md)), only for what passes there, once. $0.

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
