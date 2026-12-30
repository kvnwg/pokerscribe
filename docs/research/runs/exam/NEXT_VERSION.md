# What goes into our next whole bot, and what it still waits for

**Like you're five.** We found several small things that make our robot better. Trying each one in a big exam of its own would take a night each. So they wait on this list until enough of them are ready. Then they all sit one big exam together.

**Why one exam:** each exam of a bot that thinks costs 18 free machines about 5 hours. A part gets on the list only with a test of its own that it passed. The exam then asks whether all of them together are really better and whether nothing breaks. **Nothing here is in our best bot today**, and nobody switches it without the owner's yes.

**Status (30 December 2026, 10:55 UTC):** the careful council, B, passed its exam and all three last checks, and **it is in our best bot since 10:54 UTC** (the owner's "Switch to careful"; [`braver/FROZEN_BRAVER.md`](braver/FROZEN_BRAVER.md)). So the next exam is held against B, and no longer against `pays=0.06&credit=7.5`.

**New at 12:25 UTC: the form for the exam is `trim-rise-0.04-told`,** the careful council told that it sits alone, with a steeper line and without files to carry, because no set of small files passed, by a hair ([`../council/carried_files/README.md`](../council/carried_files/README.md)). Among strong strangers it holds (-0.05 ± 0.17, the real file, 1,360 sessions). With it go the council's guess on the river and `unless=lost`, which both passed today ([`../small_parts/README.md`](../small_parts/README.md)). It waits for what a cheat takes from it (about 13:45 UTC) and for the mended draws (about 14:00 UTC): if they win, they go into the same exam.

**As it stood at 10:55 UTC.** The next exam's first part is found: the careful council, told that it sits alone, with a third answer in its notes and its rising gate, wins 10.9 ± 0.8 bb/100 more than today's best bot at the real mixed tables, where most real tables are, and loses nothing that shows among five strong ones (-0.17 ± 0.10). Its name in the pages is `trim-third-rise-0.02-told`. It waits for two things: files to carry that no exam judges with (six free machines train them today), and what a cheat takes from it.

## The parts

| Part | In the bot's name | What it is worth | Its own test | State |
| --- | --- | --- | --- | --- |
| **The careful council** | `COUNCIL` in `app/play/bots.py`; its words are `trim-rise-0.02` in [`../council/alone/forms.txt`](../council/alone/forms.txt) | +21.7 ± 0.8 bb/100 from three kinds of weak players, +10.1 ± 2.1 from copies of real people nobody had met, level among strong ones | [`braver/RESULTS.md`](braver/RESULTS.md), [`braver/PICK.md`](braver/PICK.md) | **Passed**, 07:24 and 09:40 UTC. The owner's word is asked for |
| **Told that it sits alone** | `shared=off` | Together with the next line: **+10.9 ± 0.8** over today's bot at mixed tables, +8.4 ± 1.1 with two weak ones of five, +13.3 ± 1.3 with three, at all five kinds. Untold the careful council isn't ahead of today's bot there (-1.5 ± 0.65 with two weak ones, -0.4 ± 1.0 with three) | [`../council/alone/SITS_ALONE.md`](../council/alone/SITS_ALONE.md), parts 6 and 7, real files | **Ready**, together with the next line. Never at a table with a second bot of ours |
| **A third answer in the notes, "strong, but not one of us"** | `stranger=FILE@CARDS`, once for each file | It takes the loss away that the word had among strong strangers: -0.17 ± 0.10 | [`../council/strong_stranger/README.md`](../council/strong_stranger/README.md) | **Out of this exam.** No set of files that the bot may carry passed: 0.51 times as often open against strangers where 0.50 was allowed, 2.3 points less against weak ones where 2 were ([`../council/carried_files/README.md`](../council/carried_files/README.md)) |
| **The council's guess of the others' cards, on the river** | `both:hands=posterior@river:...` | +0.24 ± 0.03 at five weak kinds, level among strangers | [`../council_guess/README.md`](../council_guess/README.md), and a cheat gets nothing more from it | **Ready.** With the careful council +0.13 ± 0.04, and nothing lost among strangers ([`../small_parts/README.md`](../small_parts/README.md)) |
| **The last 40 blinds** | `unless=lost` | Nothing among our own files; it closes a hole for somebody who raises to 60 on purpose | [`../stack_sizes/README.md`](../stack_sizes/README.md), "The same fault at exactly 100 blinds" | **Ready.** On the real file he who raises to 60 wins 5.75 ± 2.16 less, 3.65 ± 0.51 without one session; 11 of 32,228 usual decisions change ([`../small_parts/README.md`](../small_parts/README.md)) |
| **An empty chair** | on by itself wherever fewer sit there than the file was made for: a folding doll on each empty chair | With five, four or three players our bot called everything; laid out so it plays the six-player hand it knows | [`../empty_chair/README.md`](../empty_chair/README.md) | **In the project** since 30 December. What is left of the loss is about half a big blind in a hundred hands with three players and with five, so nothing more is needed |
| **Two players** | a file of its own on the shelf | The same fault, heads-up | [`../two_players/`](../two_players/) | It trains on a free machine since 09:37 UTC, about six hours |
| **50 and 200 blinds** | `shelf:LIST`, a file for each depth and number of players with one set of notes | 3.6 ± 0.8 at 50 blinds among strangers and 5.8 ± 2.3 at 200, with the thinking on | [`../stack_sizes/README.md`](../stack_sizes/README.md) | **The shelf is built** and proved to change nothing by itself. A free book for 50 blinds is +3.79 ± 0.17 ahead among strangers there without the thinking; GO or NO about 17:00 UTC |
| **Real draws** | `draws=real` | The council's models stop calling one card beside two of its suit a strong draw | [`../brainstorm/README.md`](../brainstorm/README.md) | Being played against today's council on seven free machines |
| **Three or more players still in the hand** | thinking after the flop there too | Not known; it is what Pluribus does and ours doesn't | [`../three_in/README.md`](../three_in/README.md) | The size is being counted |
| **The house's cut** | a file that practised with it, and the thinking and the council told | Not known; every real table has it | [`../house_cut/README.md`](../house_cut/README.md) | The size is being counted |

## What that exam has to ask that no exam of ours has asked

1. **Mixed tables:** two and three weak players beside strong ones. The council's new word lives there. The kit is ready ([`told/`](told/)): 18 free machines, 4 to 6 hours.
2. **Fewer than six players, and other stacks:** the doll and the shelf stand. Until an exam has such tables, its page says that they aren't tested by it.
3. **One strong stranger who isn't ours, a whole evening,** once the notes have their third answer.
4. **Somebody who fakes weakness:** his figures stand on paper and on the real file ([`../council/alone/safer/README.md`](../council/alone/safer/README.md)). How much he may take is the owner's to say.

5. **Strangers whose files the bot doesn't carry.** With its third answer the bot may hold other strong files. Our exams' strangers are `second`, `small` and the outside bot's. A bot that carries one of them knows its examiner. So the exam's kit refuses to start if a file that a candidate carries sits at a counted table, and the bot carries files that no exam judges with.
6. **Shares by what is missing, not by the clock.** On 30 December strong tables ran twice as fast and wide-T four times as slowly as reckoned, so five machines stood still while one had four hours left. `braver/deal.sh` deals the rest from one list; the next kit does it by itself.

## What is out, and doesn't come back without a new reason

Moves chosen by their price in the old frame, a cap on what one hand may say, no question to strong players still in the hand, a lock beside a strong player at mixed tables, `free` at 50 blinds, the rule for rare moves resting after a strange bet, calling big raises less often by a simple rule, leaning on any street. Each has its page; [`../../experiments.md`](../../experiments.md) has the figures.
