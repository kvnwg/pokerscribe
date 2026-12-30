# The told exam: our best bot, told that nobody else at the table is one of ours

**Status: CLOSED, 30 December 2026, 20:25 UTC, and playing.** Who sits, how many hands, and what was known by then stand at the end: "The day itself". From that commit on no rule, limit or size changes, and nobody opens a row before all are there.

**Today's best bot is B of the braver exam since 10:54 UTC on 30 December** ([`../braver/FROZEN_BRAVER.md`](../braver/FROZEN_BRAVER.md)): the careful council `trim-rise-0.02`, untold. Everybody here is held against it. "The bot before" is that of 27 December ([`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md)).

**Like you're five.** Our helper saves its tricks up, because some of the others at the table might be its own brothers, and a thief could then rob all of them at once. At a real table there are no brothers, and whoever sits the robot down knows that. So we tell it: you are alone. Without the thinking it then wins about 12 blinds in 100 hands more at tables where weak and strong players sit together. This exam asks whether that is true of the real bot, and whether it stays as good as before where only strong ones sit.

**The price:** $0 on free machines with 4 cores.

| Free machines | One bot typed in, new council words or a carried file | The same with every new part at once | B or A of the braver exam, told | Two bots on the same cards |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 4.9 hours | 6.9 to 7.4 hours | 4.5 hours | 6.5 hours |
| 18 | 5.4 hours | 7.7 to 8.2 hours | 5.0 hours | 7.1 hours |
| 17 | 5.7 hours | 8.1 to 8.7 hours | 5.3 hours | 7.6 hours |
| 16 | 6.0 hours | 8.6 to 9.2 hours | 5.6 hours | 8.0 hours |

**A bot with everything new in it is slower:** with a carried file in its notes, the guess on the river and `unless=lost` together, playing on after a move that differs costs three times as much (0.62 core seconds a hand instead of 0.21, two `formula` beside `second`). **On 18 machines a typed bot is over the five hours of the order, and with every new part far over.** By itself the guess on the river costs 0.26 and the carried file 0.25, so what is left as the slow part is `unless=lost`, or all three together; `unless=lost` by itself wasn't timed. Nothing was cut for it: that is the manager's to decide before the first hand.

If fcpa6 meets another bot than today's best, that is than B, both attackers are played in full, and that is 0.7 hours more on 18 machines (1.1 with two bots).
From the start line to the last row, half an hour of building included. `forms.txt` names in this page: **A** is `lent-rise-0.02`, **B** is `trim-rise-0.02`.

## Who sits

| | Today's best: B, untold | A told | B told |
| --- | --- | --- | --- |
| File, mend, thinking | `five`, its mend for very big raises, `D`'s thinking on every street after the flop | the same | the same |
| Council's words | B's words of the braver exam | A's words of the braver exam and `&shared=off` | B's words and `&shared=off` |

- Today's best is [`../braver/FROZEN_BRAVER.md`](../braver/FROZEN_BRAVER.md) to the letter. It stands in the settings as `"base": "B"` ("The base").
- **A bot of the braver exam ([`../braver/`](../braver/))** sits here only if it passed there. `told.py choose A` (or `B`, or `A B`) reads that exam's verdict with its own program and refuses who didn't pass. Its words come from there, so nobody types them.
- **Any other bot is typed into the settings** (next part) and sits with `told.py choose NAME`, alone or beside one of those.
- **`shared=off` is an old word of the engine.** The council then counts only itself. A hand costs 0.19 blinds from the first one on, and the whole 60 blinds of trust are there. Without the word, three strangers who may be ours make a hand 16 times as dear. The gate and the hedge stay as they are.
- Nobody at the table can fake the word: whoever seats the bot says it. **With a second bot of ours at the table it must never be said.**

## A bot that is typed in

It never sat in the braver exam, so three things are different for it:

