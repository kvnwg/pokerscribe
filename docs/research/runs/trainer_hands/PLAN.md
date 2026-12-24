# How many hands a deal? (plan, 24 December 2026, $0)

Written before the first training. Everything runs in one cloud session's container with 4 cores.

## The question

Today's trainer deals the trained player one hand and updates that hand. The new trainer (`every_hand`) updates
all 666 hands it could hold, on the same board and against the same five other hands. With 10 card groups it
needs 22.9 times less computing (`../trainer_repeat/RESULTS.md`). At full size, with 200 groups, it fell behind R+
(`../fast_trainer/full_size/RESULTS.md`). A thin average isn't why (`../trainer_average/RESULTS.md`).

**The idea to test:** hands that share a deal also share its luck. If the board is good for one group it is often
good for its neighbours, so all groups are wrong in the same direction at once. More deals would even that out,
more hands on one deal don't. Then a handful of hands a deal, on more deals, beats all of them. The best number k
lies between 1 (today's trainer) and all, and it should be lower with fewer groups (few groups: each group's own
error is averaged over many hands anyway).

## The change

A setting in `cfr::hands`, off by default: each traversal draws k of the trained player's hands at random and
updates only those. Off, or with k at least as large as the number of hands, the run is the same as today's to the
last bit. Checked on Leduc with 2 and 3 players against the exact answers.

## The steps

