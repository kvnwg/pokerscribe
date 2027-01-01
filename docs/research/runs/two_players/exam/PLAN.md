# The two-player exam: is our best bot better with the two-player book on its shelf?

## Like you're five

Our best bot learned poker with six people at the table. When only two are left, it is lost at the start of every hand: it pays whatever the other one asks, with any cards. We wrote it a second book, only for two. Now both bots sit
down in the same chair, with the same cards, against the same people: the bot as it is, and the bot with the second book on its shelf. We count who wins more.

**Status: read on 1 January 2027, not passed: [`RESULTS.md`](RESULTS.md).** The plan stands since 31 December 2026, and no counted hand was played before it was pushed. Everything is offline and costs $0. **Nothing here puts the book into the bot: that needs the owner's yes.**

## 1. What today's bot really does with two players

**It lays no folding doll there.** The order for this exam said so, but the dolls work with three, four and five players only ([`../../empty_chair/README.md`](../../empty_chair/README.md)): with two, the button pays the small blind and speaks last after
the flop, and nobody sits like that at a table of six. So its six-player file is lost from the first card.

**After the flop it does play poker again.** My older page says that it calls everything. That was true until 31 December. Since then the thinking has the word `unless=lost`: where the file is lost, the thinking may play any move. Asked today, single hands
(the engine of main, `results/hands.txt`):

| Two players, 100 blinds | Today's bot | With the two-player book |
| --- | --- | --- |
| Seven-deuce on the button, first to act | calls, always | folds, always |
| Aces on the button | calls, always | raises to 2 to 6 (90%) |
| Seven-deuce, the other one is all in for 100 blinds | **calls, always** | folds, always |
| Aces against a raise to 2.5 | calls, always | raises again, always |
| Seven-deuce on K-9-4 against a bet | folds | folds |
| Three nines on K-9-4 against a bet | raises, always | calls (43%) or raises |

**So the question isn't as easy as the order expected.** The practice (section 5) says: among strong ones today's bot is far behind, but at weak tables it isn't bad at all, because weak people seldom punish a call and its council plays there too. And it isn't clear
which parts of the bot belong over the book at a table for two. That is asked here as well (section 4, "The council's own question").

## 2. Which parts work with the two-player book

The bot is `next`, word for word [`../../exam/told/FROZEN_NEXT.md`](../../exam/told/FROZEN_NEXT.md) (the program reads the page, nobody types it).

| Part | At a table for two | |
| --- | --- | --- |
| The shelf | works | The book says itself that it is for two players and 100 blinds, so a table for two asks it. Tables of three to six ask `five` as before |
| How a bet and a card are read (`read=`, `map=`) | works | The same words for both books |
| The mend for very big raises | **silent** | It belongs to `five`, at six chairs. The two-player book has none. Its own menu goes up to six times the raise before; a bet between that and all in is read as one of the two. Nobody has looked for a hole there |
| The notes, "is he one of us?" | works | They compare a player with the book of the hand, so with the two-player book here |
| The four kinds of models (`GTDR`) | work, but learned at six chairs | They look at cards, prices, bets and the distance to the button. What they are worth at two chairs is this exam's second question |
| Accounts, doors, locks (`pays`, `credit`, `door`, `fits`, `shout`, `trust`) | work | They count hands and blinds. The limits were set at tables of six |
| Planning ahead (`ahead`) | works | It plays hands out with the models and the hand's own book |
| The guess of the other one's cards on the river (`hands=posterior@river`) | works | Each book's own thinker is told |
| The thinking on every street | **doesn't work** | One move took two minutes over this book: its tree is far too wide for the flop. The river alone works (0.13 seconds) and was worth +7.31 ± 0.60 ([`../README.md`](../README.md), question g) |
| `unless=lost` | **not over this book** | It needs the thinking on the flop. Where a hand leaves the book's tree, the book checks or calls and the river's thinking may only do the same |

**What had to be built, all of it off unless named:**

1. **Thinking words for one book** (`engine/crates/search/src/shelf.rs`). A line of the shelf's list may begin with `over:WORDS@`: then whoever thinks over the shelf uses these words for this book. A list without it opens as before. Tested by name on small
   files: with own words it plays and learns as the bot on the plain file with those words, and the book beside it as before (`a_shelf_by_its_name`).
2. **A table for two with a strong agent for Python agents** (`exam_play(..., chairs=2)`, "strong:NAME"), so that B0 can sit there for whole evenings. Tested in `tools/exam/tests/test_b0.py`.
3. **The attacker takes any bot by its name** (`engine/crates/search/examples/heads_up_attack.rs`).

## 3. Who sits

| | |
| --- | --- |
| **`today`** | `next` as it is |
| **`whole`** | `next` on a shelf with two books: `five` with its mend, and the two-player book (sha256 `6c6c15c6...`, 74 million rounds) with the words `streets=river&blind=0.2&known=0.01&menu=six-lean`. Everything else is the same: council, notes, planning, the guess on the river |
| **`careful`** | The same with the council silent at a table for two. That is the book with its river thinking, and so it is seated under that name. In the bot it would need one more small word |

All sit in the same chair with the same cards and the same people, 100 blinds, whole evenings of 300 hands. The button changes with every hand.

**The strong ones.** `small` and `five` with dolls can't sit here: they are six-player files and as lost as our own. So two-player files take their place:

| | |
| --- | --- |
| **`stranger`** | New, trained for this exam (seed 1,322,361, 30 million rounds): **other bet sizes and other card groups** (`k200-second`), so it sorts its hands differently. It thinks on the river too. The only real stranger that this machine can make |
| **`small`** | `five`'s own menu with two players (20 million rounds, the small book of [`../README.md`](../README.md)). Another tree, the same card groups: our own kin |
| **`b0`** | B0, our old rule bot, frozen. No file at all |

