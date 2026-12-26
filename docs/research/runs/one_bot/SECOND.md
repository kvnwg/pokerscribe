# One bot, second try: the searcher rests where the council knows the players (26 December 2026, $0)

## In plain words

Our helper council knows weak players. The searcher believes that everybody plays like us. In the first try the searcher also played when the council had looked at a weak player and said "just play the file's move here". So somebody who doesn't know the player overruled somebody who does. Among the amateurs that cost 3.5 a hundred (`RESULTS.md`). Now the searcher is quiet when the council knows the players. Is the bot then nowhere behind? This page fixes the question before a new figure is seen.

## Why it may help: the first try's hands, split afterwards

`both` minus the council, bb/100 of all hands. Looked at after the result, so it is a reason to try and no proof.

| Hands in which search thought, and the council | `formula` | `amateur` | `learned` |
| --- | --- | --- | --- |
| would have changed nothing with any hand | +1.27 ± 0.31 | -0.21 ± 0.29 | +2.38 ± 0.30 |
| would have changed something with some hand | +0.21 ± 0.58 | **-3.12 ± 0.98** | +1.14 ± 0.53 |

## The arms

| Word | Name | What it does |
| --- | --- | --- |
| `open` | `both:rest=open:COUNCIL\|FULL` | The searcher is asked only where the council is shut: somebody still in hasn't paid, the hand doesn't count, or the gate finds the player too much like us. Where the council is open its word stands, also when that is the file's move |
| `late` | `both:rest=late:COUNCIL\|FULL` | The same, but only on the turn and the river |
| `d2` | `both:COUNCIL\|FULL&known=0.01&only=raises` | The first bot with D2's search (`../anchored/full/README.md`): it never bets or raises where the file does so with that hand in fewer than 1 of 100 cases |
| `d2-open` | `both:rest=open:COUNCIL\|FULL&known=0.01&only=raises` | Both |

Without the word nothing changes. Tests (`search/tests/both.rs`, 8 of 8 pass): a council that is never open leaves the searcher move for move, one that is always open leaves the council move for move, at the table and read as a strategy. Among strong players the council is hardly ever open, so the deciding test's yes for search stays what it is.

## The rule, written before any new figure

The sessions, cards and people are the first try's (`rows.sh`: seeds 1,319,481 to 1,319,483), so every row is paired with the council's and the first bot's. x is the arm minus the council by the forks, e its error over the sessions. Checks first: `odd` 0, no session missing.

An arm **may sit the exam** only if at each of the three kinds

1. x - 2.5 e is above -2, and
2. x is above -1.

Beside it, deciding nothing: the arm minus the first bot, streets, thinking.

**What this can't promise.** The cure was thought of after seeing these same sessions. So its figure here may look a little better than it is. The exam has cards and people of its own, and only that counts.

## Start

```text
KIND=amateur ARMS="open late" FROM=0 TO=41 bash docs/research/runs/one_bot/second.sh
```

The bot's file has to stand at `~/bots/big-tree/strategy.bps`. The same command goes on after a stop. The rows come unread into `second/`: commit that folder. Core hours for all sessions of a kind, worked out from the first try (E): `open` about 10, `late` about 14, `d2` about 21, `d2-open` about 10. So on two machines with 4 cores `open` takes 1 hour 20 minutes a kind.

| Machine | Command before `bash docs/research/runs/one_bot/second.sh` |
| --- | --- |
| 1 | `KIND=amateur ARMS="open d2-open late" FROM=0 TO=41` |
| 2 | `KIND=amateur ARMS="open d2-open late" FROM=41 TO=82` |
| 3 | `KIND=formula ARMS="open d2-open late" FROM=0 TO=48` |
| 4 | `KIND=formula ARMS="open d2-open late" FROM=48 TO=95` |
| 5 | `KIND=learned ARMS="open d2-open late" FROM=0 TO=50` |
| 6 | `KIND=learned ARMS="open d2-open late" FROM=50 TO=100` |
| 7 | `KIND=amateur ARMS="late d2" FROM=0 TO=82` |

Reading, once, all together: `python3 docs/research/runs/one_bot/read_second.py FIRST_DIR SECOND_DIR`.
