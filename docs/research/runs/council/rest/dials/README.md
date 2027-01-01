# All small dials behind one chair ($0; the rules stand here before the first counted hand)

**Status, 1 January 2027, 01:53 UTC: the tool is built, the lab's proof is running.** Nothing here adopts anything.

**Like you're five:** before our robot dares a move of its own, it tries the moves out in its head on a pile of made-up deals. That takes nearly all its time. Then it looks at the pile and decides: how careful am I, whom do I believe more? So far we made a new pile for every small question. Now we make the pile **once** and ask all the questions of it.

It is A3 of the review of 31 December ([efficiency.md](../../../review_2026_12_31/readers/efficiency.md), parts 4 and 5).

## The tool

[dials.rs](dials.rs). The base bot leads through the evening: `next`'s council with `deals=2&margin=0.7`, the one that sits in the exam of this night. At every decision the play-outs are made once ([fixed/dials.rs](../../../../../../engine/crates/council/src/fixed/dials.rs)), and every form picks its move from them. Each different move is priced once, on 200 deals of its own against the very players at the table, by the ruler that we have ([more_price.rs](../more_planning/more_price.rs); the folk in the mood of their evening, [MOODS.md](../more_planning/MOODS.md)). `gut` can sit at it now too: who can't say their chances are asked what they would do with each hand.

| Dial | What a form shares with the base bot |
| --- | --- |
| `margin`, `hedge`, the say of a kind | Everything. They only change what is made of the pile |
| `door`, `fits` (the lock), `rise` | The pile. Each keeps notes and accounts of its own, as its door is open in other hands |

No bot plays by this code: it is two files that nobody else calls.

**What isn't the same as if the form sat there alone:**

1. **The plan inside the pile.** When a move is played out, the council is asked again at our later decisions, and there it is as careful as the base bot, not as the form. The lab says below what that is worth.
2. The form is asked at the base bot's decisions, with its notes, and the council without its plan plays on. So what a braver form wins by its own later moves is missing: an estimated 2 of a win of 12 ([THE_EXAMS_RULER.md](../THE_EXAMS_RULER.md)).

## The lab's proof, and its rule

The lab file is this machine's own (small, not `five`). Evenings of 300 hands, 200 deals a price. The same form also sits there **by itself**, with a pile of its own (`own:`), so the two can be held against each other at the very same decisions.

1. **The base bot under another name comes out at exactly 0,** at every decision of all evenings (`own:` without a word).
2. **Without the plan each form does to the letter what it does by itself:** not one decision otherwise, for `margin`, `hedge` and the doors. For the say of a kind a test in the engine holds it.
3. **The figure we know:** `next` leads as in [MORE_DICE.md](../MORE_DICE.md), and `margin=0.7` has to come out within 2 errors of the **+6.4 ± 0.8** that the lab has for it, the errors of both pages together, in the mean of the three weak kinds. 12 evenings a kind (players 1,316,671, tables 300 to 311, cards 1,323,261 to 263).
4. **And the shared figure less the form's own** at the same decisions has to be within 2 errors of 0: there, and for the form farthest away, `margin=0.35`, where the base bot of this page leads (12 evenings at each of the five tables, numbers 400 to 411).

If one of the four fails: stop, and say why. On the real file the kit's reader asks line 3 again: `margin=1` has to come out within 2 errors of **-4.8 ± 0.5**, what [MORE_DICE_REAL.md](../MORE_DICE_REAL.md) has for it with twice the deals.
