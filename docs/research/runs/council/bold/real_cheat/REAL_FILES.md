# A clever stranger against our real bot: how much does he take? (the plan, $0, on free machines)

**Status, 30 December 2026, 08:24 UTC: read once, the answer is in [`REAL_FILES_RESULTS.md`](REAL_FILES_RESULTS.md): the brave council A gives such a cheat 21 bb/100 when it sits alone, today's 6, the careful B nothing. The plan below stands as it was written at 04:26 UTC, before any hand of the real files was dealt.** Asked for by the manager at 03:09 UTC. It adopts nothing and changes no gate. How safe is safe enough is for the owner to say.

**Like you're five.** In our toy room we built a second clever cheat, one who doesn't have our robot's brain and has to guess it from his own. In all he takes less than the one who stole it. But from the *tricks* that our robot plays on weak players he takes just as much, or more. Now we do the same with the real robot and a real stranger's brain, and see with which of three sets of tricks he gets most.

## The question

Two candidates sit in an exam now, A and B (`../../../exam/braver/PLAN.md`). What each gives a cheat was counted with a cheat who has our file (`../../alone/safer/README.md`). **Nobody has it.** So:

1. Does it help us that nobody has our file?
2. With which of the three does a clever stranger win most: today's council, B or A?

## Who plays

- **Ours:** `five`, in its small form, with one of three councils. Its words, without price and credit, which the paper adds:

| | How it plays | On paper: price of a hand, credit, gate |
| --- | --- | --- |
| Today's | the careful way (`today`) | 0.06 for each council that may be there, 7.5, the usual gate |
| **B**, `trim-rise-0.02` | `agree=off&bluffs=off&sizes=agree&pull=1:1:0.03` | 0.19 by the square of that number, 60 shared, climbs by 0.02 a hand |
| **A**, `lent-rise-0.02` | `agree=off&bluffs=agree&pull=1:1:0.03` | the same as B |

- **The cheat:** `second` is his file, trained by itself, with card groups of its own. It makes another move than ours in 11% of its chances before the flop and in 27 to 30% after it. He knows how our council works, its words, prices and private dice, and he works out from the hands that he saw what a council on *his* file would have written down. He plays his best against that. At the table ours sits.
- **Beside weak players he plays `trap-all`.** On the real file it wins 2.3 to 4.1 blinds a hand at these tables, with our plain file in the chair, and the next best way 1.1 to 1.8. Nobody gives that up for a tenth of a blind of ours.
- **The perfect cheat** is dealt already on the same cards (`../rented/`, `../../alone/safer/`), so the machines deal only the realistic one.

## The sizes

| | Hands | Where |
| --- | --- | --- |
| **One of ours alone** with four weak players, three kinds | 300 deals a session from all six seats, for each council and for our plain file. 24 sessions a kind are aimed at, 32 at most | all machines but two |
| The same tables hand by hand: what he wins, what he is booked, how sure we are of him | 16 evenings of 300 hands a kind | the same machines |
| **Five of ours** | 8 sessions of 300 deals with `trap-all` and `trap6`, 16 at most; 16 evenings | two machines |

**One of ours alone comes first,** because that table decides between A and B. Each machine has a list of steps in this order and begins no new one that wouldn't fit into its hour. So the clock says how many sessions there are, never a figure. Nobody reads a row before all machines are done.

**Seeds:** those of the perfect cheat's rows, on purpose: 1,320,361 (the hands of acting weak), 1,320,363 (five of ours), 1,320,368 and 1,320,369 (one alone), 1,320,364 and 1,320,365 (evenings). The try: 1,320,411 to 1,320,414.

## The gate that climbs

With `rise=0.02` a council must be surer by 0.02 for every hand that it has seen of him, so the notes at which it is open are later ones. That is treated in two places:

- **In a strike the gate is the usual one,** as in the perfect cheat's rows. On the lab file it makes hardly a difference: of 40 sessions of acting weak the councils are open at the same moment in 39. Beside weak players the four others stand at 10 to 43 after 100 hands, where the climbing gate asks for 4.94, and the cheat at about 4 after 5 hands, where it asks for 3.04. Each machine writes down these figures for the real file (`.odds`).
- **Over an evening it counts hand by hand:** the evenings hold how sure we are of him before every hand, with notes as A and B keep them, and a strike counts only where the gate, climbing or not, lets it through.

