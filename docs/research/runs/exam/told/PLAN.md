# The told exam: our best bot, told that nobody else at the table is one of ours

**Status: READY TO PLAY, 30 December 2026.** It waits for two things: who sits (a bot that is typed into the settings, or what passes the braver exam), and the word to start. No counted hand is played.

**Like you're five.** Our helper saves its tricks up, because some of the others at the table might be its own brothers, and a thief could then rob all of them at once. At a real table there are no brothers, and whoever sits the robot down knows that. So we tell it: you are alone. In the lab it then wins about 10 blinds in 100 hands more at tables where weak and strong players sit together. This exam asks whether that is true of the real bot, and whether it stays as good as before where only strong ones sit.

**The price:** $0 on free machines with 4 cores.

| Free machines | One bot typed in, new council words only | The same with every new part at once | One from the braver exam | Two bots on the same cards |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 3.8 hours | 5.4 to 5.8 hours | 3.3 hours | 3.8 hours |
| 18 | 4.2 hours | 5.9 to 6.4 hours | 3.7 hours | 4.1 hours |
| 17 | 4.5 hours | 6.2 to 6.8 hours | 3.9 hours | 4.3 hours |
| 16 | 4.7 hours | 6.6 to 7.2 hours | 4.1 hours | 4.6 hours |

**A bot with everything new in it is slower:** with a carried file in its notes, the guess on the river and `unless=lost` together, playing on after a move that differs costs three times as much (0.62 core seconds a hand instead of 0.21, two `formula` beside `second`). **On 18 machines that is over the five hours of the order.** By itself the guess on the river costs 0.26 and the carried file 0.25, so what is left as the slow part is `unless=lost`, or all three together; `unless=lost` by itself wasn't timed. Nothing was cut for it: that is the manager's to decide before the first hand.

If fcpa6 meets another bot than today's best, both attackers are played in full, and that is 0.7 hours more on 18 machines (1.1 with two bots).
From the start line to the last row, half an hour of building included. `forms.txt` names in this page: **A** is `lent-rise-0.02`, **B** is `trim-rise-0.02`.

## Who sits

| | Today's best | A told | B told |
| --- | --- | --- | --- |
| File, mend, thinking | `five`, its mend for very big raises, `D`'s thinking on every street after the flop | the same | the same |
| Council's words | `pays=0.06&credit=7.5` | A's words of the braver exam and `&shared=off` | B's words and `&shared=off` |

- Today's best is [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) to the letter (or B, by one word in the settings: "If today's best is B when the exam starts").
- **A bot of the braver exam ([`../braver/`](../braver/))** sits here only if it passed there. `told.py choose A` (or `B`, or `A B`) reads that exam's verdict with its own program and refuses who didn't pass. Its words come from there, so nobody types them.
- **Any other bot is typed into the settings** (next part) and sits with `told.py choose NAME`, alone or beside one of those.
- **`shared=off` is an old word of the engine.** The council then counts only itself. A hand costs 0.19 blinds from the first one on, and the whole 60 blinds of trust are there. Without the word, three strangers who may be ours make a hand 16 times as dear. The gate and the hedge stay as they are.
- Nobody at the table can fake the word: whoever seats the bot says it. **With a second bot of ours at the table it must never be said.**

## A bot that is typed in

It never sat in the braver exam, so three things are different for it:

1. **At five weak ones it plays against today's best itself,** with hands of its own (100,200 a test at `amateur`, 15,000 at the other two). No figure of another exam is added.
2. **Its whole name is read from the settings,** not only its council's words. So the council's guess on the last card, `unless=lost` or files in its notes can sit too.
3. **It isn't played if it carries its examiner.** If the sha256 of a file that it carries is that of a file at a counted table (`big-tree`, `small`, `second`, `bot`, or a known other form of one), every command stops with `NOT PLAYED` and says which.

It stands in `settings.json` under `typed`, by a name of its own:

