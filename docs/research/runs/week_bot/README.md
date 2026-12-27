# Is our bot better than one somebody whips up in a week?

## For the owner, in very plain words

**Hardly. Among careful bots ours is at best a little ahead, and against weak players it is ahead only with its helper, and only after the house has taken its cut.**

An AI that had seen nothing of how our bot plays built its own poker bot in two hours. Then the two played.

- **One newcomer among five of ours: ours is ahead, by a little.** The newcomer loses 1.7 blinds per 100 hands. That is sure: we played 7 million hands.
- **One of ours among five newcomers: nobody is ahead.** Ours should win there if it were really better, and it doesn't (-0.5 in 3.6 million hands, too close to 0 to say who is better).
- **Our new bot that thinks on every street is clearly ahead there** (26 December, `thinkers/README.md`): it wins 3.2 blinds per 100 hands among five newcomers. The one that thinks
  on the last street alone may be a little ahead (0.9, not sure).
- **Weak players at the table: our bare bot is behind.** The newcomer wins more than it at three kinds of weak players out of four. That is bad for us, and it is sure.
- **Our bot with its helper (the "council", which spots weak players) wins more than the bare one, and that saves us.** Before the house takes its cut, it and the newcomer are about level: each is
  clearly better at one table. After the house's cut ours is ahead, by about 6 blinds per 100 hands on average, because the newcomer plays more hands and pays more. It is still behind at one table.
- **There is a trick that beats our bare bot: tiny bets after the flop.** Against people who do that it loses 9 blinds per 100 hands. The newcomer is hurt too, but still wins 12.
- **Why our bot is behind at weak tables:** we throw away hands that could win against players who are easy to push around. The helper has a wrong picture of how we would play them. That can be fixed, and somebody is on it.

| Who wins more, in blinds per 100 hands | Newcomer | Ours, bare | Ours with helper | Ahead |
|---|---:|---:|---:|---|
| Among five of our bare bot | -1.7 | 0 | not played | **ours**, a little |
| One of ours among five newcomers | not measured | -0.5 | not played | nobody |
| Weak players, average of four kinds | 38.5 | 26.0 | 40.5 | too close to call |
| The same, after the house's cut | 25.4 | 17.8 | 31.8 | **ours with helper** |

It was one try by one AI, in two hours and not a week. A better try could well be stronger.

## The results

Everything is in bb/100 (big blinds won per 100 hands) with one standard error. "Clear" means at least 2.5 of them. "Our file" is our best bot's file alone;
"with the council" is our best bot as it is. How it was played, the sizes and the seeds: Part 2. No question was refused, and no answer was unusable or illegal, in any match.

### Among careful bots

| The seat | The five others | Result | Hands | |
|---|---|---:|---:|---|
| **the week bot (long test)** | our file | **-1.74 ± 0.37** | 7,200,000 | clear: ours is ahead |
| our file, the same cards (a check, must be near 0) | our file | -0.38 ± 0.36 | 7,200,000 | as it must be |
| the week bot (first, short test) | our file | -0.40 ± 1.17 | 720,000 | too short to tell |
| the week bot | our file with the council | -1.84 ± 2.53 | 150,000 | too short to tell |
| **our file (long test)** | the week bot | **-0.52 ± 0.51** | 3,600,000 | nobody ahead |
| our file (first, short test) | the week bot | +1.82 ± 2.35 | 180,000 | too short to tell |
| our file with the council | the week bot | +2.32 ± 2.34 | 180,000 | too short to tell |
| the play table's small bot | our file | -6.70 ± 1.07 | 720,000 | clear: much weaker |

- **The two long tests don't say the same.** Among five of ours the week bot clearly loses; among five week bots ours wins nothing (a truly better bot would be expected to win there too). At a table of six the
  neighbours matter: a bot can do well among its own kind and gain nothing among others. So "ours is better" holds for a table full of ours, not in general.
- On the same cards the week bot is 1.36 ± 0.36 behind our file (clear, 3.7 errors).
- The council makes no clear difference here: it adds +0.49 ± 0.25 to our file among week bots, and takes 0.30 ± 0.32 more from the week bot.

### Against weak players

The same seat and the same cards for all three, 300,000 hands each. The last two columns are the week bot's lead.

