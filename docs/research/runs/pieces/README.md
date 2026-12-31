# The pieces together: one name for the whole next bot

**Status, 31 December 2026: built and tested, off unless named. It adopts nothing, and no counted hand has been played with it.** $0, one container, lab files.

**Like you're five.** Several of us each built one new part for our bot. Every part was tried alone. Here they are screwed onto the same bot, and we check that no part gets in another one's way.

| Piece | Its word | Where it was built |
| --- | --- | --- |
| Two gears: less doubt while nobody still in looks weak | `gear=unsure/3/50/WORDS:` | [`../two_gears/`](../two_gears/README.md) on claude/yardstick-2 |
| The council tells the thinking what the others hold on the river | `hands=posterior@river:` | [`../council/`](../council) |
| The council plans its own later moves | `&ahead=12:2&trust=10:0.2` | [`../council/rest/PLANNING_BUILD.md`](../council/rest/PLANNING_BUILD.md) |
| Thinking with three and more in | `&many=1000/2000` | [`../three_in/`](../three_in) |
| Three more bet sizes on the turn and the river | `&more-turn=...&more-river=...` | [`../exam/thinker/more_sizes/`](../exam/thinker/more_sizes/README.md) |
| The brake rests where the file is lost | `&unless=lost` | [`../stack_sizes/`](../stack_sizes/README.md) |
| The mend for very big raises | `patched:` | in today's best bot |

```
both:gear=unsure/3/50/blind-river=0.05&step=4:hands=posterior@river:council:FILE&patch=MEND&...&ahead=12:2&trust=10:0.2&shared=off|over:streets=flop+turn+river&...&known=0.01&many=1000/2000&more-turn=b0.25+b0.33+b0.75&more-river=b0.25+b0.33+b0.75&unless=lost@patched:blueprint:FILE|MEND
```

## The rule where two pieces meet (written before the join)

1. **The high gear changes only what its words speak of.** Its flop and its turn are the usual gear's, the new bet sizes among them, and the two share those solves. (If its words speak of every street, such as `blind=0.05`, it solves the turn itself, on the same bets.)
2. **Which bets the high gear's river is solved on.** If it holds on to the file (`step=`, `anchor=`): **the file's own bets alone,** without `more-river=`. It is a small step away from what the file does, and for a bet that the file doesn't know there is nothing to step from. A borrowed chance would be an invention, and both pieces were measured without each other. If it changes the doubt alone (`blind-river=0.05`): the new sizes as in the usual gear.
3. **A new bet that was made on the turn is remembered in either gear.** The river starts from the hands that really made it, by the solve that it came from.
4. **Three or more in:** the solver of `many=`, in both gears, without new sizes. They come from the first street on that begins with two.
5. **The council speaks before the thinking, and doesn't know the pieces.** When it speaks and what it says, its plans among them, is the same with and without them.

So under this rule `step=4` and the new sizes on the river never play in the same hand, as long as the same two are in. The high gear has them on the turn. **What that is worth together nobody has measured:** the gains of the pieces, each found alone, don't simply add up, and only an exam of the whole bot can say what is left of them.

## What shows it

- **Each piece left out gives the very bot without it,** at the same decisions with the same notes (`the_pieces_together` in `engine/crates/search/tests/yardstick.rs`, on a small file of our own, with a council that plans ahead and tells the thinking what the others hold): with too few hands on the notes it is the bot without a gear; by the notes, the one or the other; with three and more in, the bot without new sizes; with two from the flop on, the bot without `many=`; and the council spoke at the same decisions and said the same in all six bots.
- **The rule for the river:** `each_gear_is_the_whole_bot_of_that_gear` (`tests/gears.rs`) holds each gear against the bot that has its words in its own name. With `step=4` or `anchor=4` the high gear bets a quarter of the pot on the turn and never on the river; with the doubt alone on both.
- **Beside the two engines it was made of,** on the lab's whole bot, 2 evenings of 150 hands each: the two gears with `hands=` and `many=` give the figures of claude/yardstick-2's program to the last digit, and the new sizes with `many=`, `hands=` and `ahead=` those of claude/fresh-eyes-1's.
- **Without any of the words** it is today's bot: 460 decisions of the lab's whole bot, 115 of them priced, give the same figures to the last digit as the program before.
- **On a shelf of books** each book has its two gears (new here: the gear and the shelf were built apart). With every piece the bot on a shelf of three books plays at 50, 100 and 200 blinds move for move as the bot on each plain file (`the_whole_bots_on_a_shelf`, nightly: it needs card groups; run here).
- **All tests** of `search`, `exam` and `council` pass (774, 05:14 UTC on 31 December).

**What it was made of:** the engine of claude/yardstick-2 as it stands since 23:48 UTC on 30 December (its commit ca866597b), joined before that branch has said that its kit is ready. If its engine still changes, this is made again.

## How long it thinks

Lab files, 4 threads, one container, today's best bot and the whole new one asked the same 1,408 decisions after the flop, one after the other, with nothing beside them (`engine/crates/search/examples/whole_clock.rs`; 10 sessions of 300 hands with five of a strong lab stranger, seed 1,321,658, thinking from hand 60 on; the lab bot has a mend of its own). In seconds:

| Decisions | How many | Today: middle, 95, 99 of 100, slowest | The new one: the same |
| --- | ---: | --- | --- |
| all after the flop | 1,408 | 0.16, 1.59, 2.48, 3.68 | 0.57, 13.8, 17.5, **22.4** |
| flop of two | 385 | 0.64, 1.90, 2.33, 2.61 | 0.64, 1.90, 2.26, 2.60 |
| turn of two | 301 | 0.83, 2.38, 3.47, 3.68 | 1.26, 2.99, 3.71, 4.12 |
| river of two | 204 and 216 | 0.09, 0.22, 0.45, 0.47 | 0.04, 0.06, 0.06, 0.07 |
| flop of three and more | 154 | the file plays | **12.9, 18.8, 21.7, 22.4** |
| turn of three and more | 49 | the file plays | 6.6, 8.8, 9.0, 9.0 |

(The rows by street leave out what took less than a hundredth of a second: there nobody thought.)

- **All that is slow is `many=`:** a flop of three takes 13 seconds in the middle. Half its rounds were tried on claude/yardstick-2 and are not as good, so it stays at 1,000 and 2,000. In pots of two the new bot is about as quick as today's: the new sizes cost half a second on a turn, and planning ahead doesn't show.
- The gear was high in 1,154 of 1,156 questions, for these five are strong. So the river's row is the small step on the file's own bets. A river in the usual gear with the new sizes takes 0.17 in the middle (the kit's clock, `../exam/thinker/more_sizes/README.md`).
- Speed is reported and is no gate (`docs/research/README.md`, "Decision speed"). The real files are bigger than the lab's, so it will take longer there.