1. **At five weak ones it plays against today's best itself,** with hands of its own (100,200 a test of each kind). No figure of another exam is added.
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
- **A bot that isn't told** can sit here too, alone or beside a told one, if its entry says `"told": false`. Then none of `shared=`, `door=`, `upper=`, `fits=`, `shout=`, `clean=` may stand in its name, and three things are different: its page doesn't ask for the owner's line about a cheat and says that it may sit wherever today's best may (both only if its price, credit and count of who may share them are today's best's own: `pays`, `credit`, `copies`, `counts`, `lent`, `debts`, `bold`, `sure`, `rise`, `opens`; and only if it neither plans ahead nor lets our own file be a plan, which makes an open hand worth more: `ahead`, `trust`, `plans`), and one more win counts (the rule, line 1). This part was written on 30 December at 15:40 UTC, and the words in brackets at 16:01 and 17:00, before any counted hand. If two bots sit and it is one that has to wait for the owner's line, it waits for a line of its own: `"somebody who fakes weakness": {"NAME": {"holds": true, "said": "..."}}`.
- **An empty chair:** the engine lays a folding doll on it by itself. All tables here have six players, so nothing of it is asked here. The same holds for other stacks than 100 blinds.

## The rule, written before any counted hand

1. **A clear win at the mixed tables:** 2.5 errors over today's best in test 1, and 2.5 again in test 2 on fresh deals and fresh people. All 24 mixed tables count the same.
   **For a bot that isn't told a clear win at five weak ones is enough too:** the three kinds together, 2.5 errors in test 1 and again in test 2. That is the second question of every exam before this one; for a told bot it isn't, because the word is there for mixed tables.
2. **A loss at one kind of mixed table stands in the headline.** If the bot is 2 errors behind today's best, both tests together, with two weak ones, with three, or beside one of the weak kinds, a pass reads "CLEARLY BEHIND AT MIXED TABLES ..." and names it. It refuses nothing, because the order names no such limit. The owner sees it before he decides. *Whoever wants a limit there has to say so before the first hand.*
3. **Among five strong strangers** not 0.75 worse, error included (1.96 errors), the three strangers together. The limit holds against today's best, against the bot before without its thinking, and against the fixed file R+, as in every exam of a bot that thinks. In the last two sums B's own lead over the bot before is added, with its error.
4. **Among five weak ones** no kind 2 worse, error included, against the three bots of line 3. For a typed bot that is what it wins more than today's best, played here. For a bot of the braver exam it is a sum: told less the same bot untold, played here, and what the untold bot won there over today's best in its own exam: nothing for B, which is today's best itself, and for A what it won more than B on the same cards. What the word alone costs then stands beside it and decides nothing by itself.
5. **The attackers.** If fcpa6 meets one and the same bot in 1,000 hands, to the last digit, neither attacker is asked again. If he meets another one, both are played in full, with the braver exam's hands and limits: fcpa6 at most 5 more than from B, and than from the bot before without its thinking; wide-T at most 20 more than from the fixed file, error included (see "The attackers").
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
| five of formula, told less untold | 100,200 | 2.50 bb | 0.79 | 0.56 |
| five of amateur, told less untold | 100,200 | 2.50 bb | 0.79 | 0.56 |
| five of learned, told less untold | 100,200 | 2.50 bb | 0.79 | 0.56 |
| *typed bot:* five of formula, less today's best | 100,200 | 3.00 bb | 0.95 | 0.67 |
| *typed bot:* five of amateur, less today's best | 100,200 | 3.00 bb | 0.95 | 0.67 |
| *typed bot:* five of learned, less today's best | 100,200 | 3.00 bb | 0.95 | 0.67 |
| *only shown:* one weak one of five, three tables | 54,000 in all | 4.5 to 5.0 bb | | 2.0 |

- **Mixed tables:** two and three weak ones of five. The weak ones are `formula`, `amateur` or `learned`, one kind a table, new people every 300 hands. The strong ones are all `small`, all `second`, all the outside bot (`bot`) or all `big-tree`, a table each. `big-tree` is our own kin: it is the stranger who might really look like one of ours. The page shows each by itself. The weak ones' chairs move round from session to session.
- **Five strong strangers:** `small`, `second`, `bot`. `big-tree` doesn't sit here, because the limit is about strangers, and because the shield that the word takes away matters against those.
- **One weak one and four strong ones:** three tables of 18,000 hands (`formula` with `small`, `amateur` with `second`, `learned` with the outside bot). They stand on the page and decide nothing, they are played last, and nothing waits for them.
- **Five weak ones, a bot of the braver exam:** told less untold and nothing else. That difference is small and calm, and it is all that is new here. What A won untold over B there is the braver exam's own question, answered with far more hands.
- **Why 100,200 hands of each kind at five weak ones:** the plan had 15,000 at `formula` and `learned` while a new bot came there with a lead of 8 to 50 over the bot before. Against B there is no lead to begin with. With the old hands B told would pass about 6 times in 100 even if the word cost nothing, because the error alone is larger than the limit.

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