| Weak players | The week bot | Our file alone | Our file with the council | The week bot against our file alone | The week bot against our file with the council |
|---|---:|---:|---:|---:|---:|
| formula | +58.58 ± 2.12 | +28.40 ± 1.57 | +46.88 ± 1.67 | +30.18 ± 2.09, clear | **+11.70 ± 2.12, clear** |
| learned | +49.59 ± 2.32 | +35.56 ± 1.84 | +43.74 ± 1.91 | +14.03 ± 2.33, clear | +5.85 ± 2.36, just short of clear |
| folk (open) | +38.31 ± 3.17 | +24.75 ± 2.11 | +42.76 ± 2.27 | +13.56 ± 3.17, clear | -4.45 ± 3.13, not clear |
| amateur | +7.61 ± 2.78 | +15.48 ± 1.85 | +28.48 ± 1.87 | -7.87 ± 2.78, clear | **-20.87 ± 2.78, clear** |

- The plain average of the four (not planned beforehand, so only a summary): the week bot is 12.5 ± 1.3 ahead of our file alone, and 1.9 ± 1.3 behind our file with the council, which isn't clear.
- Our own figures agree with the exam's, so our seats were set up as they should be.

**After rake.** 5% of the pot, at most 3 blinds, nothing without a flop. Nobody at the table knows of it, so the play is the same and the rake is only counted (in the first 200 sessions of the
same cards) and taken off:

| Weak players | Rake: the week bot | our file alone | our file with the council | After rake: the week bot | our file alone | our file with the council | The week bot against our file with the council |
|---|---:|---:|---:|---:|---:|---:|---:|
| formula | 12.1 ± 0.2 | 7.4 ± 0.2 | 8.2 ± 0.2 | +46.5 | +21.0 | +38.7 | **+7.8 ± 2.1, clear** |
| learned | 11.6 ± 0.2 | 8.8 ± 0.2 | 8.8 ± 0.2 | +38.0 | +26.8 | +35.0 | +3.0 ± 2.4, not clear |
| folk (open) | 17.0 ± 0.3 | 9.8 ± 0.2 | 10.5 ± 0.2 | +21.3 | +15.0 | +32.2 | **-10.9 ± 3.1, clear** |
| amateur | 11.9 ± 0.2 | 6.8 ± 0.2 | 7.3 ± 0.2 | -4.3 | +8.7 | +21.2 | **-25.5 ± 2.8, clear** |

The week bot plays more hands and so pays about half as much again as we do. After rake our file with the council is clearly ahead at two tables of four, the week bot at one. The plain average (not
planned): we are 6.4 ± 1.3 ahead. Our file alone stays behind the week bot at three of the four.

### The trick with the tiny bet

People who bet one big blind after the flop instead of checking turn our file's gain into a loss (`docs/research/runs/adapting/README.md` on the branch claude/people-kind-1). The week bot in the
same seat, with that test's people (1,317,857) and cards (1,319,256), 2,000 sessions of 1,000 hands each (`readings/tiny.txt`):

| Who sits there | The week bot | Our file alone |
|---|---:|---:|
| The folk as they always play | +33.3 ± 1.2 | +21.9 ± 0.8 |
| The folk, betting one big blind instead of checking | +12.2 ± 1.1 | **-9.2 ± 0.7** |
| What the trick costs | -21.0 ± 0.9 | -31.1 ± 0.7 |

The week bot falls for it too, but less (by 10.1 ± 1.1, clear), and it still wins, where our file loses. Our file's figures are that branch's own. The council wasn't in this test.

## What the week bot does better, and what worse

### Among five of ours, by first different move

From the long test, 7.2 million hands. Every hand that the two play differently on the same cards is put down to their first different move, so a line also holds everything that followed it. Plus is good
for the week bot. The lines of a table add up to its whole gap of -1.36. Nothing here was checked on other cards; the whole streets were planned, the smaller groups were picked after looking.

| First different move | The week bot against our file |
|---|---:|
| Before the flop | **-2.58 ± 0.30** |
| Flop | **+0.65 ± 0.16** |
| Turn | **+0.36 ± 0.11** |
| River | **+0.21 ± 0.07** |
| *After the flop together* | ***+1.22 ± 0.20*** |

**It loses before the flop**, more than its whole gap:

- it calls re-raises that we fold: -1.16 ± 0.06 from only 0.17% of the hands, 6.7 blinds each time. Its largest single mistake;
- it calls or re-raises too much when somebody raised before it and it isn't in the blinds: -1.12 ± 0.14;
- it joins too often after a limp: -1.03 ± 0.09.

