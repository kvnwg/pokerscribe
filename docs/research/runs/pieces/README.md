# The pieces together: one name for the whole next bot

**Status, 31 December 2026: built and tested, off unless named. It adopts nothing, and no counted hand has been played with it.** $0, one container, lab files.

**Like you're five.** Several of us each built one new part for our bot. Every part was tried alone. Here they are screwed onto the same bot, and we check that no part gets in another one's way.

| Piece | Its word | Where it was built |
| --- | --- | --- |
| **In our best bot since 05:12 UTC today** ([`FROZEN_NEXT.md`](../exam/told/FROZEN_NEXT.md)) | | |
| The council tells the thinking what the others hold on the river | `hands=posterior@river:` | [`../council/`](../council) |
| The council plans its own later moves | `&ahead=12:2&trust=10:0.2` | [`../council/rest/PLANNING_BUILD.md`](../council/rest/PLANNING_BUILD.md) |
| The brake rests where the file is lost | `&unless=lost` | [`../stack_sizes/`](../stack_sizes/README.md) |
| **New** | | |
| Two gears: less doubt on the river while nobody still in looks weak, or a small step from the file | `gear=unsure/3/50/WORDS:` | [`../two_gears/`](../two_gears/README.md) on claude/yardstick-2 |
| Thinking with three and more in | `&many=1000/2000` | [`../three_in/`](../three_in) |
| Three more bet sizes on the turn and the river | `&more-turn=...&more-river=...` | [`../exam/thinker/more_sizes/`](../exam/thinker/more_sizes/README.md) |
| A second file is asked, and where it and ours agree on a move, that is played | `&adviser=FILE2?tables=DIR2` and `adviser-...` | `../strong_map/` on claude/mixed-pots-1 |

```
both:gear=unsure/3/50/blind-river=0.05&step=4:hands=posterior@river:council:FILE&patch=MEND&...&ahead=12:2&trust=10:0.2&shared=off|over:streets=flop+turn+river&...&known=0.01&many=1000/2000&more-turn=b0.25+b0.33+b0.75&more-river=b0.25+b0.33+b0.75&adviser=FILE2?tables=DIR2&unless=lost@patched:blueprint:FILE|MEND
```

`gear=` stands first, before `hands=`. The others stand anywhere in the words of `over:`. Any of the seven can be left out.

## Who decides what

They are asked in this order: the council, `many=`, the gear, the thinking with its sizes, the brake `known=`, and the second file last.

