# An empty chair: our bot at tables with five, four or three players (from 30 December 2026, $0)

## Like you're five

Our bot learned poker at a table with six chairs, and somebody sat in each. At a real table a chair is often empty. We asked our bot to play there. It didn't cry and it didn't stop. It just forgot everything it knows: it pays every bet with any cards and never says a number itself. So we lay a doll on the empty chair that throws its cards away at once. Then the table looks like the one our bot knows, and it can play again.

**Status (30 December 2026): step 1 is done. With fewer than six players our best bot calls every bet with every hand. It says nothing about it. Step 2, the mend, is being built.**

## What happens today (step 1)

Asked: `five`, `five` with its mend for big raises, the thinking over both, the council, and all of it together as our best bot (`programs/bots.sh`). Everybody has 100 big blinds. The engine is that of commit 59cdec6f4, nothing changed.

**With six players all of them play as they should. With five, four, three and two every one of them reads the table wrongly, without an error, and plays "check, or else call" with every hand** (`programs/hands.txt`, the answers in `results/today-hands.txt`):

| We hold | Six players | Five, four, three or two |
| --- | --- | --- |
| Aces, first to act | Raise to 2.5 (87%) or call | **Call, always** |
| Seven-deuce, first to act | Fold | **Call, always** |
| Seven-deuce in the big blind, the button shoves 100 blinds | Fold | **Call, always** |
| Aces in the big blind against a raise to 2.5 | Raise again, always | **Call, always** |
| Three nines on K-9-4, facing a bet | Call or raise | **Call, always** |
| Nothing at all on K-9-4, facing a bet | Fold | **Call, always** |
| Ace-five against a raise to 20 | Fold (89%), with the mend | **Call, always** |

**Whole sessions among weak players** (`formula`, practice players of 1,316,671, cards 1,320,911; `results/today-sessions.txt`). No session stopped, and no move was against the rules, so no program would have noticed:

| Players | The file folds / raises | It wins, bb/100 | The council folds / raises | It wins, bb/100 |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 53% / 17% | +13 | 53% / 20% | +39 |
| 5 | 0% / 0% | **-331** | 2% / 5% | **-158** |
| 4 | 0% / 0% | **-264** | 2% / 5% | **-88** |
| 3 | 0% / 0% | **-160** | 1% / 6% | **-25** |
| 2 | 0% / 0% | **-57** | 1% / 11% | **0** |

6,000 hands a cell for the file, 1,500 for the council at four players and fewer. That is far too few for a fair figure (10 to 40 bb/100 of luck either way), and enough for this one. The council does a little better because it makes some moves of its own once it knows the others.

**Why.** One line decides it all: the file follows a hand only if as many players sit there as it practised with (`blueprint/src/table_play.rs`, `place`). Otherwise it is lost from the first card, and a lost file checks or calls. Everybody else leans on it:

- **The mend** answers at exactly six seats, so it leaves the hand to the lost file.
- **The thinking** works with any number of players and does the sums right. But our best bot plays with `known=0.01`: no move that the file makes less than once in a hundred times. A lost file never folds and never raises, so every fold and every raise is thrown away. It is the fault that `../stack_sizes/README.md` found for deep stacks, in another place.
- **The council** opens after some hands and then makes moves of its own. Where it is shut, or wants the file's move, it calls too.

**At two players the bot does the same: it calls everything.** Heads-up is another game (the button posts the small blind, acts first before the flop and last after it), and nothing of ours at 100 blinds knows it. **Our heads-up file of Phase 6 can't take over at 100 blinds.** It practised with 200 blinds and believes in 200 whatever lies on the table, which is the very mistake that `../stack_sizes/README.md` measures at 3 to 6 bb/100. At 200 blinds each it could sit in. For 100 a heads-up file has to be trained. That is a small tree, and a first one costs $0 on a machine like this.