**The weak ones:** `formula`, `amateur` and `learned`, the exam's three kinds, a new person every 300 hands. They were made for tables of six and play for two as they would play there with everybody else gone. Real people play more hands with two. So this says "weak in our three
ways", not "real people at a table for two".

**The attacker** is the two-player one of November (`crates/lbr`), who knows every chance of the bot in front of him. He bets the pot or all in (`fcpa14`). He meets both bots as somebody whom they don't know, and there the council is shut: so `whole` and `careful` are one and the same bot to him (tried on 3,000 practice hands: every deal came out the same).

## 4. The rule, written before the first counted hand

"Clearly" is 2.5 standard errors. An evening is the unit: a bot less another one in the same chair with the same cards. Two tests with fresh cards and fresh people. Every kind counts the same. One look, when every piece is there.

**A form passes if all three hold:**

1. **It wins clearly over `today`** against the three strong ones together or against the three weak ones together, in test 1 and again in test 2.
2. **It isn't more than 2 bb/100 behind `today` against any of the six,** error included (1.96 errors, both tests).
3. **The attacker takes no more from it than from `today`:** the difference with its error (1.96) isn't above 0.

**The council's own question** (`whole` less `careful`): the council stays at a table for two if it wins clearly at the weak ones in both tests, and isn't more than 2 bb/100 behind among the strong ones together, error included.

**Strong ones that are kin.** `small` shares the book's card groups. A win over it alone is never called strength: the results page also gives the figure of `stranger` and `b0` without it.

**What is proposed to the owner:** `whole` if it passes and the council stays; `careful` if it passes and the council doesn't stay; nothing if neither passes. (If only `whole` passes, `whole`.) The program that reads was tried on made-up evenings with known answers, seven cases (`check.py`).

## 5. How much, and how long

Evenings of 300 hands, each test. The new forms are fast, today's bot is slow (it thinks on every street), so it plays fewer of the same evenings:

| Table | `whole` and `careful` | `today` |
| --- | ---: | ---: |
| `formula`, `amateur`, `learned` | 40 each | 32 each |
| `stranger`, `small` | 40 each | 10 each |
| `b0` | 32 | 10 |
| The attacker, single hands | 60,000 (`careful`) | 1,500 |

**The practice** (practice cards, never counted; bb/100, the error behind it). It set the sizes, and it is no result:

| | `today` | `whole` | `careful` | `whole` less `careful` |
| --- | ---: | ---: | ---: | ---: |
| `formula`, 16 evenings; `today` 4 | +46 ± 17 | +77 ± 6 | +51 ± 8 | +26 ± 9 |
| `amateur`, 16 | not tried | +54 ± 13 | +40 ± 13 | +14 ± 8 |
| `learned`, 16 | not tried | +86 ± 15 | +50 ± 9 | +36 ± 14 |
| `small`, 4 | -65 ± 66 | the same as `careful` | +46 ± 35 | 0 |
| `b0`, 6 | not tried | +42 ± 26 | +31 ± 14 | +11 ± 13 |

No bot made an illegal move. Estimated from this: against a weak kind the difference to today's bot will be known to 8 or 9 bb/100, both tests together. So a form that is really 15 better there has only an even chance to show that it isn't behind, and one that is 30 better shows it nearly always. **That is the
exam's narrow place:** a miss there may be bad luck, and then the page says so and gives the figures, but the rule stays. Among strong ones the error is about 14 a kind, and the practice difference was over 100.

**Hours, estimated from the practice's speed on this machine (4 cores), playing alone.** An evening hardly gets faster with more cores, so four pieces play side by side, one core each (tried: the same evening gives the same figure on one core and on four). An evening of today's bot
takes one core 12 to 19 minutes, so its 252 evenings take 16.5 hours; the new forms at weak tables 2.5; among strong ones 1; B0 1.5; the attacker 2 (five minutes of each run are his warm-up). **About 23 hours.** `today` against the weak kinds is 12.5 of them and needs only `five` and its
mend, so another free machine could take a part (`duel.py` plays only pieces that aren't there yet). The rows go to the branch every 40 minutes, packed and unread, so a lost machine loses little.

**Decision speed** (reported, never a gate): the practice's evenings took today's bot about 3 core seconds a hand, `whole` 0.6 to 0.8 at weak tables, `careful` far less. The results page gives the counted figures.

## 6. What this exam doesn't say

- **Somebody who pretends to be weak and then strikes.** At six chairs that was tried for days ([`../../exam/told/`](../../exam/told/)). At two chairs nobody has tried it, and there every hand is against the same one. **What it may cost isn't known.** If the owner wants the council there, this is the next thing to test.
- **Other stacks than 100 blinds,** and a table that shrinks from six to two in one evening with one set of notes. That the shelf changes nothing at three and six chairs was compared move for move ([`../README.md`](../README.md), section 8), for the bot before this one.
- **Odd bet sizes from the attacker.** With 56 sizes he took 175 from the book without the thinking. Over today's bot, which thinks on every street, he would need days here (estimated), so there would be nothing to hold his take against.
- **Real people.** See above.
- **The outside bot** and the six-player strangers don't know a table for two.

## 7. Seeds

1,322,361 to 1,322,400 (`two-player-exam` in [`../../../seeds.json`](../../../seeds.json)): 361 the stranger's training; 362 to 373 the cards by table, test 1 and test 2, in the order of `settings.json`; 374 and 375 the attacker's deals; 391 to 400 practice, never counted; the rest held. People: the judging
people 1,316,742 (test 1) and 1,316,743 (test 2), the next free ones. The practice met the tuning people of 1,316,700.