**It wins some back**, and this is what may be of use to us:

- **after the flop, everywhere a little.** No single habit stands out: when nobody has bet yet, its larger bets (0.7 to 0.9 of the pot where we bet a third) bring +0.21 ± 0.07 on the flop, and its checks
  bring about as much (+0.20 ± 0.07). On the river, facing a bet, both its folds (+0.09 ± 0.04) and its calls (+0.10 ± 0.04) are a little better than ours. With two players left it works the river out on the spot; our file only looks it up;
- **bigger re-raises from the blinds**: 8.5 to 12 blinds where our file makes it 5.5 to 8.5: **+0.88 ± 0.15** in all, +0.76 ± 0.11 of it in hands where both re-raise and only the size differs. **Careful**: our file
  never trained against that size, so perhaps the size isn't better and our file only answers it badly. This test can't tell the two apart. Either way it is worth a look: one is a size we lack, the other a hole.

### At the weak tables: where the difference comes from (looked at afterwards, 04:28 UTC, so a hint and not a planned test)

The week bot against our file with the council, bb/100 of all hands; the parts of a row add up to the whole difference. "Plays" means putting money in by
choice before the flop.

| Weak players | Hands it plays and we fold | Hands both play | All other hands |
|---|---:|---:|---:|
| formula | **+18.6 ± 1.3** (14% of hands) | -3.9 ± 1.6 | -2.9 ± 0.4 |
| learned | **+5.6 ± 1.1** (7%) | +2.0 ± 1.9 | -1.7 ± 0.5 |
| folk (open) | +0.5 ± 1.8 (14%) | -4.8 ± 2.4 | -0.1 ± 0.7 |
| amateur | **-7.3 ± 1.9** (17%) | -9.7 ± 1.9 | -3.9 ± 0.6 |

- **We fold money away against players who can be pushed around.** At the formula table the week bot's whole lead, and more, is hands we don't play.
  It plays 37% of its hands there, our file with the council 25%, and our file alone 24%: the council hardly makes us play more hands. The gain is largest in the big
  blind (+5.7 ± 0.6), on the button (+4.5 ± 0.6) and in the small blind (+4.0 ± 0.6), and more of it is in hands the week bot only called (+11.0 ± 1.0) than in
  those it raised (+7.5 ± 0.8).
- **It isn't true everywhere**: against the amateurs the same looseness costs 7.3 ± 1.9. Playing more hands would have to depend on who sits there, which is
  the council's kind of work.
- **Once both are in, we aren't behind**: with the council our figure in those hands is better at three tables of four, clearly only at the amateur one (9.7 ± 1.9).

- A finer split of these tables by first different move was planned as an extra and not played: the machine was needed for other work.
- **Why our council folds them**: it imagines us playing on by four simple plans, not by our file. [why/README.md](why/README.md) has the whole answer.

### Its 20 largest losses to us

The first 20 of the short match, all of them exactly one stack (100 blinds).

- **About 10 were bad luck** that would cost anybody a stack: a set against a better set, a flush under a full house.
- **4 times it put the whole stack in with one pair**, top pair at best, against a set, quads or two strong streets of betting.
- **6 times it bluffed off the stack**, or turned a weak pair into an all-in raise: ace-high bet three times into two eights with threes on the board; ace-king shoved into kings; a pair of nines raised all-in on the river.

So where it goes wrong, it goes wrong by being too brave with one pair or nothing. That is only a look at 20 hands, not a measurement.

## Would it make a good stranger for the exam?

**Yes, I think so, for the tables of strong players.** It was made without knowing ours, sorts its cards in its own way, trained by itself, uses other bet sizes and is strong enough: 1.7 behind, where the small bot is 6.7
behind. It answers in 2 thousandths of a second on average, never failed, and showed us two things our own relatives can't (the folds, and the answer to larger re-raises). Against it: it needs its own server beside the exam, and it is a
little weaker than ours, so beating it is less than beating the outside bot (which wins 1.27 ± 0.31 from five of ours). It is a third voice, not a replacement. Whether it goes in is not decided here.

## What is certain, what isn't, and what our bot should take from it

**Certain** (at least 2.5 errors, planned beforehand):

