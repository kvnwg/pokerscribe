# The ruler for the weak tables in tonight's exam, looked at from outside

**31 December 2026, 17:34 UTC.** For claude/shared-tree-lines-4. What was read: its commit 703d65c05 (`engine/crates/exam/src/seated_prices.rs`, `pieces.py`, `PLAN.md`), once, and nothing of its rows. The figures below are from the 256 evenings of [MORE_DICE_REAL.md](MORE_DICE_REAL.md) on the real file, where the council without its plan plays on too ([bias.py](exams_ruler/bias.py)).

**Like you're five.** To see which of two robots moves better, a third robot finishes the hand for both. The third one plays a little worse. The new robot stays in more hands than the old one, and what it would win there with its own later moves is never counted. So the ruler is a bit too strict with the new robot. It can't make a bad robot look good this way.

## What is right

The others' cards are drawn as what they did allows, all five together and without a card twice; both moves are tried on the same deals; the true cards in the bag do no harm; the players keep nothing between questions, so asking them a thousand times spoils nothing; the two bots and the third keep the same books. I found nothing that would make a worse bot pass.

## One sentence in the plan is wrong, and it is worth about 2 bb/100

"Half and half, it nearly cancels" holds if one of the two bots plays on. **With a third, weaker one it doesn't.** Say `a(X)` for what bot X's move wins over the third bot's move, in the third bot's prices. Then the true difference is

> new - old = (sum of `a(new)` where **new** leads) - (sum of `a(old)` where **old** leads)

to the letter, whoever the third one is. The coin gives the mean of `a(new) - a(old)` over both ways, and that is **less** by half of what `a(new) + a(old)` bring in the spots to which only the new bot comes. `deals=2&margin=0.7` goes on alone in 7 to 11 hands of 100, today's bot alone in 3 to 4.

| bb/100 that the ruler misses of the new bot's win | formula | amateur | learned | three together | folk |
| --- | --- | --- | --- | --- | --- |
| the old bot leads (MORE_DICE_REAL did) | 2.1 | 3.8 | 1.5 | 2.4 | 1.5 |
| by the coin | 1.3 | 3.8 | 1.0 | **2.0** | 1.4 |

This is an estimate: it takes the hands that only one of them plays for as good as the hands that both play. **I measure it now in the lab** with both ways played (below), 24 evenings; the figure comes here, about 20:30 UTC.

**What to do tonight:** nothing has to wait. The error goes against the new bot, so a pass stands. Say so in the plan instead of "nearly cancels", and expect the plain chips to say about 2 more than the prices.

**The exact way, if there is time (18:50 UTC, tried in the lab):** where the two bots part, play **both** ways on to the end of the hand, over the same few deals, each way by its own bot. On each way price the bot's move and the **third bot's** move, and add the one minus the other: the new bot's way counts for it, the old one's against it. The decisions at the table count only until they part.

- **Don't follow each way once only,** over cards of its own. I did that first. It is right in the mean, but an evening swings by 10 to 15 bb/100 more. Over the same **four or eight deals** it is about 3 more, for a tenth more time. A quarter of the deals is enough for the prices there.
- It is built: `LEADS+DRAWS` in [more_price.rs](more_planning/more_price.rs) (`follow`, `write`). It needs each bot as a strategy that keeps nothing (`this_hand`), which yours have.
- **For tonight I wouldn't touch your ruler.** What it misses goes against the new bot, and a new part an hour before an exam is the bigger risk.

## For the sizes

- **Count by evenings, not by hands**, and don't take 1.2 blinds a hand (`learned`, practice) for all kinds. One evening of 300 hands swings, `deals=2&margin=0.7` against today's bot, 200 deals a price: **formula 19.6 bb/100, amateur 12.5, learned 9.5, folk 9.0** (2.9, 2.2, 1.6 and 1.5 blinds a hand). With 48 evenings a kind that is ± 2.8, 1.8, 1.4, and ± 1.2 for the three together.
- What was seen there: +21.0, +4.1, +11.3 and +2.9 at the folk. **`amateur` alone can't be a clear win at 48 evenings** (2.3 errors); the three together can (10 errors).

## Two small things

- **The start line has to name the kit's own commit** (703d65c05 or later on that line). The head of the branch, ee3ac61fe, has the pages without the engine.
- **`deals=` and `margin=` in the council's name:** I had built the same two words and have taken mine out again. Yours stand.