**For a typed bot against B at five weak ones the plan reckons with 3.0 blinds a hand:** B told less untold was off by 1.65 to 2.04 in this practice, and a third answer in the notes may add to it. Nobody has measured that. If it carries A's words instead of B's, take 4.5 to 6. `told.py measure` prints the true figure before the start.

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

**One thing in the ruler is new (30 December, before the first hand): fewer questions.** At each decision it asks both bots what they would do with every hand that they could hold, about a thousand, so that our own luck with the cards falls out. A bot that plans its next moves needs nearly all its time for these answers: a whole evening at five weak ones would take more than an hour of one core. Now it asks about one part of the hands, the part in which the dealt one lies (`--own-parts`). At tables with strong strangers and weak ones the 169 starting hands stand in a row (pairs, suited, not suited, each from the highest down) and are given out like cards into 4 parts. At five weak ones the ruler asks about the dealt hand alone (1,326 parts, one for every hand there is). The parts are fixed before a card is dealt, so once it is known in which of them ours lies, every hand of that part is as likely as before: **the mean is exactly the same, and so is every chip, move and pot.** Only the noise can grow. The engine's test (`a_part_of_our_own_hands_says_the_same_with_fewer_questions`, 45,000 hands at each of four kinds of tables) sees it: in 4 parts not at all, with the dealt hand alone 1.6 times as much, which five weak ones can bear, where the errors are small beside what is asked. On the real file, the same evening of 300 hands at five `formula`, core seconds: 2,223 in 13 parts, 781 in 169, 653 with the dealt hand alone, the same chips to the last digit. Since the evening planning itself takes half the time (`claude/council-judge-1`, every move and every sum the same to the last digit): 401. The strong tables and the attackers are asked about every hand, as before.

*Written after the start, 20:32 UTC, before any row was opened; it changes no rule. The kit's keeper held the new form against his own checks ([`fewer_questions/README.md`](fewer_questions/README.md)): sound. Two things he asks to be said here. (1) "Exactly the same mean" is a word too strong in whole rivers, where lines rarer than 0.2% are played on by the file and how rare a line is hangs on the part: on 69 real rivers that moves a river by 0.02 ± 0.02 chips, far below 0.01 bb/100. (2) The three check tables below don't try the new form, because their bot is one bot in a chair and not two. At the mixed tables the counted hands try it themselves (the ruler and the plain chips side by side); at five weak ones nothing in the exam's look at itself does. So the ruler and the plain chips will stand side by side for each weak kind on the results' page too. That is for the reader's eyes and decides nothing.*

**The new table.** `forks` knows `--table mixed:N:KIND:NAME` since this kit: N weak ones in chairs that move round, the strong one's name in the others. Tests in `engine/crates/exam/tests/forks.rs`: the plain chips and the ruler agree there to the last digit on small games, and the old tables give the same digits as main's engine before the change (`the_old_tables_stay_as_they_were`).

**The exam's look at itself:** a bot that is bad for certain must be refused at a mixed table; the ruler must agree with plain chips within 3 errors at two mixed tables and a strong one, and over all counted mixed and strong tables; the file under a second name must read exactly 0 everywhere; two parts are played twice, digit for digit, and one of them is a mixed one.

**Whose cards and people.** Deals 1,320,961 to 1,321,008, one seed for each kind of table. Weak players 1,316,740 in test 1 and 1,316,741 in test 2: no exam has judged on them. Practice 1,321,009 to 1,321,020 with the practice people. The sealed people play nowhere. All are in [`../../../seeds.json`](../../../seeds.json), `told-exam`.

## The base