- One week bot among five of ours loses: -1.74 ± 0.37.
- At three kinds of weak players out of four our file alone wins less than the week bot, by 14 to 30.
- With the council, the week bot is ahead at the formula table (+11.7 ± 2.1) and we are at the amateur one (20.9 ± 2.8).
- The trick with the tiny bet turns our file's gain into a loss, and not the week bot's.
- A table of five of ours tells a much weaker bot (the small one) from a good one.

**Not certain:**

- Who is ahead when one of ours sits among five week bots (-0.52 ± 0.51): no lead of ours can be seen, and none of theirs either.
- Who is ahead at weak tables as a whole. The averages were not planned and hang on which four kinds we have.
- Why its larger re-raises from the blinds pay: a better size, or a hole in our answer to it.
- What it does better after the flop. The sum is clear (+1.22 ± 0.20), the single habits are hints.

**What our bot should take from it**, most useful first. These are proposals; each needs its own test before anything changes:

1. **Let the council imagine us as we are.** It thinks we'd play on by simple plans, and so folds hands that win. The fix is already being tested by the council's author.
2. **Close the hole for tiny bets.** Two very different bots fall for it, ours the most, so that people find it is likely.
3. **Learn the larger re-raise from the blinds.** Give our training that size (9 to 10 blinds) in the small and big blind. If it was a hole in our answer, that closes it; if it is the better size, we get it.
4. **Test among strangers, not only among our own.** We looked better among five of ours than among five of theirs. A lead at our own table alone isn't strength.
5. **Keep what works**: our folds to re-raises, and staying out behind a raise or a limp. That is where the week bot loses its money to us.

## What this can't say

- **One try by one AI.** Another try could come out much better or worse. The errors above are only the luck of the cards, not the luck of who builds the bot.
- **It is the same kind of AI that helped build ours**, so the two may share ideas and blind spots. A person's bot could look quite different.
- **Two hours, not a week.** With a week it would have had some 100 times the training and time to test. This is the least such a bot can do, not the most.
- **The weak players are our own models of weak players**, the open tuning ones. Real people may differ.
- **Rake was counted, not played for**: a bot that knew of it would play fewer hands, and that would help the week bot most.
- **The averages over four kinds** depend on which four kinds we happen to have.

## Part 1: how the week bot is made

Started at 22:02 UTC by an AI assistant that had read, of ours, only the door (`engine/crates/outside` without `src/plcp`, the
protocol part of `docs/research/runs/outside_bot/README.md`) and the rules (`engine/crates/nlhe`).

**The choice, and why.** A small self-play training plus an exact solver for the river between two players. Rules with equity
simulation are quicker to write, but good players take them apart; statistics on opponents are impossible here, because the door
doesn't say who is who and shows no hands. Self-play is what a keen programmer with a home computer and a free night would do.
How it works: `bot/README.md`.

**What it was tried against before the seal**: its own simple players (always calls, folds too much, wild, random, tight) and
earlier versions of itself. Nothing of ours. One setting was chosen from such matches: moves the training plays less than 20%
of the time are dropped (0, 10, 20, 30 and 45% were tried, 360,000 hands each; 20 to 45% were all alike within their errors).

**The final training**: 90 minutes on 4 cores, seed 7, 795.7 million rounds, 373,131 situations, 74.3 million hand-and-situation
cells. Building everything, training included, took just under two hours.

| the sealed bot, one seat, against five who | bb/100 | hands |
|---|---:|---:|
| always call | +1101.6 ± 75.2 | 7,200 |
| fold too much | +101.3 ± 5.6 | 7,200 |
| raise wildly | +1124.1 ± 101.4 | 7,200 |
| play at random | +835.4 ± 82.8 | 7,200 |
| play tight and simple | +52.5 ± 13.4 | 7,200 |

Its river solver takes 25 to 30 ms on an idle core; every other answer less than 0.1 ms.

**The seal.** The sha256 of every file is in `SEAL.sha256` (`cd bot && sha256sum -c ../SEAL.sha256`, once `weekbot.bin` and
`groups.bin` are unpacked and built). The three that matter most:

- `weekbot.bin.xz` (the trained play): `41f3ebd9d257256bf255824af2dfc3fffbbdacfeb8f5e192ce1382f516839ef8`
- `weekbot.bin`, unpacked: `c9f611e514ed819862ef6ca208357668fb1b09dec7fef705359fc7194234aeaf`
- `groups.bin` (the card groups): `7f6da186f6424c4d25b7d0e55f5224ad97d21414bf56c5f2aac4ca9e2f0de0a4`

