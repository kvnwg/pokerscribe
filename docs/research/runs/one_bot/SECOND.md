# One bot, second try: the searcher rests where the council knows the players (26 December 2026, $0)

**Answer (26 December, 12:51 UTC): D holds at all three kinds, so D itself may sit the exam** and the quieter forms (`open`, `d-open`, `d2-open`, `late`) needn't be played. Their machines go to D's exam. The table stands at the end of this page.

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
| `d-open` | `both:rest=open:COUNCIL\|FULL&known=0.01` | The same, with D's search (`../anchored/full/README.md`): it never makes a move that the file makes with that hand in fewer than 1 of 100 cases |
| `d2-open` | `both:rest=open:COUNCIL\|FULL&known=0.01&only=raises` | The same, with D2's: that rule for bets and raises alone |
| `late` | `both:rest=late:COUNCIL\|FULL` | As `open`, but only on the turn and the river. On the flop it thinks also where the council is open |
| `d`, `d2` | without `rest=open:` | D and D2 as `full` was in the first try |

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
KIND=amateur ARMS="open d-open d2-open late" FROM=0 TO=41 bash docs/research/runs/one_bot/second.sh
```

The bot's file has to stand at `~/bots/big-tree/strategy.bps`. The same command goes on after a stop, and an arm's sessions are packed when they are all there or the clock says stop. The rows come unread into `second/`: commit that folder. Core hours for all sessions of a kind, worked out from the first try (E): each arm with `open` about 10, `late` about 14, `d` and `d2` about 21. So on two machines with 4 cores an `open` arm takes 1 hour 20 minutes a kind.

| Machine | Command before `bash docs/research/runs/one_bot/second.sh` |
| --- | --- |
| 1, 2 | `KIND=amateur ARMS="open d-open d2-open late"`, `FROM=0 TO=41` and `FROM=41 TO=82` |
| 3, 4 | `KIND=formula ARMS="open d-open d2-open late"`, `FROM=0 TO=48` and `FROM=48 TO=95` |
| 5, 6 | `KIND=learned ARMS="open d-open d2-open late"`, `FROM=0 TO=50` and `FROM=50 TO=100` |

**D without the word** plays since 09:10 UTC on other machines with the manager's helper (`second/helper.sh` on the manager's branch), on the same sessions.

**12:02 UTC, 26 December, before anybody had opened a row of `formula` or `learned`:** three machines play the rest of D's `learned` sessions with the faster search (`../search_speed/README.md`, `live.rs` and `flop.rs` of e607d24be on this test's engine). It gives the same answers: sessions 20 to 23 of `learned` were played by both programs, and every number but the clocks is the same to the last digit. Each machine's commit says from which session on.

Reading, once, all together: `python3 docs/research/runs/one_bot/read_second.py FIRST_DIR SECOND_DIR`, or the manager's `second/read.py`, which takes these files too.

## The answer for D (read once, 26 December 2026, 12:51 UTC)

Every session there (95, 82 and 100 of 300 hands), `odd` 0 at every kind. bb/100, by the forks:

| Kind | D less the council | x - 2.5 e (must be above -2) | D less the first try's `full` | `full` less the council, first try |
| --- | --- | --- | --- | --- |
| `formula` | +0.54 ± 0.49 | -0.69 | -0.68 ± 0.62 | +1.23 ± 0.68 |
| `amateur` | +1.14 ± 0.96 | -1.26 | **+4.61 ± 0.87** | -3.47 ± 1.03 |
| `learned` | **+3.34 ± 0.60** | +1.84 | -0.42 ± 0.69 | +3.76 ± 0.70 |
| mean | **+1.67 ± 0.41** | | | |

- **D holds by the rule at all three kinds: D itself sits the exam.** The river alone without rare moves (`C`) had +0.75 ± 0.08 on the same sessions (`../council_river/README.md`): much surer, and half as much.
- **The loss at the amateurs is gone.** What cost 3.5 there was moves that the file itself hardly ever makes with that hand. Without them search needn't be silent where the council knows the players.
- By street the gain at `learned` lies on the flop (+1.28 ± 0.24) and the turn (+1.43 ± 0.26). No street at any kind is behind.
- Thinking: 2.1 to 2.5 core seconds a hand, most of it with the search as it was before it became faster.

**One slip, put right before this reading:** at 11:09 UTC the manager took `amateur` for complete with 63 sessions and told its figure (+1.59 ± 0.97). The rule asks for every session. The missing ones were played afterwards, all of them, whatever they would say, and the table above has all 82. The figure of the 63 decided nothing.

**The rows:** `second/rows/d/rows.tar.gz`, every session once, three files. They were played on eight machines, a few twice, and those came out the same to the last digit but for the clocks. To print the table again: unpack `rows/` of the first try and `python3 -I docs/research/runs/one_bot/second/read.py --first FIRST_DIR FILES`.