1. **Speed**: rounds a second for k = 8, 32, 128, all, and today's trainer, after the first minutes.
2. **One training each** at the same processor time, about 40 to 50 minutes on 4 threads: today's trainer, k = 8, 32,
   128, all. The same tree (six players, 100 big blinds, `six-lean`) and card tables (R+'s, 200 groups). Discounts
   for the first 27% of the run in all five. Each is also read halfway.
3. **The reading**: each file against a stranger that sorts cards differently: the exam's second card tables,
   trained here by today's trainer for 64M rounds. Both ways round: the file alone among five strangers, and one
   stranger among five of the file. Never only against each other: those are relatives.
4. **Attackers**: LBR6-fcpa6 with 100,000 deals on the same deals, for the best two and today's trainer.
5. **A second training** with a fresh seed of the best k, of today's trainer, and of all hands if there is time.

## The bar

Worth building into a full-size run if **both** hold at the same processor time:

- its edge over the stranger is **at least 0.5 bb/100 higher** than that of today's trainer, and 2.5 errors above 0;
- fcpa6 doesn't win more from it than from today's trainer by 2 errors or more.

Then the second training must say the same.

## A weakness of this bar, found before the first training

At about 3 core hours the new trainer with **all** hands is already far ahead of today's: in `../trainer_average/` its
file won 8.5 bb/100 from one that today's trainer made in 34 minutes. Yet at 5 to 8 core hours a file of it was behind
R+, which took 24 to 34. So the new trainer leads early and today's catches up. All hands will most likely pass
the bar above, and it has already failed at full size. Passing the bar is therefore not enough. Two more readings:

*(Correction, 14:45 UTC: "failed at full size" says too much. It didn't match R+ with 4.2 to 6.8 times **less** computing.
At equal computing nobody has tested it at full size. The two readings below stay as they are.)*

- **Against all hands.** The best k must also beat all hands by 0.5 or more, 2.5 errors above 0, against the
  stranger. If not, the idea is wrong at this size, whatever the lead over today's trainer.
- **The lead as time grows.** The halfway files show whether the lead over today's trainer shrinks. And a **smaller
  table** (fewer players, the same card tables and 200 groups) gets, in the same minutes, as many visits to each
  situation as R+ got in the big one. Today's trainer, all hands and the best k are trained there and read the
  same way. Only a k that still leads there is proposed for a paid run.

The money figure (how many times less computing for the same strength) is read from the files at different times,
and it is given for this size and for the smaller table separately.

## What is given up

- One training a setting at first: the luck between two trainings is unknown until step 5.
- A small budget, about a tenth of R+'s. The smaller table is a stand-in, not the real thing.
- The stranger is as short a training as the files, so it is weak. The exam's own strangers aren't in this container.
- 10 or 50 groups only if the time allows. The session stops at 8 hours of computing.
- The held-out tables and LBR6-wide-H aren't used.

## Fixed later the same morning, before any speed or reading

- **Time:** 2,400 seconds of training on 4 threads each (2.67 core hours), read at half and at the end. Writing the
  file isn't counted. Discounts: 40 steps over the first 27% of the rounds expected from the speed test.
- **The reading:** the audit's exact evaluator (`vec_lab duel`), which now takes a second set of card tables
  (`programs/two_tables.patch`). Each deal is played from every seat, both ways round, and the value is exact over the
  seat's hands. "Edge" is half of (the file alone among strangers minus one stranger among five of the file). All files
  get the same 400,000 deals, so two files are compared deal by deal. One match is repeated with the project's own
  evaluator (`blueprint table-match`).
- **The smaller table:** four players, the same menu and card tables. It has 29.0M situations, against 1,385M
  with six, 48 times as many. **(Wrong reasoning, corrected below at 14:56 UTC.)** So 10 minutes on 4 threads give each situation about as much computing as R+'s 24 to 34
  core hours did (10 minutes on 4 threads, 48 times over, are 32). It gets a stranger of its own, trained the same way for the same time.
- **The setting is off by default and changes nothing then:** a one-thread training of the four-player table gives the
  same file as main's code, for the new trainer (off, and with k = 990) and for today's.
  *(Since 20:10 UTC on 24 Dec a test shows it for good: `without_hands_per_deal_the_files_are_as_on_main` in
  `engine/crates/blueprint/tests/every_hand.rs`, with hashes recorded on main's code.)*

## Changed at 14:07 UTC, before any reading of the smaller table

- The four-player settings file still said one thread, from the exact check in the morning. The first start was
  stopped after seven minutes; nothing had been read. Its trainings now run **on one thread each, four side by side,
  1,800 seconds**, so that every setting meets the same machine at the same moment. That is 0.5 core hours, 24 in
  six-player terms (48 times): the low end of R+'s 24 to 34. **(Wrong too, corrected below.)**
- Two batches. First the stranger, today's trainer, 128 and all hands. Then second trainings of those three settings,
  which show the luck between two trainings, and 32 hands. 8 hands is left out: it lost to all hands at six.
- The second six-player trainings are of 128 and **all** hands. Today's trainer is 7 bb/100 behind, which luck can't
  explain; the 0.5 between 128 and all hands could be luck.

## Corrected at 14:56 UTC: the four-player table is NOT a stand-in for full size

I had divided the number of all situations (1,385M against 29M, 48 times). But play reaches about 5% of the six-player
situations and half of the four-player ones. What counts is how often a situation that play reaches is trained
(measured, today's trainer, traversals for each situation reached):

| Training | Iterations | Situations reached | Traversals for each |
|---|---|---|---|
| Six players, 40 minutes here | 70.3M | 75.4M | 5.6 |
| Four players, 30 minutes here | 18.5M | 13.9M | 5.3 |
| Six players, R+ | 1,024M | 144.7M | 42 |
| Six players, R4 | 4,096M | 184.1M | 134 |

So the four-player runs stand where the 40-minute six-player runs stand, about 8 times short of R+. Their +12.0 over
today's trainer and +1.3 over all hands say nothing yet about a long training.

**Added for that: a three-player table** (5.4M situations), one thread and 90 minutes a file, a file every quarter:
the stranger, today's trainer, 128 and all hands side by side. Expected (estimated): today's trainer passes R+'s 42 in
the first half and gets near R4's 134 at the end. It is read as before, against a stranger on the second card tables.
What decides now is the lead of 128 hands and of all hands over today's trainer there, and how it changes from quarter to
quarter. It runs before the second six-player trainings.

**The rule for the three-player table, written at 15:04 UTC, before its first training** (0.5 is the manager's proposal, the rest is mine). The stage of
a training is its traversals for each situation reached, as in the table above. All readings are leads over today's trainer at the same
processor time, against the stranger, after each of the four quarters.

1. **A full-size file on today's tree is worth its $2.30 only if** the best of 128 and all hands leads by at least 0.5 bb/100 and 2.5 errors after the last
   quarter, **and** still would by 0.5 at R4's stage: if today's trainer ends short of 134 traversals a situation, the lead is carried on to there with the
   fall it showed over its last doubling (after a half and after the whole).
2. **If the lead is 0 or below** at the end, or on the way there by point 1, we don't pay. Then the trainer saves time, not more.
3. **In time instead of bb/100,** which doesn't depend on how large pots and edges are with three players: how many times earlier 128 hands has the strength that today's
   trainer has at the end. `NEXT.md` turns that into bb/100 at six players. Passing point 1 is needed, not enough: with fewer players the same gap in skill is worth more a hand.

*(Seen at 16:48 UTC, before any reading: the files after half of the time show that play reaches nearly every situation here, 5.2 of 5.4 million. So today's trainer stands at 17.7 traversals a situation
after 45 minutes and will end at 35 to 40: just under R+'s 42, not near R4's 134 as I expected. Point 1's way to R4's stage is then almost two doublings long, and that much less certain.)*

**Does it speak for six players?** With three there are few pots of three or more, and today's trainer may do better or worse there for reasons of its own.
So the leads of all three tables are put side by side, by stage. A lead in bb/100 isn't one scale over the tables, so each is also given in doublings of today's trainer's time.
**Only if the three lie near one curve does the three-player table speak for full size.** If they don't, it doesn't, and that is said.

**Also added at 14:58 UTC: the bigger tree with 128 hands**, after the three-player table and before the second six-player
trainings. Why, and the rule it is read by, are in `NEXT.md`, written first. 10 or 50 card groups are dropped: their seeds
go to this. With it the computing runs past the planned 8 hours, to about 20:30 UTC. It costs nothing.

Seeds: 1,317,401 to 1,317,440, in `docs/research/seeds.json`.
