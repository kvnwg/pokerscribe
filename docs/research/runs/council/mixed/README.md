# Tables where only some players are weak: win the council's part back, safely ($0)

**Status, 29 December 2026, 20:24 UTC: the plan of step 1, before any counted hand.** Seeds 1,320,561 to 1,320,640 (`mixed-pots` in `../../../seeds.json`). Nothing here adopts anything.

**Like you're five.** Our robot has a helper that takes extra chips from weak players. The helper only speaks when *everybody* in the hand is weak and has already lost some chips to pay for a mistake of ours. At a real table a strong player often sits in the same hand, and then the helper says nothing. We want it to speak then too: the weak one pays, and the strong one is treated as a strong one.

## The words used here

- **Host:** somebody still in who is surely unlike our file (95%, by the notes) and whose account covers the hand. **Guest:** anybody else still in.
- **Today** the council is open only if everybody still in is a host. A guest shuts it.
- **The new word** `guests=PAYS:FROM[:WAY]` (`Trial::guests` in `engine/crates/council/src/agent.rs`), off unless asked for: the council may also be open with guests in the hand, as long as one host is in it. Every hand dealt then costs the fullest host's account PAYS more, counted as `pays=` is, and that much plus FROM must be there beyond today's price. WAY is how such a hand is weighed (`agreed` ... as in `bold=`), or as the council's other words say.
- **A guest is our own file** to the council: he holds what our file would hold after his moves, and plays on by it. Until today the engine had no such seat: the four kinds of weak model spoke about everybody still in, so a strong one would have been played as a weak one.

## Step 1: how much is there?

**Files** (`files.sh`, lab, 4 cores, $0). Ours: the tree of today's best file (`five` in `../../shared_tree/trees.txt`), 60 card groups, one hour of the fast trainer, seed 1,320,561. The stranger: the bet sizes of the tree before it (`mwi-s`), 60 other card groups (seed 1,317,628), 35 minutes, seed 1,320,562. (Changed at 21:25 UTC, before any hand: `mwi` itself needs 17 GB in one piece and this container has 15, so the stranger has the form of the same bet sizes in which lines that reach the flop alike share one copy.) No weak seats in either training.

**Tables of `room`** with `--weak N --strong STRANGER`: 300 hands a session, N weak ones and 5 - N copies of the stranger, the weak ones move on by a chair every session. Every changed move is priced by 60 play-outs against the very players at the table, the chips stand beside it. Weak ones: the folk's open people (1,317,859 from session 100,000 on), and formula, amateur, learned and gut (1,316,671 from session 120,000 on). The kind of model that comes from the same workshop as the players is left out, as on the bold council's page. Cards: 1,320,565 to 569, by kind.

**The arms,** the same cards for all of them:

| | Words beside `salt=1&home=seat` |
| --- | --- |
| Today's | `pays=0.06&credit=7.5` |
| The braver one | `pays=0.06&credit=7.5&bold=0.19:1:agreed` |
| V2 | `pays=0.19&credit=5&agree=off&bluffs=agree` |
| **Neither asked**, for each of the three: the council may act whenever one host is still in, and guests are our file. Nothing extra is charged | `&guests=0:0`, for the braver one `&guests=0:1.13:agreed`: a host with a full account gets the braver way there too |

These six play at every kind of table. Four more on today's words only show where it lies (folk and formula, fewer sessions). **None of the arms with a price of 0 may ever be fielded:**

| | Words |
| --- | --- |
| Only the account isn't asked, of players who aren't surely unlike us. The gate is, so a hand can open only by what he does in it | `guests=0:0&company=unpaid` |
| Only the gate isn't asked of them. The account is, and a stranger's starting credit covers him for a while | `guests=0:0&company=unsure` |
| Neither, but a guest is played as a weak model, as the engine did until today | `guests=0:0&company=models` |
| Somebody who knows everybody at the table, the strong ones too: the ceiling | `see=truth&hedge=0` |

**Sizes:** two weak of five, 40 sessions a kind; one weak of five, 40 a kind; the four others 20 a kind and table. If the container is slower than I think, one weak of five gets fewer, and the page says so.

**The stop rule, fixed now.** Read once, when all 200 sessions with two weak ones are there. Each of the five kinds counts the same. For the better one (by this very figure) of today's words and the braver words: "neither asked" less the same council without it, priced, bb/100. **If that isn't 2 or more with two errors taken off, there is too little to win. I say so and end.**

**What is told beside it:** the same at one weak of five, in chips too; where it lies (before the flop with strong ones still to act, before the flop with a strong one who came in, after the flop with a strong one in; by number of players still in); and how the three councils stand against each other at these tables.
