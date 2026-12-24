# The council's page for the exam

24 December 2026. One page for whoever builds and reads the council's exam. The version is frozen in `FROZEN.md`; the numbers behind this page are in `PLAN.md`.
**Whether it sits the exam is the owner's decision.** Nothing here is a launch.

## Who sits it

```
council:FILE?tables=DIR&read=never-all-in+near-all-in&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat
```

`FILE` is best the exam's fixed file, R+. Then all that the council wins or loses against it comes from the council. It needs a session: the notes begin empty at
every new table. The time of a decision needs no limit (99% under 9 ms, slowest seen 42 ms with the machine full).

## What each question can say

| Question | What to expect from the lab | What a pass says | What it doesn't say |
| --- | --- | --- | --- |
| 1. Strong players, strangers among them | +0.4 ± 0.3; it changes 1 or 2 moves in 1,000 | It stays out of the way | That it is a stronger player. A clear win here isn't expected |
| 1, the other seating: one strong file among five councils | Nothing: against a player like us the gate stays shut | The same | |
| 2. Weaker players, a new table every 300 hands | +14 to +18 a kind, +16.4 ± 0.5 on average; +32 at a kind it had never met | It wins more from weak players it has never met, within 300 hands | Anything about players who change on purpose |
| 3. Attackers (LBR6 fcpa6 and wide-T) | -0.3 ± 0.2 for fcpa6 | **Something about our plain file, and nothing about the council** | See below |
| BR6 | It can't run: the council has a memory | | |

**Question 3, in the words the result must use.** The attackers start every hand as strangers. The council's gate then stays shut, and the attacker meets the plain file. *So a
pass here is a pass of the file.*

**What memory adds, and only our own test shows it.** Somebody who has our file and knows the rule limps for five hands, which costs nothing we could see, and then plays against a council
with an open gate. Over a session of 300 hands that is worth **+18.4 ± 4.3 bb/100**; our own line was +5. Acting like a real weak player for ten hands first is worth +6.5 ± 1.8. Two
cures failed. This belongs beside the verdict, whatever the exam says:

> Wins about 3 bb/100 from each weak player. Somebody who has our file and knows this rule can take about as much back. Off when that is possible.

## What it costs

Measured on a free container (4 threads): **12 ms a hand** for each council among strong players, 13 to 16 ms among weak ones. Five sixths of it are the notes on five players after every hand.
At $0.016 to $0.025 a core hour (what the audit and the outside bot's page came to):

| | At the exam's sizes for a new file | Core hours | With fewer sessions | Core hours | Error then, bb/100 |
| --- | --- | --- | --- | --- | --- |
| 1. Strong, four files | 15,000 sessions a file and test (outside bot 9,000) | 106 | 1,500 | 12 | 0.05 |
| 1, the other seating, five councils each | the same | **530** | 500 | 20 | near 0 |
| 2. Weak, three kinds | 18,000 | 115 to 145 | 1,500 | 10 to 12 | 0.35 |
| The seven old tables | 3,000 | 45 to 55 | 500 | 8 | |
| 3. fcpa6, 100,000 deals; wide-T, 22,000 | with the plain file beside it | 1.8 and about 5 | the same | about 7 | |
| **Together** | | **about 820, $13 to $20** | | **about 60, $1 to $1.50** | |

- **I propose the smaller sizes.** A session's result differs from the plain file's by only 5 bb/100 among strong players, because the council hardly ever moves; for a new file it is far more. The
  exam's own aim is an error of 0.22. At the weak kinds the gain is about 40 times the error of 0.35. The sizes have to be in the registration before the launch.
- The other seating is the dear one, and in the lab nothing happens in it. If it is to be read at all, a few hundred sessions show whether the gate stays shut.
- Not measured: wide-T against this version (I take the plain file's time, since the gate stays shut), and the speed of the rented machine's cores.

## Good to know for the reader

- All figures here come from a lab file (16 million rounds). The paid test at full size (`../council_full_size/`) read +22 at its 12 weaker tables and nothing lost among strong players.
- The three weak kinds were used to measure this version, though only on tuning seeds. The council's own models were made from other people and other numbers, but the choice of this version isn't blind to these three any more. **A new kind of weak player
  is the fairer question, and now it has a figure:** at the players of pull request 339, written by a session that knew nothing of the council and opened only after the freeze, it
  wins **+32.3 ± 2.8** (chips: +39.9 ± 5.2), 167 sessions, read once.

## If the safer version sits it instead ("pays first", added 24 December, 17:22 UTC)

Everything above holds for it too, with these changes. The version is frozen in `FROZEN_PAYS.md`, which also has the lines for the exam's settings.

| | Frozen version | Safer version |
| --- | --- | --- |
| The name's end | `...&home=seat` | `...&home=seat&pays=0.06&credit=7.5` |
| 1. Strong players, strangers among them: expected | +0.4 ± 0.3 | +0.3 ± 0.2 |
| 2. Weaker players, a new table every 300 hands: expected | +14 to +18 a kind | +10 to +14 a kind, +12.2 ± 0.6 on average; +30 at the blind kind |
| 3. Attackers | a pass is a pass of the file | the same |
| A faker, only in our own test, five of ours | +18.4 ± 4.3 | **+1.6 ± 1.0** |
| The notes after a hand | 8 to 9 ms a decision among weak players | 12 to 17 ms: it prices every shown hand |
| Core hours at the smaller sizes | about 60 | 85 to 95 (reckoned from the lab's times, not measured on the rented machine) |

**The sentence beside the verdict** is the label in `FROZEN_PAYS.md`. The exam's attackers never fake, so a pass still says nothing about that. Its weak tables are new every 300 hands, so the credit is new there too, as in the lab.