| The decision | Who plays it |
| --- | --- |
| before the flop | the council, or the file with its mend; none of the new words |
| anywhere, if the council speaks (it changes the file's move, `ahead=` helps it) | the council's move; nobody else is asked |
| flop or turn that began with three or more | `many=`, in both gears the same, without new sizes and without the second file |
| river that began with three or more | the file |
| flop of two | the thinking, in both gears the same; then the second file |
| turn of two | the thinking with the new sizes, in both gears the same as long as the gear's words speak of the river alone; then the second file |
| river of two, usual gear | the thinking with the new sizes; then the second file |
| river of two, high gear | the high gear's words; then the second file |
| river of two where the council is open but leaves the file's move | the thinking from the hands that the council tells (`hands=`), in the gear that is on; **not** the second file |
| after the flop where the file can't follow the hand (`unless=lost`) | the thinking alone: no brake, no step from the file, **not** the second file |

## Where two of them want the same decision

The first five were written before the first join (05:14 UTC), the others before today's second one. Where the order mattered the plain one was taken.

1. **Gear and new sizes, the turn.** The high gear changes only what its words speak of. Its flop and its turn are the usual gear's, the new bet sizes among them, and the two share those solves. (If its words speak of every street, such as `blind=0.05`, it solves the turn itself, on the same bets.)
2. **Gear and new sizes, the river.** If the high gear holds on to the file (`step=`, `anchor=`): **the file's own bets alone,** without `more-river=`. It is a small step away from what the file does, and for a bet that the file doesn't know there is nothing to step from. If it changes the doubt alone (`blind-river=0.05`): the new sizes as in the usual gear.
3. **A new bet that was made on the turn** is remembered in either gear. The river starts from the hands that really made it, by the solve that it came from.
4. **`many=` and the rest:** with three or more in, its solver plays, in both gears, without new sizes and without the second file. They come from the first street on that begins with two.
5. **The council and the rest:** it speaks first and doesn't know the pieces. When it speaks and what it says, its plans among them, is the same with and without them.
6. **The second file and new sizes.** A bet that neither file knows is **never an agreed move.** Whoever is played as a file takes it for the file's nearest size and folds too often to it, so the play-outs flatter it, as they flatter an all-in. But where the thinking makes such a bet it is played out as a part of the mix that an agreed move must beat. That errs to the careful side: the second file speaks a little less often. After a new bet on the turn, both files read it on the river as any bet they don't know.
7. **The second file and the gears:** it is asked in both, after the gear's own thinking, against the mix of the gear that is on. After an agreed move that the thinking makes in less than 1 of 100, the file plays the rest of the round, as without a gear.
8. **The second file and `hands=`:** where the council tells the hands, nobody is asked, for both files believe that the others play as files do. An open council that leaves the file's move alone on the flop or the turn tells nothing, and there the second file is asked. That has not been measured at weak tables.
9. **The gear and `hands=`:** they hardly ever meet, for one wants a player who doesn't look weak and the other one who does. The council opens at 95% sure, about 2.94 on the scale of the gear, and the gear is high up to 3. In that gap the river starts from the council's hands and the gear's words hold.
10. **`unless=lost` and the step (new, a mend).** After a fourth raise that is called, the file only says "call", with anything. `unless=lost` keeps the brake from holding on to that. The high gear's `step=4` still did: a small step from "call with anything" calls the last 40 blinds with nearly anything, just what the word was made against. Now no step is taken from a lost file, and that river is solved as in the usual gear, on the file's bets.
11. **`unless=lost` and the second file (new, a mend).** There the play-outs would be of players who call everything, and both files would agree on nonsense. Now nobody is asked.
12. **With other stacks than the file's own** 10 and 11 hold without the word, as the brake's rest does.
13. **A shelf of books** takes every word but `adviser=`, which is refused there with a reason: a second file knows one depth, so each book would need its own.

**Which words the gear should have is open.** At 08:35 UTC claude/yardstick-2 wrote that every form that leans on the file (`step=4`, `anchor=4`) lost at the lab's strong tables, and that the doubt alone (`blind-river=0.05`) won nothing there. The engine takes any of them, and none is the bot without a gear.

With `step=4` in the gear, the new sizes on the river and the step never play in the same decision. The high gear has the new sizes on the turn. **What the pieces are worth together nobody has measured:** the gains, each found alone, don't simply add up, and only an exam of the whole bot can say what is left of them.

## What shows it

- **Each piece left out gives the very bot without it,** at the same decisions with the same notes (`the_pieces_together` in `engine/crates/search/tests/yardstick.rs`, on small files of our own, with a council that plans ahead and tells the thinking what the others hold). With too few hands on the notes it is the bot without a gear; by the notes, the one gear or the other; with three and more in, the bot without new sizes and the bot without the second file; with two from the flop on, the bot without `many=`; on a river where the council tells the hands, the bot without the second file. Everywhere else the second file changes a move only to one that is neither an all-in nor a new size. The council spoke at the same decisions and said the same in all seven bots.
- **By its real name:** the name on our best bot's own page, with every one of the 128 choices of the seven words, opens. With all of them it plays 200 hands at a table with two weak players and three strong ones without a fault, and the same 200 again (`engine/crates/exam/tests/whole.rs`, nightly: it needs card groups; run here).
- **Where the file is lost** (points 10 and 11): `where_the_file_is_lost_no_step_is_taken_from_it_and_nobody_is_asked` in `tests/live.rs`. Without `unless=lost` the step and the second file stay just as they were on their own branches.
- **The rule for the river:** `each_gear_is_the_whole_bot_of_that_gear` (`tests/gears.rs`) holds each gear against the bot that has its words in its own name.
- **Beside the programs it was made of,** on the lab's whole bot under the name of our best bot, 4 evenings of 100 hands each, every figure of every decision the same to the last digit (the clock's own columns aside). Each bot was priced against today's best bot in both programs, so that one is the same too:

| What was in the name | Beside whose program | Table | Decisions | Of them priced |
| --- | --- | --- | ---: | ---: |
| today's best bot, beside itself without `hands=` and `ahead=` | main's | two weak, three strong | 646 | 26 |
| the new sizes and `many=` | main's | two weak, three strong | 635 | 131 |
| the second file (without `unless=lost`) | claude/mixed-pots-1's | five strong | 661 | 146 |
| the second file (without `unless=lost`) | claude/mixed-pots-1's | two weak, three strong | 648 | 136 |
| two gears (without `unless=lost`) | claude/yardstick-2's | five strong | 667 | 19 |

- **The table that a person plays at:** its test, that our bots play there as in the exam move for move, passes unchanged.
- **On a shelf of books** each book has its two gears. With every piece but the second file the bot on a shelf of three books plays at 50, 100 and 200 blinds move for move as the bot on each plain file (`the_whole_bots_on_a_shelf`, nightly).
- **All tests** of `council`, `exam`, `play` and `search` pass: 796, none failed (09:11 UTC, 31 December).

**What it was made of:** main at fd0f6d12f; the engine of claude/yardstick-2 as of ca866597b (at 08:04 UTC that branch joined main by itself: the same gear, but it refuses a shelf; where the two meet again, this one holds); `adviser=` as of e1ce9efb2 on claude/mixed-pots-1. What came after on that branch (up to c563f0458, 07:35 UTC) is its kit's way of counting last cards, no part of a bot, and isn't in here.

**The lists of words that an exam refuses:** `NOT_IN_AN_EXAM` and `WEIGHED` stay as they are. Both hold words of the council alone, and none of the four new words is one: `gear=` stands before the council's name, the others in `over:`. So no list keeps the four out of an exam; the settings of an exam have to name them on purpose.

## How long it thinks

The clock runs since 09:15 UTC, with nothing beside it, on this commit; its figures come onto this page next. The one before (05:14 UTC, without the second file): in the middle 0.57 s after the flop, 95 of 100 within 13.8, 99 within 17.5, the slowest 22.4, against 0.16, 1.59, 2.48 and 3.68 for the bot of 30 December. All that is slow is `many=`: a flop of three takes 13 seconds in the middle.
