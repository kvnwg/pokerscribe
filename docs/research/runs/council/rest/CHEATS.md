# What do the cheats make of it? `each=0`, and more deals by street if they get their yes too ($0, lab files; the rule stands here before the first counted hand)

**Status, 1 January 2027, 12:55 UTC: it plays at `each=0`.** No figure has been seen.

**Like you're five:** our robot now makes a bet of another size a little more often, because its four advisers don't each have to be extra careful any more. A cheat who only pretends to play badly lives on just those bets. So the cheats that we know sit down again, with the same cards, at the robot with and without the change.

[EACH.md](EACH.md) got its yes (+1.90 ± 0.51 at the weak kinds, and -1.08 ± 0.57 at the folk). If [STREETS.md](STREETS.md) gets one too, its form and the two together (`all`) sit down here on the same cards, by the same rule.

## Who sits

`both` is the council of our best bot with `deals=2&margin=0.7`, and everything is held against it. Our lab file, four of another lab file with other card groups beside the cheat, evenings of 300 hands, the council without its thinking, as in every cheat page so far. **Every cheat knows which form he sits against and asks that very council.**

| The cheat | Whose program | What is counted | How many |
| --- | --- | --- | ---: |
| **The calm one in costume,** who knows the plans | [the dice page's](../alone/told_cheat/dice/README.md) | What our council's own moves win him | 96 evenings |
| **The striker in costume,** dressed as a double | the same page's | What our council's moves give him, less what the costume costs | 64 evenings (16 in the first plan) |
| **The one who comes back** under a new name after every strike | [latecomers](../latecomers/README.md), section 4 | The same | 96 evenings |
| **The dearest strike:** he has our file, hides for 60 hands, then every hand is a strike | the dice page's | What a strike brings him more than from our plain file, 77 an evening | 96 sessions of 16 deals |
| **fcpa6,** who knows our file and has no history with us | the exam's | Is it one and the same bot to him, to the last digit? | 1,000 deals |

fcpa6 plays without notes, so our door should never open to him, and a word that only counts behind the door can't matter. That is checked, not assumed. If he meets another bot, he has to be played in full, and that is said.

## The rule, read once

1. **First in the answer: what each cheat takes more from the form than from `both`,** on the same cards, with its error. That is what the owner gets beside the win.
2. **Against the bars of the dice page** (5 in the middle, 7.5 for the upper figure): what is more here is added to what the cheat keeps at `both` by the pages so far, the calm one +2.2 (upper +4.3), the striker -2.1 (-1.4), the strikes -1.8 (+6.5), the one who comes back +1.9 (at most +3.6, measured at today's bot). A form **breaks** if a middle is over 5, **holds** if every line is under both bars, and else it is **not decided**.
3. **This adopts nothing** and stops nothing by itself. The owner decides with both figures.
4. **Errors:** each difference should have an error of 2 or less. While it plays only the errors are looked at (`read.py errors`). If one is over 2 when all pieces are there, the calm one, the one who comes back and the strikes get 24 rounds more before anything is read, once.

   **Changed at 15:05 UTC, from the errors alone and before any figure was seen:** the striker in costume strays by 4.0 after 14 evenings, where the dice page had 0.9 after 16, and the rule above gave him nothing more. So he gets 64 evenings, not 16 (about 9 core hours more at the first form). The others stand at 2.4 (calm, 32 evenings), 0.7 (comes back, 32) and 1.5 (strikes, 28 sessions) and keep their numbers.

Reading: `python3 -I cheats/read.py read FOLDER each 24 32` ([read.py](cheats/read.py)). It shows nothing before all pieces are there.

**What is likely beforehand:** the strikes come out "not decided" easily. Their upper figure at `both` stands at +6.5 already, nearly all of it the error of an older page, so one more bb/100 is enough. That says little about the form.

## What it can't say

- **Lab money.** A strike on the lab file isn't worth the same as on the real one, and only one stranger sits here, not `small` or the outside bot. What is more from the form is taken as it is.
- **If the next bot also plans against newcomers sooner** (`later=30`, the seventeen machines' question), the one who comes back starts from +4.3 (at most +7.3) and not from +1.9. Then there is hardly any room left under the upper bar.
- Nobody made a new costume for this form, so a cheat who looks for the best one may take more.
- It says nothing about the folk, where the form loses.

## How it is played

[play.sh](cheats/play.sh), single pieces, each on one core: about 11 core hours for the first form, 6 to 9 for a further one. The programs are this commit's engine with one patch each, for measuring only: [calm.patch](cheats/calm.patch), [back.patch](cheats/back.patch) (the striker, the one who comes back, and the strike), [fcpa6.patch](cheats/fcpa6.patch) (a name may hold the words that are still being tried). **Two of this machine's four cores play it while the evenings of STREETS.md go on with the other two,** so those take longer. Their times a decision stay clean: no more programs run than there are cores.

Cards 1,323,100 (calm), 101 (striker in costume), 102 (comes back), 103 and 104 (strikes: hiding, striking), 105 (fcpa6); practice 1,323,081, never counted.