```json
"typed": {"about": "...", "C": {
  "name": "both:hands=posterior@river:council:{FILE}&patch={MEND}&{COUNCIL}&pays=0.19&credit=60&...&stranger={far}@{far cards}@never-all-in+near-all-in&shared=off|over:{SEARCH}&unless=lost@patched:blueprint:{FILE}|{MEND}",
  "parts": ["the braver council A", "told that it sits alone", "a third answer in its notes", "the council's guess on the river", "the last 40 blinds"],
  "off the list": ["copies", "counts", "lent", "pull", "rise", "stranger"],
  "carries": {"far": {"at": "~/bots/far/strategy.bps", "sha256": "all 64 digits", "cards": "k200", "size": "0.35 GB"}}}}
```

- `{FILE}`, `{MEND}`, `{COUNCIL}` and `{SEARCH}` are today's best's own file (with its card tables and its reading), mend, council and thinking. `{far}` is a carried file, `{far cards}` its card tables. No path may stand in the name.
- **Only new council words?** Then `"words": "pays=...&shared=off"` in the place of `"name"` is enough.
- **`parts`** is what the page says is in the bot, in plain words. The page prints the whole name below it.
- **`off the list`** names exactly those words that stand in `NOT_IN_AN_EXAM` (`tools/exam/make_config.py`), `stranger` among them. The program says which, if they aren't the right ones. The list stays closed for every other exam.
- **`cards`** is one of `k200`, `k10`, `k200-second`. Others need their recipe in the entry's own `"cards"`, as the settings have it for those three.
- `shared=off`, `pays=` and `credit=` have to stand in the name once each.
- **An empty chair:** the engine lays a folding doll on it by itself. All tables here have six players, so nothing of it is asked here. The same holds for other stacks than 100 blinds.

## The rule, written before any counted hand

1. **A clear win at the mixed tables:** 2.5 errors over today's best in test 1, and 2.5 again in test 2 on fresh deals and fresh people. All 24 mixed tables count the same.
2. **A loss at one kind of mixed table stands in the headline.** If the bot is 2 errors behind today's best, both tests together, with two weak ones, with three, or beside one of the weak kinds, a pass reads "CLEARLY BEHIND AT MIXED TABLES ..." and names it. It refuses nothing, because the order names no such limit. The owner sees it before he decides. *Whoever wants a limit there has to say so before the first hand.*
3. **Among five strong strangers** not 0.75 worse, error included (1.96 errors), the three strangers together. The limit holds against today's best, against that bot without its thinking, and against the fixed file R+, as in every exam of a bot that thinks.
4. **Among five weak ones** no kind 2 worse, error included, against the three bots of line 3. For a typed bot that is what it wins more than today's best, played here. For a bot of the braver exam it is a sum: told less the same bot untold, played here, and what the untold bot won there over today's best in its own exam. What the word alone costs then stands beside it and decides nothing by itself.
5. **The attackers.** If fcpa6 meets one and the same bot in 1,000 hands, to the last digit, neither attacker is asked again. If he meets another one, both are played in full, with the braver exam's hands and limits: fcpa6 at most 5 more than from today's best, and than from it without its thinking; wide-T at most 20 more than from the fixed file, error included (see "The attackers").
6. **One look,** when every row is there. Before that the page names what is missing and shows no figure.
7. **Two bots are read each as if it sat there alone.** If a look at the exam itself fails for one, neither gets a verdict. If both pass, the owner chooses.
8. **If the exam says nothing** (a look at itself failed), the rows stay and the fault is looked for in that look alone. No figure that was seen may change a rule, a limit or a word.

**A pass reads "BUT NOT TO BE ADOPTED YET"** until the owner's line on what a cheat may take stands in the settings (`somebody who fakes weakness`). And it reads "for tables where nobody else is ours", because it says nothing about other tables.

## Which tables, how many hands