## The reading, written before the first hand (`real.py`)

1. **One of ours alone, for each council:** what he wins a hand in all, what the same cheat wins with our plain file in the chair, and the difference, which is what the council gives him. By kind, and the three kinds counting the same.
2. **An evening of 300 hands, bb/100.** Two sums. *The best plan on paper* (`../safety/paper.py`, as for the perfect cheat's figures): he pays into the account when that is worth it and strikes when he likes, with this council's own price and credit. And *one way of playing all evening*, `trap-all` or its bookkeeper, where the gate and the account decide hand by hand. What acting weak costs is in both.
3. **Then the difference between the councils on the same cards:** B less today's, A less today's, A less B. **"More" or "less" is said only from two errors on.** Otherwise the page says that the rows can't tell them apart, and how far apart they could be.
4. **The realistic one less the perfect one on the same cards,** in all and from the council, for each of the three. That answers question 1.
5. **Five of ours:** the same with the better one of his two attackers.
6. At the end one sentence for the owner, in words a child understands.

Nothing here passes or fails anybody. If a machine is missing, its sessions are missing, and the page says so.

## What may hide something

| Choice | Which way | What is done about it |
| --- | --- | --- |
| One stranger's file | `second` may be luckier or unluckier than others against us | said on the page. The lab has two other files |
| He knows the council's private dice, exact words and the four weak players | in his favour | his figures are on the high side here |
| His notes come from chairs at our table that see our cards | in his favour | the same |
| Beside weak players the price is taken for one of ours from the first hand on | in his favour with A and B, whose price is higher until the weak ones are known | the same |
| `five` plays without its mend for very big raises, with the reading of the perfect cheat's rows | unknown, the same for all three councils | the differences between the councils are the figure to go by |
| `trap-all` and `trap6` only | against him: a better attack may exist | the lab's search found none |
| Notes after `small:1` only, for five of ours | against him: the perfect cheat's worst strikes on the real file came after `gives:6` (`../rented/RESULTS.md`) | the same notes for both cheats and all three councils, so the differences are fair |

## One line for each machine

They need `five` in its small form (`~/bots/five`), `second` in its small form (`~/bots/second`), and 4 cores. The cards of both are looked for in `~/abstraction`, `~/braver-exam/cards` and `~/thinker-exam/cards`, and built if they aren't there (about 20 minutes more). Every file is checked against its sha256.

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=NUMBER/7 BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/council/bold/real_cheat/stranger.sh
```

COMMIT is the one with the headline "THE REAL CHEAT: READY FOR THE REAL FILES" on `claude/bold-safety-1`. The line comes back at once and goes on by itself: a few minutes for the programs, then at most an hour of play. It pushes its rows unread every 15 minutes into `rows/` on the machine's own branch. After a stop, a new container too, the same line goes on where it was. `stranger.sh look` says what it is doing. Keep a background wait open so that the container stays awake. The end is the headline `REAL CHEAT, MACHINE NUMBER OF 7: ALL ITS ROWS ARE THERE`. Never merge such a branch: fetch `rows/` from it.

Any number of machines from 3 on works, in place of 7. The last two play five of ours, so **if only some can start, start the low numbers first.**

**What was tried** (lab files, practice seeds, 6 deals in place of 300, 03:34 to 04:25 UTC): every kind of step, a stop in the middle, a new container that finds its rows on its branch and deals none of them again, a machine without the files (it says so in a headline and stops), and the reading of the packs. Not tried: how long a real step takes. By the lab's times and the first rented job's, two sessions beside weak players take about 8 minutes with all three councils, and four sessions of five of ours about 9 minutes a council.

**Then, to read:**

```bash
python3 real.py gather all rows/machine-*.tar.xz
python3 real.py perfect all FOLDER      # FOLDER: what ../../alone/safer/read.py gather makes from the first rented job and the strikes of A and B
python3 real.py read all
```