Whom everybody is held against is one word in the settings: `"base": "B"`, or `"today"` for the bot before (the name is from the time when that was today's). `told.py choose` refuses a base that isn't our best bot in `app/play/bots.py`, whose frozen page isn't there or has other words, or whose lead isn't the one in the braver exam's rows.

| What hangs on it | With `B` | With `today` |
| --- | --- | --- |
| Whom each bot is held against | [`../braver/FROZEN_BRAVER.md`](../braver/FROZEN_BRAVER.md) | [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) |
| The sums over the bot before without its thinking and over R+ | B's own lead over the bot before is added, with its error: -0.05 ± 0.05 among strangers, +35.89 ± 1.74 at `formula`, +7.70 ± 0.89 at `amateur`, +21.61 ± 1.27 at `learned`, 0 for both attackers | as measured |
| What a bot of the braver exam won untold at five weak ones | A: what it won more than B on the same cards (+15.09 ± 1.69, +0.56 ± 0.92, +14.21 ± 1.34). B: nothing | its lead there |
| fcpa6's question | is it the very same bot as B? | is it the very same bot as the one before? |
| Hands a test at five weak ones | 100,200 of each kind | 15,000 / 50,100 / 15,000 (typed: 15,000 / 100,200 / 15,000) |
| One bot of the braver exam on 18 machines; a typed one | 5.0; 5.4 hours | 3.7; 4.2 hours |

## The chances of a pass

Made-up exams with these errors, read by the program that reads the real one (`sizes.py`), for one bot typed in, held against B. It is made to win **nothing** over B at five weak ones: the hard case.

| The bot truly wins this much more at mixed tables (formula, amateur, learned) | Chance of a pass | What refuses it most often | Chance that the headline says CLEARLY BEHIND |
| --- | ---: | --- | ---: |
| +13, +10, +11 | 60% | five of amateur (16%) | 0% |
| +10, +0, +10 | 60% | five of amateur (16%) | 2% |
| +16, -3, +6 | 60% | five of amateur (16%) | 83% |
| +16, -5, +1 | 55% | five of amateur (16%) | 100% |
| +5, +5, +5 | 60% | five of amateur (16%) | 0% |
| +7, +1, +7 | 60% | five of amateur (16%) | 0% |
| +4, +4, +4 | 55% | five of amateur (16%) | 0% |
| +3, +3, +3 | 35% | no clear win (43%) | 0% |
| +2, +2, +2 | 8% | no clear win (87%) | 0% |
| +0, +0, +0 | 0% | no clear win (100%) | 9% |

| It loses this much more than today's best to each of three strong strangers | Chance of a pass | The word costs this much at five weak ones of each kind | Chance of a pass |
| ---: | ---: | ---: | ---: |
| 0.00 | 60% | 0.00 | 60% |
| 0.10 | 59% | 0.25 | 41% |
| 0.20 | 56% | 0.50 | 23% |
| 0.30 | 47% | 0.75 | 10% |
| 0.40 | 35% | 1.00 | 4% |
| 0.50 | 19% | 1.50 | 0% |
| 0.60 | 8% | 2.00 | 0% |
| 0.80 | 1% | 3.00 | 0% |
| 1.60 | 0% | 4.00 | 0% |

(The second table: with a true gain of 13, 10 and 11 at the mixed tables. That is what the told form won over B untold on the real file without the thinking, all five kinds together +11.81 ± 0.83: [`SITS_ALONE.md`](../../council/alone/SITS_ALONE.md), part 7. Its line of 0.20 is what the form lost there among five strangers, -0.18 ± 0.12.)

**What decides is not the mixed tables but the five weak ones.** The gain seen without the thinking is twice what the exam needs. But three kinds have to be shown not to be 2 worse, error included:

| It truly wins this much more than B at five weak ones of each kind (13, 10, 11 at the mixed tables, 0.18 lost among strangers) | 0 | 0.5 | 1 | 2 |
| --- | ---: | ---: | ---: | ---: |
| Chance of a pass | 57% | 83% | 92% | 93% |

- **The council opens sooner when it is told, so a small gain there is likely,** but no table of the thinking bot has shown it.
- **B told alone** (2.5 blinds a hand) passes 84 times in 100 with no gain there. **A told** passes about 65 times: at five `amateur` it leads B by only 0.56 ± 0.92, and that error is the braver exam's, so more hands here don't make it smaller.
- **A true gain of 5 at the mixed tables is seen there about 19 times in 20,** a gain of 4 about 9 times in 10, a gain of 3 about every second time, and no gain never.
- **`amateur` decides nothing alone, but it is never hidden.** If the bot truly loses 3 there and wins 16 beside `formula`, as the lab's page would have it for A, that alone stops nothing, and the headline very likely says CLEARLY BEHIND beside the verdict.
- **Among strong strangers** a true loss of 0.2 hardly lowers the chance, 0.4 nearly halves it, 0.6 rarely passes.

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

- **fcpa6 and wide-T know our file and nobody's notes.** They play without a history of the council's notes, so the council never opens against them. Told and untold, B and the bot before are then one and the same bot to them. In the braver exam's practice both met the same bot to the last digit.
- **So a small part checks just that** (1,000 hands of fcpa6, among the first pieces that are played). The program only asks whether the two bots were the same: a yes or a no, no figure.
- **If it is the same bot,** what both attackers win from B stands in its own exam (no more than from the bot before, to the last digit) and stays as it is.
- **If he meets another bot,** the machines put both attackers in full on their list by themselves: 20,000 hands of fcpa6 and 8,000 of wide-T, as in the braver exam, with its limits. A new way of guessing cards on the river or another rule for the last 40 blinds may well do that.

**What would be new with one of ours at the table is a cheat:** somebody who plays badly until the council opens, and then strikes. No attacker of ours does that, and building one is a job of its own. There are paper figures (`SITS_ALONE.md`, part 4, on `claude/mixed-pots-1`), bb/100 that a perfect cheat takes from one of ours, told and rightly so:

| | The bot before, told | A told | B told | The bot before as it is |
| --- | ---: | ---: | ---: | ---: |
| An evening under one name | +8.3 | +17.0 | +1.7 | +4.1 |
| A new name every 17 hands | +3.9 | +7.2 | +0.7 | +3.9 |

They are an upper bound: at the table a live cheat got about half of what the paper says. **Nobody has struck one of ours alone among strong strangers yet,** where the word gives up its shield. That is the gap for the owner to know of before his line.

## What it costs

| Part | Core hours, one bot typed in | B or A told | A typed one and B told |
| --- | ---: | ---: | ---: |
| mixed | 133.9 | 133.9 | 145.6 |
| strong | 50.1 | 50.1 | 58.5 |
| weak | 161.4 | 133.6 | 267.2 |
| looks at itself | 3.0 | 3.0 | 3.2 |
| one weak one, only shown | 14.2 | 14.2 | 15.5 |
| **all** | **363** | **335** | **490** |
| both attackers in full, only if fcpa6 meets another bot | 52.2 | 52.2 | 78.3 |

The seconds a hand were measured on a free machine with the real files, with up to a tenth or two on top. The table is for a bot with new council words only: one with every new part at once needs about 530 to 565 core hours (reckoned from its practice, not measured whole). A carried file and a guess more make a bot slower, so the day's `measure` has the last word.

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
3. **For a bot of the braver exam, told less untold instead of told less today's best at five weak ones.** For B the two are the same. For A it leans on the braver exam's figures, played on other cards. Both errors are in the sum, so nothing is hidden.
4. **No second count of the ruler (`check-direct`)** as in the braver exam: the same ruler with the same thinking is judged there. The comparison with plain chips stays.
5. **A move that differs is played on 20 times** at tables with weak ones, 50 times in the braver exam. In the practice more than half of the hours at five weak ones went into these play-outs. With 20 a hand there takes 0.6 of the time, and its error grows by at most a fifth. The mean stays the same. Cost to play: none.
6. **At five weak ones a typed bot that merely draws level with B** is refused about 4 times in 10, although nothing is wrong with it. More hands would help and cost hours: 100,200 more a kind and test are about 2.2 hours on 18 machines. Cost to play: none, it errs on the safe side.
7. **Not measured, so over the line of 2 bb/100 by the rule on unknown costs: the cheat.** That is why a pass isn't an adoption.

**The free check before:** the lab's page for all five weak kinds, and `told_real.sh` on the real file, at strong and at mixed tables (`SITS_ALONE.md`, parts 6 and 7). **Coverage:** three weak kinds, two mixtures, four strong files, one attacker. **Review:** not asked for, nothing is paid.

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

## A second exam behind it

Two bots that plan ahead don't fit into one night together. So the second one, `safe`, gets an exam of its own behind the first, with the same kit, on the same machines and the same cards. `EXAM=safe` in front of any command means that exam. Without the word nothing is different.

| | The first exam | `EXAM=safe` |
| --- | --- | --- |
| Settings | `settings.json` | `settings-safe.json` |
| Rows, and where a machine works | `rows/`, `~/told-exam` | `rows-safe/`, `~/told-exam-safe` |
| Headlines | `TOLD EXAM, MACHINE 3 OF 18: ...` | `TOLD EXAM, safe: MACHINE 3 OF 18: ...` |
| Start text and line | [`START.md`](START.md) | [`START_SECOND.md`](START_SECOND.md), [`second.sh`](second.sh) |

**On the day:** once the first exam's bot is chosen, `EXAM=safe python3 $J/told.py second` writes `settings-safe.json` (the same cards, sizes and limits, nobody chosen, the first bot among the tries before). Then `EXAM=safe python3 $J/told.py choose safe`, the tests, one commit, and `EXAM=safe python3 $J/told.py start COMMIT BRANCH ...` with the branches in the same order. At the end `EXAM=safe python3 $J/told.py collect BRANCH ...`, and `EXAM=safe python3 $J/told.py read > $J/RESULTS_SAFE.md`.

- **Everything about it is fixed and committed before anybody reads a row of the first one.** It is judged by the same rule, by itself, whatever the first one says.
- **Never both at once on a machine.** The line may be given early. It waits until the first exam's last headline is pushed there. If the first one stopped before its end, it waits an hour for somebody to bring it back.
- **It never touches the checkout that the first one plays from,** and it leaves the first one's rows on the branch exactly as they were pushed.
- **No row of one is taken for the other's:** other folders, other settings in every row's head, and the lists of the machines are compared by them.
- **What the same cards mean:** the two bots can be compared closely, and their luck is the same luck. Two passes aren't two independent proofs.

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

## The day itself

30 December 2026, written at 20:25 UTC, before the first counted hand.

**Who sits: `next`, alone.** `safe` has an exam of its own behind it (`EXAM=safe`, `settings-safe.json`), with the same tables, cards, hands and rule. It is played at once if `next` doesn't pass, or if the owner doesn't want to say how much a cheat may take from a bot that is told, and otherwise when machines are free: a bot that is told may sit only where no second one of ours does, so at every other table of ours `safe` would be the better one. Everything about both is fixed here, before the first hand of either, and whatever `next`'s page says, not a letter of `safe` changes after it: a changed bot would be a new one, with cards of its own. Each is held against today's best bot (B, untold) and read by itself, once, when its own rows are whole. (Until 18:15 UTC both were to sit side by side. Then a practice table showed what planning costs, see "Hands". One after the other brings the first answer in half the time.)

- **`next`: B told that it sits alone,** behind a lock against cheats, and it plans ahead.
- **`safe`: B as it is, not told,** and it plans ahead, too. Its doors are B's to the letter, so it sits wherever B may sit.
- Both plan ahead only against people whom one of our kinds of weak players explains. Against anybody else each of them moves as it does without planning.
- **Neither is adopted by a pass alone:** an open hand is worth more to somebody who only pretends to be weak if our bot plans ahead in it, so both wait for the owner's word on what a cheat may take (below).

| Part | `next` | `safe` | What spoke for it, before this exam |
| --- | --- | --- | --- |
| Told that it sits alone (`shared=off`) | yes | no | +10.9 ± 0.8 bb/100 at real mixed tables over the bot before, +11.8 ± 0.8 over B, -0.05 ± 0.17 among strong strangers, all without the thinking and with `rise=0.04` ([`SITS_ALONE.md`](../../council/alone/SITS_ALONE.md), parts 6 and 7) |
| A second door (`door=0.02`): wherever B's own council would be open, this one is too | yes | is B's | With it the told form is open in 3.7 ± 0.3 hands of 100 more than B at five weak ones, not in fewer, and wins +1.9 ± 1.3 more there (304 evenings, [`FIVE_NEXT.md`](FIVE_NEXT.md)) |
| **A lock (`fits=10:0.2`)**: the told door is shut to whoever none of our four kinds of weak models explains, that is by more than 10 bits of surprise and 0.2 a hand over what the best of them expected | yes | no need | These figures are from 10 + 0.3, the loosest line; the one that sits is tighter, by the rule about the strikes below, and keeps 99% of the told door's gain at the exam's three kinds and 57% in place of 66% at copies of real people. It costs nothing at the exam's three kinds and about a third of the gain at copies of real people; really played at all 16 mixed tables the told form wins +13.3 ± 1.7 over B behind it (192 evenings, before the cap). The cheat who grabs all he can keeps +0.1 an evening ([`upper/`](../../council/alone/told_cheat/upper/README.md)) |
| **A cap (`shout=1`, `rise=0`)**: at the told door no single hand may say more than 1 for "not like us" (the logarithm of the odds), and the line is 2.94 all evening | yes | no need | Without it a strong player who limps now and then, only to look unlike us, keeps the told door open all evening: +8.2 ± 2.1 for him, more than from B (5 allowed). With it +3.2 ± 2.4, and he pays more for his limps than that. It costs us 1.0 ± 0.6 at mixed tables ([`third/`](../../council/alone/told_cheat/third/README.md)). Found and built this afternoon |
| **Planning ahead (`ahead=12:2`)**: when the council tries out a move against weak players, it asks itself again at every later move of its own what it would do then, in place of going on by a simple rule | yes | yes | +33.1 ± 2.5 at five weak ones over B's council, on the real file, in 520 evenings ([`PLANNING_BUILD.md`](../../council/rest/PLANNING_BUILD.md)). At mixed tables it brings far less: +5.8 ± 2.6 on top of the told form, +1.8 ± 1.1 on top of B (128 evenings each, lab files, no gate; [`planning_mixed/`](../../council/alone/told_cheat/planning_mixed/README.md)) |
| **Only against whom it is meant for (`trust=10:R`)**: it plans ahead while one of our four kinds of weak models explains everybody still in, counted as for the lock, and nobody of them has just come | `10:0.2` | `10:0.15` | Seen at 10 + 0.3, the loosest line; which one sits in each form is chosen by the rule about the strikes below. It costs nothing that shows: at copies of real people planning brings +20.6 ± 6.2 with it and +19.2 ± 5.9 without, on the same 64 evenings (real file, read at 18:51 UTC, no gate). The exam's three kinds are explained in nearly every hand ([`PLANNING.md`](PLANNING.md)) |
| The council's guess of the others' cards on the river | yes | yes | +0.13 ± 0.04 at five weak kinds ([`small_parts/`](../../small_parts/README.md)) |
| `unless=lost`: after a fourth raise that is called, the last 40 blinds aren't called with anything | yes | yes | He who raises to 60 on purpose wins 5.75 ± 2.16 less (the same page) |

**Dropped today, each by its own rule:** carried files (by a hair, [`carried_files/`](../../council/carried_files/README.md)); the one-blind question (with its thinking on the bot loses 1.27 ± 0.64 among five of ours, 1 was allowed, [`one_blind/`](../../council/alone/one_blind/README.md)); the fifth plan (`plans=file`), because planning ahead wins three times as much.

**Hands: the plan's everywhere but at the mixed tables,** split anew before any was played. There the told bot is expected far ahead of B (by about 17 bb/100: 12 for the word behind lock and cap, 6 for planning), and a hand costs two to three times the plan's seconds. So a third to half of the plan's hands is enough for it to win clearly, twice. `safe` can't be expected to win clearly there (about +2, one test's error is about 1.9): it has to win at five weak ones. At five weak ones, among strong strangers and in the exam's looks at itself not one hand is taken away: the error there decides whether a small loss would be seen, and the kit's own test holds it

| | Hands a test, plan | Hands a test, played |
| --- | ---: | ---: |
| Each of the 24 mixed tables (`formula`, `amateur`, `learned`) | 9,600, 12,000, 9,600 | 4,800 |
| One weak one of five, three tables, only shown | 18,000 | 6,000 |
| Five weak ones, each kind | 100,200 | 100,200 |
| Each strong stranger | 50,100 | 50,100 |

- **Noise:** one hand is off by 6.5, 7.2 and 9 blinds (`formula`, `amateur`, `learned`: 4, 4.5 and 5.5 in the rows of the council alone, and 1.6 times as much because the ruler asks there about the hand that was dealt and no other) at five weak ones where the plan had 3.0. At the mixed tables it was 4.7 without planning (`told_real.sh`), and planning's own share is 5.1 there, so 6.5 is reckoned with; the plan had 4.5 to 5.0.
- **What that buys** (made-up exams through the exam's own reader): `next` passes with 98% if it is truly 11 bb/100 ahead of B at the mixed tables and 15 at five weak ones, with 88% at 8 and 15, with 30% at 5 and 15; if it is only 5 ahead at five weak ones, with 90%, 82% and 28%. It is expected at about 17 and 25. One test's error is 1.9 at all mixed tables together; both tests' errors at five weak ones are 1.5 (`formula`), 1.6 (`amateur`) and 2.0 (`learned`), among strong strangers 0.16
- **The hours** at the top are for lighter bots. These two plan ahead: on a practice evening a hand costs 1.3 core seconds at five `formula` and up to 2.1 at a mixed table, where the plan reckoned with 0.9. So reckon with 6 to 7 hours for each of the two on 17 machines, and with 0.7 to 1.1 more if fcpa6 meets another bot than B. The seconds in the settings stay the plan's, because the machines even out what is slower.

**What a cheat takes from the two,** known before the start: three kinds of cheat, each held against what he takes from B on the same evenings; the bars were written down before their first hands, 5 bb/100 by the middle and 7.5 with the error.
  - **He strikes** (he hides, and then plays as if our bot took everybody for weak): the three cheats of [`planning_cheat_real/`](../../council/rest/planning_cheat_real/README.md), on the real file, one strike's worth beside six kinds of tables. `next` behind 10 + 0.2 a hand: -1.6 an evening, +6.0 with two errors on top. `safe` behind 10 + 0.15: -0.5 and +6.5. At 10 + 0.3 `next` would have been over the bar (+8.6), and `safe` at 10 + 0.2 (+8.2): **so each sits behind the loosest line that holds at its own door, as the rule of 17:04 UTC says**, with the strikes that the attackers found possible beside the stranger where he gets most of them (110, 77, 61 and 44 an evening for 0.3, 0.2, 0.15 and 0.1).
  - **He is calm and in costume** (a strong player who limps now and then, only to look unlike us), and he knows our plans: `next` -0.9 ± 2.5 (+2.4 ± 3.9 beside `small`, -4.3 ± 2.9 beside the outside bot), `safe` -0.2 ± 1.3, 24 evenings beside each stranger, at 10 + 0.3 in `next` and lab files ([`third/`](../../council/alone/told_cheat/third/README.md)).
  - **He grabs all he can** at the told door of `next`: +0.1. And one who strikes and dresses up as one of our weak kinds: +2.8 ± 0.7 beside `second` and +0.3 ± 0.6 beside `small` at 10 + 0.3, 40 evenings a way, without planning; the line of `next` is tighter ([`fits/`](../../council/alone/told_cheat/fits/README.md)). Tonight he plays against the two forms of this exam as well.
  What nobody has tried: somebody who comes back again and again under new names (a late name isn't planned against for 30 hands).

**Not in this exam, on purpose:** a mend for small bets and more bet sizes, because neither had an answer of its own by then. A learner for how weak players answer had one: it wins nothing more (-2.0 ± 1.4, [`answers/`](../../council/answers/README.md)). And thinking on the flop and the turn with three or more players in the hand: yes, but small on the real file (+0.31 ± 0.04 bb/100 among strong strangers, 19:33 UTC, [`three_in/`](../../three_in/README.md)), and it isn't built into the bot yet.
