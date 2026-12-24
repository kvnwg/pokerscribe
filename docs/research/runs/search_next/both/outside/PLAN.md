# One bot with both, on the outside bot's file

24 December 2026, $0, two free machines. **Written and pushed before the first hand.** Passing here adopts nothing: the exam does.

B is the outside bot's file of 28 GB, played by our own reader. The question is the one of `../PLAN.md`, asked on B: is the council plus search on the river at least as good as the
better of the two alone at every table, and how much of the two gains adds up? If it is, the version for the exam is B with both.

## The players

One seat of six, the same cards, the same five others, 300 hands a session.

| Name | What it is |
| --- | --- |
| `file` | `plcp:B` |
| `council` | The safer council on it: `council:plcp:B&map=1&kinds=GTDR&notes=on&gate=on&pays=0.06&credit=7.5&hedge=0.3&salt=1&asked=12&set=0&home=seat` |
| `river` | Search on the river: `over:streets=river&blind=0.2@plcp:B` |
| `both` | The council's name with `&river=0.2` at its end |

All four draw their moves with the bot's own numbers, so they play the same hand up to the first move that differs. A test holds that
(`engine/crates/search/tests/council_name.rs`): without anybody to ask, `both` plays the same hands as `river`, to the last chip.

**The tables are those of B's river match** (`../../../outside_bot/river/PLAN.md`): `ours`, five of the same lab file; `copies`, five of plain B; and the exam's three weak
kinds, `formula`, `amateur`, `learned`.

## The shortcut

What the river alone adds at each table comes from B's river match, which has 1,600 to 3,200 sessions a table. Here only what is lost or won by putting the
two together is measured:

> both minus council = the river match's "river minus file" + this match's (both minus council) minus (river minus file)

Two matches on different cards, so their errors add up in squares.

## The rule, read once, when both machines are finished

It is code (`read.py`, tests in `app/tests/test_search_next.py`). **"Both together it is" if all of these hold:**

1. At every weak kind: `both` minus `council`, and `both` minus `river`, each above -1 bb/100 with two errors counted.
2. Over the two strong tables, each counting the same: `both` minus `council` above 0 by 2.5 errors.
3. At `ours` alone it is above zero. `copies` are B itself, and a win among copies is never called strength by itself.
4. No illegal move, in either match.

Otherwise the word is "not shown", with the table's name.

- **Points 2 and 3 lean on B's river match.** If search on the river fails there at the strong tables, it will most likely fail here too, and that isn't a second, independent proof.
- `both` against `river` is read from this match alone. It needs no help: the council wins a lot at weak tables.
