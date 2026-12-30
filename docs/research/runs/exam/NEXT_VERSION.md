# What goes into our next whole bot, and what it still waits for

**Like you're five.** We found several small things that make our robot better. Trying each one in a big exam of its own would take a night each. So they wait on this list until enough of them are ready. Then they all sit one big exam together.

**Why one exam:** each exam of a bot that thinks costs 18 free machines about 5 hours. A part gets on the list only with a test of its own that it passed. The exam then asks whether all of them together are really better and whether nothing breaks. **Nothing here is in our best bot today**, and nobody switches it without the owner's yes.

**Status (30 December 2026, 06:20 UTC):** the exam that is running ([`braver/`](braver/)) doesn't hold any of these. The next one starts when the first part below is ready.

## The parts

| Part | In the bot's name | What it is worth | Its own test | State |
| --- | --- | --- | --- | --- |
| **The braver council** | `COUNCIL` in `app/play/bots.py` | +31 (brave) or +22 bb/100 (careful) from three kinds of weak players | The exam that is running | Read this morning; the owner chooses |
| **Told that it sits alone** | `shared=off` | About +10 with two weak ones of five, in the lab | [`../council/alone/SITS_ALONE.md`](../council/alone/SITS_ALONE.md) | **Not yet:** at five strong ones it loses 1.5 ± 0.5 (brave) and 0.6 ± 0.5 (careful) in the lab. A steeper gate leaves nothing that shows, but 240 evenings can't prove it. The next line is the real repair |
| **A third answer in the notes, "strong, but not one of us"** | `stranger=FILE@CARDS`, once for each file | Strong strangers are called weak in 1.1% of the hands, not in 4.4%; weak ones are found nearly as often (83.5%, not 84.7%), copies of us are as safe as before | [`../council/strong_stranger/README.md`](../council/strong_stranger/README.md), on the real files | What it is worth in chips is being played, told and untold. Which files the bot should carry: [`../council/carried_files/README.md`](../council/carried_files/README.md) |
| **The council's guess of the others' cards, on the river** | `both:hands=posterior@river:...` | +0.24 ± 0.03 at five weak kinds, level among strangers | [`../council_guess/README.md`](../council_guess/README.md), and a cheat gets nothing more from it | **Ready** since 27 December. Its test was made with the older council; a short look with the new one comes first |
| **The last 40 blinds** | `unless=lost` | Nothing among our own files; it closes a hole for somebody who raises to 60 on purpose | [`../stack_sizes/README.md`](../stack_sizes/README.md), "The same fault at exactly 100 blinds" | Waits for a check on the real file |
| **An empty chair** | on by itself wherever fewer sit there than the file was made for: a folding doll on each empty chair | With five, four or three players our bot called everything; laid out so it plays the six-player hand it knows | [`../empty_chair/README.md`](../empty_chair/README.md): its answers are those of the six-player hand, and at six players not one move changes | **Built** (30 December, 05:41 UTC), a plain repair with tests. What it still loses there is being counted |
| **Two players** | a file of its own | The same fault, heads-up | `../two_players/` | A free training is being prepared |
| **50 and 200 blinds** | a file for each depth on one shelf, with one set of notes | 3.6 ± 0.8 at 50 blinds among strangers, with the thinking on; about 5.7 at 200 without it | [`../stack_sizes/README.md`](../stack_sizes/README.md) | Two paid trainings, price being worked out, the owner's yes first. The shelf is being built |

## What that exam has to ask that no exam of ours has asked

1. **Mixed tables:** two and three weak players beside strong ones. The council's new word lives there. The kit is being built (`told/`, on `claude/shared-tree-lines-4`).
2. **Fewer than six players, and other stacks:** the doll stands, the shelf is being built. Until an exam has such tables, its page says that they aren't tested by it.
3. **One strong stranger who isn't ours, a whole evening,** once the notes have their third answer.
4. **Somebody who fakes weakness:** his figures stand on paper and on the real file ([`../council/alone/safer/README.md`](../council/alone/safer/README.md)). How much he may take is the owner's to say.

5. **Strangers whose files the bot doesn't carry.** With its third answer the bot may hold other strong files. Our exams' strangers are `second`, `small` and the outside bot's. A bot that carries one of them knows its examiner. So the exam's kit refuses to start if a file that a candidate carries sits at a counted table, and the bot carries files that no exam judges with.
6. **Shares by what is missing, not by the clock.** On 30 December strong tables ran twice as fast and wide-T four times as slowly as reckoned, so five machines stood still while one had four hours left. `braver/deal.sh` deals the rest from one list; the next kit does it by itself.

## What is out, and doesn't come back without a new reason

Moves chosen by their price in the old frame, a cap on what one hand may say, no question to strong players still in the hand, a lock beside a strong player at mixed tables, `free` at 50 blinds, the rule for rare moves resting after a strange bet, calling big raises less often by a simple rule, leaning on any street. Each has its page; [`../../experiments.md`](../../experiments.md) has the figures.
