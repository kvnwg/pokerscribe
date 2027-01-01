# Does the attacker who knows our book win more from the next version? Asked before its exam

**Plan and rule, 1 January 2027, 03:40 UTC, before any counted hand.** $0. It adopts nothing and it replaces no part of an exam.

**05:33 UTC, before a hand of it was read:** [FREE.md](FREE.md) lets half the trust go on and nothing over it, so the two bots here are `next` and that one form. If the next version also gets a new way of playing the flop or a book before the flop, he is asked again about the form that goes to the exam.

**07:48 UTC, before a hand of it was played:** a third bot sits beside them on the same cards, `equals`: [EQUALS.md](EQUALS.md)'s whole form (half the trust without the brake on the flop too, he goes on from the flop's end as our file does, and the books choose among our own moves on all three streets). It is the form that the next bot probably has, and a bot that always takes the one move its books like is easier to read, so he is asked now and not a day later. The rule below is the same for it. Whatever else the next bot gets, he is asked again about the whole.

**08:10 UTC, before a hand of it was played:** half the trust without the brake was read in [whole evenings](evenings/README.md#what-came-out-of-the-first-set) and may not take the place of the form with the brake. It goes into no exam, so he isn't asked about it any more: only `next` and `equals` sit on the cards.

**09:40 UTC, before a hand of it was played:** he is asked about the second form of [EQUALS.md](EQUALS.md#the-second-form-the-choice-inside-the-solve), `inside`, in the place of `equals`. It makes its choice inside the solve, takes a seventh of the time and is the likelier one to go on. If `equals` goes on instead, he is asked about it then.

**10:19 UTC, before a hand of it was played:** he is asked about [MORE_TRUST.md](MORE_TRUST.md)'s form, `trust`, in the place of `inside`: three quarters of the trust without the brake, on the flop too. It plays its evenings first, and [KNOWN.md](KNOWN.md) may sink the choice of the books. If `inside` or `equals` goes on after all, he is asked about that one then, on other cards.

**12:59 UTC, no row of his read:** `trust` has a hole that he would find by himself. Where he makes a move that none of our files makes, our leaning expects nobody and plays by lot ([BY_HAND.md](BY_HAND.md), "Two mends"), and he raises where nobody else does. The repair is in the engine. So the jobs that hadn't begun are off the list, the rows of `trust` that are there or still come stay unread, and he is asked about the repaired form that goes to the exam, 100,000 hands on the same cards, as soon as BY_HAND.md is read. The rule stays.

**Like you're five:** Last night's new robot was better nearly everywhere and still failed. There is a bully who knows our playbook by heart, and he may win at most a little more from the new robot than from the old one. He played so few hands that nobody could tell. The next robot trusts its playbooks in another way. So we let him play against it now, five times as long, before we spend a whole night on its exam.

## What happened

The [exam of 31 December](../exam/pieces) was clearly won among strong and among weak players, and fcpa6 refused it: he won +4.50 ± 3.40 bb/100 more, and 5 are allowed with the error. He had 20,000 hands. His rows, opened after the exam was read:

| | He wins more from that form than from today's best bot |
| --- | ---: |
| All | +4.50 ± 3.40 |
| by what happens on the turn | +2.96 ± 1.78 |
| on the river | +1.54 ± 3.00 |

- In half of his sessions of 20 hands (504 of 1,000) the two bots came out alike. A few big pots make the error: with every session capped at the size of the fiftieth largest, the same rows would say ± 1.88.
- [BRAKE.md](BRAKE.md) asks an enemy who knows everything, and only on the river. There the forms without the brake give him **less** than today's bot. **Nobody has asked on the turn.** That is the hole in what we know, and it is what this page is for.

## What is asked

fcpa6 alone among five of our bot, sessions of 20 hands, played and priced exactly as in that exam (`forks --table fcpa6`), **100,000 hands**, all bots on the same cards:

1. today's best bot, `next`;
2. the share of trust without the brake that [FREE.md](FREE.md) lets go on, and with it 0.5 if that is another one.

Each form has the council's two words from that exam (`deals=2`, `margin=0.7`); the council is shut against him, so they change nothing. Program: [attacker.sh](attacker.sh), read once with [attacker_read.py](attacker_read.py). Seeds 1,323,521, practice +36. Tonight's own form isn't among them: whether it gets a second test is the owner's to say.

## The rule

D is what he wins more from a form than from `next`, e one standard error.

- **Goes on** if D is at most +2.4. **The exam then gives him as many hands as a form with exactly this D needs to pass four times in five**, at least 100,000 (D = 1: 130,000; D = 2: 220,000).
- **Out as it is** if D is over +2.4: the exam would rather refuse it than not, and making it longer doesn't help. Then the smaller share goes on if it passes, else the turn is asked apart.
- **A hole** if D less 2 errors is over 5.

The exam asks him again on its own cards, with its own limit. Nothing here counts there.

**What I expect:** about 0 ± 2 for 0.5 and up to +1 for more trust. On the river the know-all says it gets better, on the turn the exam's rows look a little worse, but that form had the brake laid over the plan, which is the very thing that opened the river.

**20:45 UTC on 1 January 2027, before a row of it was read: the form for the exam, `everything`, is asked here with 31 packs of 150 sessions, 93,000 hands.** 34 packs stood on the list (`fcpa6-*`, 102,000 hands, cards 1,323,521, two a machine). Three hadn't begun by then (19, 24 and 27, each behind another one on a machine that had lost time), and the exam would have waited forty minutes for them, so they are off the list. Pack 25 is played on the manager's own machine. The lines of the rule stay. Read with `attacker_read.py FOLDER 93000 without=2700-2849,3450-3599,3900-4049`: the reader takes exactly these sessions as missing and no others.

## What it can't say

- fcpa6 knows our file by heart. He doesn't know whom we lean on or how much. He folds, calls, bets the pot or shoves, and looks one street ahead. A cleverer one is [BRAKE.md](BRAKE.md)'s know-all, and him we can ask on the river alone.
- He isn't told that the bot leans. Nobody in the exam is.