| | Hands a test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| **All mixed tables** | **249,600** | | **0.94** | **0.67** |
| 2 weak ones of five | 124,800 | | 1.33 | 0.94 |
| 3 weak ones of five | 124,800 | | 1.33 | 0.94 |
| beside formula | 76,800 | 5.00 bb | 1.80 | 1.28 |
| beside amateur | 96,000 | 4.50 bb | 1.45 | 1.03 |
| beside learned | 76,800 | 4.50 bb | 1.62 | 1.15 |
| five strong strangers, all three | 150,300 | 0.90 bb | 0.23 | 0.16 |
| five of formula, told less untold | 15,000 | 2.50 bb | 2.04 | 1.44 |
| five of amateur, told less untold | 50,100 | 2.50 bb | 1.12 | 0.79 |
| five of learned, told less untold | 15,000 | 2.50 bb | 2.04 | 1.44 |
| *typed bot:* five of formula, less today's best | 15,000 | 6.00 bb | 4.90 | 3.46 |
| *typed bot:* five of amateur, less today's best | 100,200 | 6.40 bb | 2.02 | 1.43 |
| *typed bot:* five of learned, less today's best | 15,000 | 4.30 bb | 3.51 | 2.48 |
| *only shown:* one weak one of five, three tables | 54,000 in all | 4.5 to 5.0 bb | | 2.0 |

- **Mixed tables:** two and three weak ones of five. The weak ones are `formula`, `amateur` or `learned`, one kind a table, new people every 300 hands. The strong ones are all `small`, all `second`, all the outside bot (`bot`) or all `big-tree`, a table each. `big-tree` is our own kin: it is the stranger who might really look like one of ours. The page shows each by itself. The weak ones' chairs move round from session to session.
- **Five strong strangers:** `small`, `second`, `bot`. `big-tree` doesn't sit here, because the limit is about strangers, and because the shield that the word takes away matters against those.
- **One weak one and four strong ones:** three tables of 18,000 hands (`formula` with `small`, `amateur` with `second`, `learned` with the outside bot). They stand on the page and decide nothing, they are played last, and nothing waits for them.
- **Five weak ones, a bot of the braver exam:** told less untold and nothing else. That difference is small and calm, and it is all that is new here. What the untold bot wins over today's best there is the braver exam's own question, answered with far more hands.

**How the noise was guessed.** From two sides, and the larger one was taken, with room above it.
- **The lab's page** (60,000 hands an arm at two weak ones, no thinking, `claude/mixed-pots-1`): a hand is off by 4.3 blinds at `formula` and `amateur` and 3.6 at `learned`, for A.
- **A practice here on the real files,** 2,400 hands a table, practice seeds, both told bots, thinking on. Only the spread and the clock were looked at. No mean was printed. Played with 50 play-outs a move, and reckoned here for the 20 of the exam.

| Table | A: a hand is off by | B | Moves that differ in 100 hands (A; B) | Core seconds a hand, one bot; two |
| --- | ---: | ---: | ---: | ---: |
| two `formula`, three `second` | 4.2 bb | 3.85 bb | 18.4; 19.2 | 0.73; 0.79 |
| two `amateur`, three `second` | 2.03 bb | 1.53 bb | 21.4; 22.5 | 0.99; 1.08 |
| two `learned`, three `second` | 4.36 bb | 2.2 bb | 18.6; 18.0 | 0.69; 0.75 |
| three `amateur`, two `small` | 2.26 bb | 2.42 bb | 35.2; 35.6 | 1.26; 1.42 |
| five `second` | 0.41 bb | 0.3 bb | 3.4; 3.5 | 0.59; 0.67 |
| five `formula`, told less untold | 1.61 bb | 2.04 bb | 52.4; 37.8 | 0.71; 1.00 |
| five `amateur`, told less untold | 1.36 bb | 1.65 bb | 19.8; 20.4 | 0.85; 1.19 |

**The same for the trial candidate with every new part at once,** 1,200 hands a table, 20 play-outs, the machine to itself:

| Table | Core seconds a hand | Planned for new council words only |
| --- | ---: | ---: |
| two `formula`, three `second` | 1.09 (0.72 with A's words alone) | 0.90 |
| two `amateur`, three `small` | 1.70 | 1.15 |
| three `learned`, two of the outside bot | 1.13 | 0.80 |
| five `small` | 0.62 | 0.60 |
| five `formula`, less today's best | 1.36 | 0.90 |
| five `amateur`, less today's best | 1.45 | 1.10 |

Loading the files takes 65 to 97 seconds before every piece, and isn't in these seconds. The hours at the top reckon with a tenth to a fifth on top of them.

The row with three `amateur` further up was timed beside another job, so it is a little slow. Eight sessions say little about rare loud hands, so the plan reckons with 4.5 to 5.0 at the mixed tables, 2.5 at five weak ones and 0.9 at the strong ones. The exam's errors come from its own rows, never from these.

**Everything that hangs on the words is measured once more on the day:** `told.py measure` plays ten tables on practice seeds with whoever was chosen, prints how far a hand is off, how many moves differ and the seconds a hand, never a mean, and writes noise and seconds into the settings before the commit. The noise only ever goes up.

**The ruler** is the braver exam's (`apart:NEW than OLD`): each bot plays its own sessions on the same cards, each move that differs is priced by playing on against the very people at the table, 20 times at tables with weak ones and 300 times among strong ones. Its proof is in [`../braver/PLAN.md`](../braver/PLAN.md), "The ruler".

**The new table.** `forks` knows `--table mixed:N:KIND:NAME` since this kit: N weak ones in chairs that move round, the strong one's name in the others. Tests in `engine/crates/exam/tests/forks.rs`: the plain chips and the ruler agree there to the last digit on small games, and the old tables give the same digits as main's engine before the change (`the_old_tables_stay_as_they_were`).

**The exam's look at itself:** a bot that is bad for certain must be refused at a mixed table; the ruler must agree with plain chips within 3 errors at two mixed tables and a strong one, and over all counted mixed and strong tables; the file under a second name must read exactly 0 everywhere; two parts are played twice, digit for digit, and one of them is a mixed one.

**Whose cards and people.** Deals 1,320,961 to 1,321,008, one seed for each kind of table. Weak players 1,316,740 in test 1 and 1,316,741 in test 2: no exam has judged on them. Practice 1,321,009 to 1,321,020 with the practice people. The sealed people play nowhere. All are in [`../../../seeds.json`](../../../seeds.json), `told-exam`.

## If today's best is B when the exam starts

The owner may make B of the braver exam (`trim-rise-0.02`, untold) our best bot before the first hand. Then everybody is held against B. It is one word in the settings: `"base": "B"` instead of `"today"`, before `told.py choose`. `choose` refuses a base that isn't our best bot in `app/play/bots.py`, whose frozen page isn't there or has other words (`../braver/FROZEN_BRAVER.md`; it isn't written yet), or whose lead isn't the one in the braver exam's rows.

| What hangs on it | With `today` | With `B` |
| --- | --- | --- |
| Whom each bot is held against, everywhere | [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) | B, untold |
| The sums over the bot without its thinking and over R+ | as measured | B's own lead over the bot of 27 December is added, with its error: -0.05 ± 0.05 among strangers, +35.89 ± 1.74 at `formula`, +7.70 ± 0.89 at `amateur`, +21.61 ± 1.27 at `learned`, 0 for both attackers |
| What a bot of the braver exam won untold at five weak ones | its lead there | A: what A won more than B on the same cards (+15.09 ± 1.69, +0.56 ± 0.92, +14.21 ± 1.34). B: nothing, it is the base |
| fcpa6's question | is it the very same bot as today's best? | is it the very same bot as B? |
| Hands a test at five weak ones | 15,000 / 50,100 / 15,000 (typed: 15,000 / 100,200 / 15,000) | **100,200 of each kind** |
| Hours on 20 / 18 / 17 / 16 machines, one bot of the braver exam | 3.3 / 3.7 / 3.9 / 4.1 | 4.5 / 5.0 / 5.3 / 5.6 |
| The same for a typed bot with new council words | 3.8 / 4.2 / 4.5 / 4.7 | 4.9 / 5.4 / 5.7 / 6.0 |

**Why more hands.** Today a bot comes to five weak ones with a lead of 8 to 50, and the limit of -2 is far away. B told against B untold has no lead: with the old hands and no loss at all it would pass about 6 times in 100, because the error alone is larger than the limit. With 100,200 a kind it passes 84 times in 100 if it wins clearly at the mixed tables and loses nothing at five weak ones, and 44 times if it loses 0.5 there.

**What stays hard, for whoever chooses** (`sizes.py`, a true gain of 12, 3 and 9 at the mixed tables, no loss from the word):

- **A told against B passes about 66 times in 100.** At five `amateur` A leads B by only 0.56 ± 0.92, and that error is the braver exam's. More hands here don't make it smaller.
- **A typed bot on B's words is the open one.** If a hand is off by 2.5 blinds at five weak ones, as B told and untold are, it is like B told. If it is off by 4.3 to 6.4, as a braver council against the bot of 27 December is, it passes about 6 times in 100 unless it truly wins there. Nobody knows which before `told.py measure` has printed it. The noise in the settings only goes up, so `sizes.py` then shows the worse case: look at the printed table.

The noise and the seconds are those measured against the bot of 27 December. `told.py measure` measures both anew against B.

## The chances of a pass

Made-up exams with these errors, read by the program that reads the real one (`sizes.py`), for one bot typed in. It is made to win 25, 4 and 15 over today's best at five of `formula`, `amateur` and `learned`. For a bot of the braver exam every chance is up to 2 points lower.

| The bot truly wins this much more at mixed tables (formula, amateur, learned) | Chance of a pass | What refuses it most often | Chance that the headline says CLEARLY BEHIND |
| --- | ---: | --- | ---: |
| +10, +0, +10 | 98% | five of amateur (1%) | 2% |
| +16, -3, +6 | 98% | five of amateur (1%) | 83% |
| +16, -5, +1 | 90% | no clear win (8%) | 100% |
| +5, +5, +5 | 98% | five of amateur (1%) | 0% |
| +7, +1, +7 | 98% | five of amateur (1%) | 0% |
| +4, +4, +4 | 90% | no clear win (8%) | 0% |
| +3, +3, +3 | 56% | no clear win (43%) | 0% |
| +2, +2, +2 | 13% | no clear win (87%) | 0% |
| +0, +0, +0 | 0% | no clear win (100%) | 9% |

| It loses this much more than today's best to each of three strong strangers | Chance of a pass | The word costs this much at five weak ones of each kind | Chance of a pass |
| ---: | ---: | ---: | ---: |
| 0.00 | 98% | 0.00 | 98% |
| 0.10 | 96% | 0.25 | 98% |
| 0.20 | 90% | 0.50 | 96% |
| 0.30 | 77% | 0.75 | 95% |
| 0.40 | 56% | 1.00 | 93% |
| 0.50 | 31% | 1.50 | 87% |
| 0.60 | 13% | 2.00 | 79% |
| 0.80 | 1% | 3.00 | 54% |
| 1.60 | 0% | 4.00 | 29% |

(The second table: with a true gain of 12, 3 and 9 at the mixed tables. Its right half: what is lost of those 25, 4 and 15.)

**The same for a true loss among strong strangers, in short: 0 passes 98 times in 100, 0.4 passes 56, 0.8 passes 1, 1.6 never.**

- **A true gain of 5 is seen about 19 times in 20.** What stops it then is luck elsewhere. A gain of 4 passes 9 times in 10, a gain of 3 about every second time, and no gain never.
- **`amateur` decides nothing alone, but it is never hidden.** If the bot truly loses 3 there and wins 16 beside `formula`, as the lab's page would have it for A, it passes, and the headline very likely says CLEARLY BEHIND beside the verdict.
- **Among strong strangers** a true loss of 0.2 passes 9 times in 10, 0.4 about every second time, 0.6 rarely.

## What the word may break, and which part would see it

| The harm | Would this exam see it? |
| --- | --- |
| **Among strong strangers a shield is gone.** Untold, a stranger who may be ours makes a hand up to 25 times as dear, so the council soon shuts. Told, only its gate and its hedge hold it back | **Yes:** the strong tables, and the strong seats of the mixed ones |
| **`amateur` at mixed tables.** In the lab A told was -2.6 ± 3.9 there and B told -4.8 ± 3.4 | **Yes, but it refuses nothing:** the page shows the figure, and the headline names a loss of 2 errors |
| **Weak tables:** the council opens sooner, on fewer notes | **Yes:** told less untold, or against today's best itself |
| **A second bot of ours at the table** | **No, and it can't.** The word is then wrong. On paper two told ones lose a cheat 31 an evening with A and 16 with B, and five lose him 96 and 58. A rule for whoever seats the bot has to prevent it, not an exam |
| **A cheat against one of ours, told** | **No.** Paper figures below; the owner's line decides |
| **Two or more weak kinds at one table; four weak ones of five** | **No.** One weak one of five is shown and decides nothing |
| **Fewer than six players, other stacks than 100 blinds** | **No** |
| **Strong strangers whose files the bot carries in its notes** | **No, on purpose:** who carries a file of a counted table isn't played |
| **The same people for more than 300 hands** | **No.** In the lab most was won after hand 100, so 300 hands should say too little rather than too much |

## The attackers: why nothing new is asked

The exams' attackers sit against **five** of ours. There the word would be wrong five times over, and nobody will ever say it there. So their old tables can't be asked about a told bot, except for one thing:

- **fcpa6 and wide-T know our file and nobody's notes.** They play without a history of the council's notes, so the council never opens against them. Told, untold and today's best are then one and the same bot to them. In the braver exam's practice both met the same bot to the last digit.
- **So a small part checks just that** (1,000 hands of fcpa6, among the first pieces that are played). The program only asks whether the two bots were the same: a yes or a no, no figure.
- **If it is the same bot,** what both attackers win from today's best stands in its own exam and stays as it is.
- **If he meets another bot,** the machines put both attackers in full on their list by themselves: 20,000 hands of fcpa6 and 8,000 of wide-T, as in the braver exam, with its limits. A new way of guessing cards on the river or another rule for the last 40 blinds may well do that.

**What would be new with one of ours at the table is a cheat:** somebody who plays badly until the council opens, and then strikes. No attacker of ours does that, and building one is a job of its own. There are paper figures (`SITS_ALONE.md`, part 4, on `claude/mixed-pots-1`), bb/100 that a perfect cheat takes from one of ours, told and rightly so:

| | Today's best, told | A told | B told | Today's best as it is |
| --- | ---: | ---: | ---: | ---: |
| An evening under one name | +8.3 | +17.0 | +1.7 | +4.1 |
| A new name every 17 hands | +3.9 | +7.2 | +0.7 | +3.9 |

They are an upper bound: at the table a live cheat got about half of what the paper says. **Nobody has struck one of ours alone among strong strangers yet,** where the word gives up its shield. That is the gap for the owner to know of before his line.

## What it costs

| Part | Core hours, one bot typed in | One from the braver exam | Two from there |
| --- | ---: | ---: | ---: |
| mixed | 133.9 | 133.9 | 145.6 |
| strong | 50.1 | 50.1 | 58.5 |
| weak | 76.2 | 37.5 | 50.1 |
| looks at itself | 3.0 | 3.0 | 3.2 |
| one weak one, only shown | 14.2 | 14.2 | 15.5 |
| **all** | **277** | **239** | **273** |
| both attackers in full, only if fcpa6 meets another bot | 52.2 | 52.2 | 78.3 |

The seconds a hand were measured on a free machine with the real files, with up to a tenth or two on top. The table is for a bot with new council words only: one with every new part at once needs 400 to 436 core hours. A carried file and a guess more make a bot slower, so the day's `measure` has the last word.

## Until nothing is missing

- **Every machine has a share of its own,** cut into pieces of about ten minutes, at most 15 as reckoned.
- **Whoever is through looks at the branches of all others.** Beside the rows of each lies a small list: which pieces are there, which one it is playing, how fast its tables really are. Only the lists are fetched, never a row.
- **It takes a piece from the machine that owes the most minutes,** the one which that machine would reach last, says so on its own branch, plays it and pushes. Again and again, until nothing is missing.
- **A machine that dies** owes the most after a while, so the others take its pieces over. What somebody says he is playing counts for an hour.
- **Two that play the same piece** do no harm: the rows have to be the same, and the reader holds them against each other.
- **A piece whose file a machine lacks** goes to one that has it. So at least two machines should hold each file.
- **A piece that crashes twice on a machine** is left to others, and after two machines nobody tries it again. The headline names it.

## Trade-offs (the owner's four safeguards)

1. **Errors at the mixed tables** are larger than a small gain needs. A true gain of 3 is often missed. Nothing false gets through more often. Cost to play: none.
2. **`big-tree` left out of the five strong ones.** If the word costs something against our own kin alone, only the mixed tables show it. Expected cost below 0.2 bb/100: untold, the council never opened against it in the practice.
3. **For a bot of the braver exam, told less untold instead of told less today's best at five weak ones.** It leans on the braver exam's figures, played on other cards. Both errors are in the sum, so nothing is hidden.
4. **No second count of the ruler (`check-direct`)** as in the braver exam: the same ruler with the same thinking is judged there. The comparison with plain chips stays.
5. **A move that differs is played on 20 times** at tables with weak ones, 50 times in the braver exam. In the practice more than half of the hours at five weak ones went into these play-outs. With 20 a hand there takes 0.6 of the time, and its error grows by at most a fifth. The mean stays the same. Cost to play: none.
6. **At five weak ones a typed bot has fewer hands than in the braver exam** (45,000 a test at `formula`, 30,000 at `learned` and 19,800 at `amateur` less). It is enough only for a bot that wins clearly there. One that merely draws level with today's best at `amateur` would be refused 7 times in 10. Cost to play: none, it errs on the safe side.
7. **Not measured, so over the line of 2 bb/100 by the rule on unknown costs: the cheat.** That is why a pass isn't an adoption.

**The free check before:** the lab's page for all five weak kinds, and `told_real.sh` on the real file if the manager wants it first. **Coverage:** three weak kinds, two mixtures, four strong files, one attacker. **Review:** not asked for, nothing is paid.

## Files, and what has to be delivered

| File | Machines of 18, one bot | Two bots |
| --- | --- | --- |
| the outside bot's (`bot`) | 1 to 5 | 1 to 4 |
| `second` | 5 to 9 | 4 to 8 |
| `small` | 9 to 13 | 8 to 12 |
| `big-tree` | 13 to 15 | 12 to 15 |
| `five` alone, with its mend | 16 to 18 | 16 to 18 |

The table was cut for bots of the braver exam. `told.py machines 18` prints it for whoever was chosen. **A file that a typed bot carries is needed on every machine.** A machine that helps takes only pieces whose files it has.

- **`five` and its mend** lie on every machine that played the braver exam. The table above says who needs what else, by number. **The numbers are free to give out:** let the machines that hold a stranger from the braver exam take the numbers that need it.
- `small` 0.4 GB, `second` in its small form 0.42 GB, `big-tree` 1 GB. The outside bot's file (4.2 GB) needs no delivery: the machine makes it itself in about 50 minutes (`docs/research/runs/outside_bot/small/get.sh`).
- A machine without a file plays what it can, says what waits, and the same start line goes on when the file has come.

## On the day

With `J=docs/research/runs/exam/told`, from the repository's root:

1. **Who sits.** A typed bot: write its entry into `settings.json` under `typed` (one line for each key of the settings), then `python3 $J/told.py choose NAME`. A bot of the braver exam: when that exam's rows are all there and its page is read, `python3 $J/told.py choose A`. Both at once: `choose A NAME`.
2. `python3 $J/told.py names` prints the bots word for word. Look at them.
3. On a machine with all files and a built engine: `python3 $J/told.py measure` (about an hour). It writes noise and seconds into the settings. `sizes.py` (with `PRACTICE=1 SMALL=99999`) then says what they do to the errors.
4. `python3 -m pytest tools/exam/tests/test_told.py`, then commit and push. **From here on no rule, limit or size changes.**
5. `python3 $J/told.py machines 18` shows who needs which file. `python3 $J/told.py start COMMIT BRANCH BRANCH ...` prints the one text for all machines, with every machine's branch in the order of the numbers. Each gets its number and nothing else.
6. Each machine builds, checks its files, plays detached, pushes its rows unread every 20 minutes, and then helps until nothing is missing. The same line goes on after a stop. `python3 $J/told.py collect BRANCH BRANCH ...` fetches the rows and says what is missing, with the command that plays it.
7. When it says `nothing is missing`: commit `rows/`, then once `python3 $J/told.py read > $J/RESULTS.md`.

## Tried here

Everything on 30 December 2026, on one machine with 4 cores that holds all the real files, on practice seeds.

- **The kit in miniature, 05:59 to 07:10 UTC, still with fixed second shares:** two pretended machines, both bots, the real files, 2 sessions of 40 hands a part, a local repository in place of GitHub. All 66 parts were played and pushed, both headlines came (`TOLD EXAM, PRACTICE, MACHINE 1 OF 2: ALL ITS ROWS ARE THERE`), and both went on with the other one's share. `collect` said `nothing is missing`, and the page came out whole for both bots. On so few hands it says that the exam says nothing, as it must.
- **Who played twice:** sessions that both machines had played were the same in both, and so were the two parts that are played again on purpose.
- **A crash:** machine 1 was killed hard, its folder and checkout deleted. The same line took back the 13 parts that it had pushed, played none of them again and went on. One of the two branches was an old one: it was joined as history alone, without force.
- **One bot or two:** A's rows are the same to the last digit with B beside it and without (a mixed table, five weak ones, five strangers).
- **fcpa6 met one and the same bot** in his 40 hands.
- **The counted way itself,** in a copy with both bots chosen by hand and no bot files on the machine: machine 17 of 18 built its engine, let its parts wait, played no hand and pushed the headline that says so.
- **The old tables are the old tables:** main's engine and this one gave the same rows to the last digit on the real files (five `formula`, five `small`), and the engine's tests pin it on small games (`cargo test --release -p exam --test forks`, 46 passed).
- **The ruler at mixed tables,** a bot that is bad for certain or merely another one, a million hands a table, no council: the ruler and the plain chips were 0.63 ± 0.72 bb/100 apart at `check-bad` and 1.41 ± 0.66 at `check-mixed`. That second one is 2.1 errors, so 1.6 million fresh hands were played at the same table: 0.06 ± 0.54 apart. `check-strong` was not played whole; the braver exam's rehearsals cover strong tables.
- **A typed bot and the shared work, 08:33 to 09:00 UTC:** three pretended machines, real files, 2 sessions of 40 hands a part, fewer tables, and one candidate that was typed in with everything at once: A's council, `shared=off`, a carried file as `stranger=` (a lab file that sits nowhere), the council's guess on the river and `unless=lost`. The third machine was killed hard in the middle of a piece and never came back. The other two saw its list, waited until its word had run out, played everything that it had not pushed, and ended by themselves. `collect` said `nothing is missing`, and the page came out whole with the bot's parts and name. One of them ended with `THROUGH` instead of `NOTHING IS MISSING`, because a piece that is only shown was still being played: repaired, and such a piece no longer counts.
- **The examiner's file:** the same candidate with `big-tree` as its carried file was refused by every command that was asked (`machines`, `machine`, `free`, `closed`, `start`).
- **`unless=lost` belongs to the thinking,** not to the council: `|over:{SEARCH}&unless=lost@...`. In the council's words the engine refuses it.
- **The lists over the real way to GitHub:** a branch comes in half a second, without its files, and one small file in a third of a second.
- **Whole nights on paper** (`test_told.py`): six machines, `formula` four times as slow as reckoned and one machine half as fast: all are through within 90 minutes of each other. Two machines that die, or a file that only two machines have: nothing is missing at the end. With 18 machines and both attackers in full it stays below 5 hours, as reckoned.
- **The reader** (`tools/exam/tests/test_told.py`, 61 tests): a made-up win passes, a made-up tie doesn't, each broken limit is named and refuses a clear win, a missing row or another engine leaves the page without a verdict, two bots are read as if each sat alone, `choose` reads the verdict out of made-up rows of the braver exam and refuses who didn't pass, a typed bot that is typed wrong is refused with the reason, and every number of machines plays every session once.
- **Not tried:** a counted hand, of course, a real night on 18 machines, and the full attackers dealt out in a rehearsal, because fcpa6 met one and the same bot there (on paper and in the reader's tests they are). The outside bot's file wasn't made anew, it lay here.