**Repairs after the seal** (only crashes and illegal moves are allowed): none so far.

## Part 2: the matches (plan, written after the seal and before the first counted hand)

**Our side** is our real best bot: `big-tree` with today's council (`salt=1&home=seat&pays=0.06&credit=7.5`), and `big-tree`
alone. The file is its small form, `big-tree-small`, sha256 `05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c` (0.99 GB, every
number the same as in the big one), with the 200 card groups built here.
*Changed at 00:06 UTC on 26 December, before any hand was played*: the plan had a lab file trained in 40 minutes, because the real
one wasn't to be had on this machine. Its training was stopped.

**The unit** is a session of 300 hands; the error is the standard error over sessions. All-ins before the river count by their
chances, as in the exam. Everybody has 100 big blinds in every hand, no rake. The program is
`engine/crates/folk/examples/stranger.rs`: one seat, several versions in it on the same cards, and a row for every hand.

| | The seat | The five others | Versions in the seat, same cards | Cards (seed) |
|---|---|---|---|---|
| a1 | the week bot | our file | one | 1,318,881 |
| a2 | the week bot | our file with the council | one, on the cards of a1 | 1,318,881 |
| b | ours | the week bot | the file alone; with the council | 1,318,882 |
| c | everybody in turn | weak players: formula | the week bot; our file; our file with the council | 1,318,883 |
| c | the same | amateur | the same | 1,318,884 |
| c | the same | learned | the same | 1,318,885 |
| c | the same | the folk's open people | the same | 1,318,886 |
| d | the play table's small bot | our file | one | 1,318,887 |

The weak players are the exam's **tuning** ones (1,316,671) and the folk's **open** ones (1,317,849), never the judging, sealed or
held-out ones. At the tables the council's own models come from, the kind it would be too good at is left out, as in our own tests: formula
`kinds=TDR`, amateur `GTD`, learned `GR`. Practice and speed: 1,318,901 and up, never counted.

**Sizes**, fixed at 00:23 UTC on 26 December after a practice run of 8 to 24 sessions each (its figures don't count), before the
first counted hand. Sessions of 300 hands, in this order:

| | Sessions | Hands in the seat | Expected error, bb/100 |
|---|---:|---:|---:|
| a1, five times our file alone | 2,400 | 720,000 | 1.3 |
| b, both of ours among five week bots | 600 | 180,000 each | 2.3 (between the two much less) |
| a2, five times our file with the council | 500 (the first 500 of a1's cards) | 150,000 | 3 |
| c, each of the four kinds | 1,000 | 300,000 each | 2.5 between two versions |
| d, the small bot, five times our file alone | 2,400 | 720,000 | 1 |

**Read once.** What counts as clear: 2.5 standard errors. Every refused question, unusable answer and illegal move is counted;
more than a handful would mean a bug in the seat, to be found first. Then the 20 hands in which the week bot loses most to ours are looked at.

### Two long tests more, written down at 00:47 UTC, before their first hand

a1's error of 1.2 can't say who is ahead when both are this close. So, on fresh cards and behind everything above (the manager's request):

| | The seat | The five others | Sessions | Hands | Expected error | Cards |
|---|---|---|---:|---:|---:|---|
| a1-long | the week bot; and our file alone on the same cards | our file | 24,000 | 7.2 million each | 0.37 | 1,318,888 |
| b-long | our file alone | the week bot | 12,000 | 3.6 million | 0.5 | 1,318,889 |

- **What counts** in a1-long is the week bot's own figure. Our file among five copies of itself wins exactly 0 in the long run, so it is there for the
  next point, and as a check that must come out near 0. a1 and b are not added to the long tests: each is read by itself.
- **Where the week bot wins and loses against us** comes from a1-long: every hand that the week bot and our file play differently in the same
  seat with the same cards is put down to their first different move (street, situation, both moves). The parts add up to the difference
  between the two. There are hundreds of parts, so a single one that stands out is a hint, not a proof: only whole streets and the largest
  groups, named with their errors, are talked about, and what is found there is checked on b's cards or said to be unchecked.

## For whoever merges this

The first commit of the bot by mistake held a build folder of 71 MB (`bot/target`). It was taken out again in the next commit but is still in the branch's history. A squash merge keeps it out of main.

This adopts nothing and changes no gate.
