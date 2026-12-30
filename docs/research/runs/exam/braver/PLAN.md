# The exam of our best bot with a braver council

**Status: READ, 30 December 2026, 07:24 UTC ([`RESULTS.md`](RESULTS.md)): both candidates, A `lent-rise-0.02` and B `trim-rise-0.02`, pass. Not to be adopted before the owner's word. The page below stands as it was written before the first hand, but for the one sentence of 06:18 UTC that says so itself.**

**Like you're five.** Our best bot has a small council of helpers that watches the other players. When somebody plays badly, the council tells the bot to take more from them. Today the council is careful. We have a braver one, which dares sooner and more. This exam lets both bots play the same cards and asks two things: does the braver one win clearly more from weak players, and does it stay as good as before against strong ones? If two braver ones are ready, both sit in it, and each is judged as if it were there alone. Only the council's words are missing. Until they are set, the program refuses to play a hand that counts.

**The price:** $0 on free machines with 4 cores.

| Free machines | One candidate | Two candidates on the same cards |
| ---: | ---: | ---: |
| 20 | 3.1 hours | 5.4 hours |
| 18 | 3.3 hours | 5.9 hours |
| 17 | 3.5 hours | 6.2 hours |
| 16 | 3.7 hours | 6.6 hours |

That is from the start line to the last row, building included. One candidate can also go on one rented machine with 64 cores: about 2.6 hours, about $4, never more than $4.50 (its cap, 3 hours); what is missing at the cap goes to free machines. Two don't fit there, and the job refuses them.

## Who sits

| | The new bot (one, or two: A and B) | Today's best |
| --- | --- | --- |
| File, mend, thinking | `five`, its own mend for very big raises, `D`'s thinking on every street after the flop | the same |
| Council | today's, with **other words** (`words` in `settings.json`) | `pays=0.06&credit=7.5` |

Today's best is the bot of [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) to the letter; a test holds the two names against each other. The new bot is the same name with other words in one place. The likely words (`forms.txt` in [`../../council/alone/`](../../council/alone/forms.txt)):
- **A, `lent-rise-0.02`:** `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02`. It changes the most moves.
- **B, `trim`:** nobody, or `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02`. Calls as in A, no extra bluffs, and another bet size only where all models agree.

The figure behind `rise=` is 0.02, 0.04 or 0.06, the same for both. A test chooses. Any other word that the engine knows needs no new code here. What they mean: an open hand, on which the council may play its own way, costs 0.19 blinds if we surely sit alone, and 25 times that (4.75 blinds) while all five could be ours. Everybody starts with 60 blinds of trust, today with 7.5; with `lent=1` that is shared too, so 12 while all five could be ours. `rise=0.02` asks for more certainty with every hand before the council acts against somebody. Words can only price, trust and listen: one that stands in today's council already (which models, how far, its gate) is refused, and so is a council without a price or a credit.

## The rule: the owner's lines for bots that think, not one word new ([`../thinker/PLAN.md`](../thinker/PLAN.md), "The rule"; [`../thinker/NEXT.md`](../thinker/NEXT.md))

- **A clear win:** 2.5 errors in test 1 and 2.5 again in test 2 on fresh cards, at the three weak kinds together or among the four strong files together. Among strong files the three strangers alone must say it too, with 2 errors.
- **No weak kind 2 worse.** Strong files, and the strangers alone, not 0.75 worse. One strong file alone among five of the bot wins at most 0.75 more. fcpa6 at most 5 more, wide-T at most 20 more than from the fixed file R+. Errors are included in every one of these. *(Made plain on 30 December 2026, 06:18 UTC, before any counted row was opened, because the second reader found that the sentence can be read in two ways: fcpa6's 5 count against today's best itself, and against that bot without its thinking. That is what `braver.py read` has done from the exam's commit on.)*
- The table limits hold against today's best, against today's bot without its thinking, and against the fixed file, so that nobody gets worse in small steps.
- One look, when every row is there. The page says nothing before.
- **With two candidates each is read by itself**, by the same program with the same limits, and gets a page that is line for line the one of an exam without the other (a test holds the two against each other). If one breaks a limit, the other's page doesn't change. If a look at the exam itself fails for either of them, neither gets a verdict: it is one ruler. A less B stands on top with its error and decides nothing. **If both pass, the owner chooses.** Two candidates are two chances to pass by luck, so at most twice as many: for a bot that is no better at all that stays under 1 in 1,000, since the win must be there twice. The better one of two also looks a little better than it is.
- **What follows if the exam "says nothing"** (written before the first hand; it happens to a healthy exam about 2 times in 100). The rows stay. The cause is looked for only in the look that failed. If it is a fault of the reader, the mended reader reads the same rows once more, and the page says what was mended. If it isn't, the parts concerned are played anew on seeds that nobody has used, under the same rules. **No figure that was seen may change a rule, a limit or the words.**
- **The reader itself is held against the rows' commit.** If `braver.py` or `kit.py` was changed after the rows were played, the page says so in one line and names the command that shows the change.
- **Somebody who fakes weakness** doesn't sit here. His test is its own, and how safe is safe enough is the owner's to say. Until his line is in the settings, a pass reads "not to be adopted yet".

## What the new words may break, and which part would see it

| The harm | Would this exam see it? |
| --- | --- |
| **Strong strangers.** A strong stranger is surely unlike us sooner or later. Then a hand costs 0.19 blinds, and 60 blinds of trust last for more than a session of 300 hands (today: 0.06 and 7.5, about 125 hands). So among strong strangers the account no longer shuts the council; only its gate and its hedge do | **Yes, this is what the strong tables are for.** On the real file the new trust without `rise=` was 1.7 ± 0.6 behind today's council among strong strangers (the manager's lines, no thinking), and with that it fails here for certain. Three of the four tables seat strangers, 50,100 hands a table and test; see "Before the start" below. **Not seen:** tables with weak and strong players mixed |
| **Five of ours and an attacker.** A hand costs 25 prices, so 60 blinds of trust are about 12 hands (with `lent=1` 2 or 3), then as many as gifts pay for | **Half.** fcpa6 and wide-T sit with five of ours, in sessions of 20 hands. In the practice both met the very same bot as today, to the last digit. fcpa6 also sits in sessions of 300 hands, beside the exam (the same bot there too, in 2,400 hands). **Not seen:** a player who fakes weakness until the council opens. His test is its own. Neither are two, three or four of ours at one table |
| **One strong player and five of ours** (four mates in the new bot's chair). If a mate were taken for a stranger, a hand would cost 16 or 9 prices instead of 25 | **Yes,** the seating "one strong file among five of the bot", 15,000 hands a table and test, same limit of 0.75. In the practice a lone small stranger met the very same bot as today |
| **New players every 300 hands.** Notes, accounts and the 60 blinds of trust begin anew at each table | **It is what the weak tables play,** so what the new trust costs and wins in the first 300 hands is all in the figure. **Not seen:** what the lead is after thousands of hands with the same people, and somebody who comes back under a new name for a fresh 60 blinds |
| **`amateur`.** More trust has won least there so far, and it is where a braver council was behind today's | **Yes, most of the hours go there.** On the real file 60 blinds instead of 7.5 won 36.9 more at `formula`, 19.6 at `learned` and only 4.7 ± 4.0 at `amateur` ([`../../council/bold/rented/RESULTS.md`](../../council/bold/rented/RESULTS.md)) |

**The limit for wide-T hardly bites.** By the owner's line he may win 20 more than from the fixed file, error included, and he wins 155 ± 35 less from today's best. So the new bot could give him about 100 more than today's best does and still pass. The page shows his figure against today's best beside the limit; look at it there.

## The ruler

**One chair, as in the last exams, isn't exact here.** There a coin says at each hand which of the two bots plays, and both write down what they see. That is fair as long as both would have the same notes. But a council keeps an account of what each player has paid and cost, by the hands it played itself. In one chair half of these hands were played by the other bot, so the braver council would read the careful one's account, and the other way round. On small made-up games one chair said a third too much: +2,893 instead of +2,178, 6 errors apart (`engine/crates/exam/tests/forks.rs`).

**So each bot plays its own sessions, on the same cards and with the same dice.** New word of the engine: `apart:NEW than OLD`. Each hand is still judged in one chair, with both bots' notes as they stood when the hand began: both are asked at every decision, and each move that differs is priced by playing the hand on against the very players at the table, 300 times. Then each bot plays the hand to its end by itself, thinking included, and only that goes into its notes. The mean is exactly the difference of the two bots, and the luck that both share is gone. The plain chips of the two bots' own sessions come out beside it for free, a second way of counting that prices nothing.

One small thing isn't exact, as in every exam before: in small pots that nobody looks at, a bot plays its next moves without thinking (the exam looks at a pot of 5 blinds one time in four and counts it four times). So its notes come from hands that were partly played by its file. The last exams measured that at +0.10 ± 0.10. The engine's new word `--awake yes` lets both bots think there too. It stays off, as in every exam before: it costs about 40 in 100 more hours, and what it could change is small, since both bots play these pots the same way.

**Proof on practice seeds, with small lab files** (`ruler.py`; nothing here says anything about our real bot):

| Lead of | Hands | The ruler | Two counts | Plain chips | Ruler less two counts | Ruler less chips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| the braver council (V2) over today's, at `formula` | 24,000 | +16.47 ± 4.63 (3.6 errors) | +17.30 ± 5.72 | +18.64 ± 8.52 | -0.83 ± 3.23 (0.3 errors) | -2.17 ± 6.58 (0.3 errors) |
| `D`'s thinking over none, among strong files | 30,000 | +7.01 ± 1.87 (3.8 errors) | +8.00 ± 1.75 | +21.10 ± 6.58 | -0.99 ± 1.38 (0.7 errors) | -14.09 ± 6.68 (2.1 errors) |

(V2 without the thinking; `D` with today's council in both bots. How often a changed move is played on was 60 to 300 times.) **Both leads are clearly seen, and the ruler is within 1 error of the two counts at both.** The widest gap in the table is 2.1 errors, at `D` beside the plain chips; the two counts stand as far from those chips as the ruler does, so it is the chips that were lucky there. The lab files are rough: the size of these leads says nothing about our real bot. The exam asks the same question again of the real file, with 30,000 hands (`check-direct`): if the ruler doesn't see `D`'s thinking there with 2.5 errors, or is 3 errors off the two counts, the page says nothing.

**In the engine's own tests on small made-up games it is exact:** the chips of the ruler are those of the two bots' own sessions to the last digit. The priced lead of 2,178 ± 131 is 49 ± 93 from two separate counts. One chair is 715 ± 117 off there.

## Which tables, how many hands

| | Hands a table and test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| formula | 60,000 | 6.00 bb | 2.45 | 1.73 |
| amateur | 120,000 | 6.40 bb | 1.85 | 1.31 |
| learned | 45,000 | 4.30 bb | 2.03 | 1.43 |
| the three together | | | 1.23 | 0.87 |
| strong files, each of four tables | 50,100 | 0.60 bb | 0.27 | 0.19 |
| all of them together; the strangers alone | | | | 0.09; 0.11 |
| one strong file among five of the bot | 15,000 | 0.30 bb | 0.24 | 0.17 |
| all of them together; the strangers alone | | | | 0.09; 0.10 |

**How the errors were guessed.** No hand of the new words has been played by this ruler on `five`, so these are worked out, not measured.
- The rented rows hold 80 sessions of 300 hands a kind on `five` with near relatives of the new words, at a credit of 30 and 60. Their lead over today's council was off by 7.1 to 7.4 big blinds a hand at `formula`, 7.4 to 7.8 at `amateur` and 4.9 to 5.2 at `learned`. `pull=` adds about a tenth. Only the spread was taken from there, not who leads.
- Those rows look at pots from 20 blinds up and don't think. This ruler looks at smaller pots too, so no single lucky hand counts for so many. By the last exam's rows that takes a third off. In the practice of a relative on the real file it took off two thirds at `formula`, half at `learned` and nothing at `amateur`, where one session of eight weighed 276 blinds.
- **Taken: three quarters.** If it is the whole, every error at the weak tables is a third larger, and `amateur` is at 1.7 instead of 1.3. The exam's errors come from its own rows, never from this table.

**A second candidate costs no hand of the first:** it is one more arm in every row, on the same cards, against the same people. The sizes and errors above hold for each of the two. A row takes twice as long at the weak and strong tables, and half as long again where one stranger or an attacker sits.

**Smaller pots are looked at, at the weak tables:** from 10 blinds at `formula` and `learned`, from 5 at `amateur`, instead of 20.

**A move that differs is played on 50 times at the weak tables** (300 among strong files). Which cards come matters far more than how often one move is played on: that part made less than a twentieth of the spread, and took 4 hours in 10. The proof above holds with 60.

**What isn't as asked: 0.6 at each weak kind in each test doesn't fit in $5 and 3 hours.** The braver the council, the louder its hands: with these words it would take about 800 core hours. It isn't needed either. A lead of 20 or more shows at once, so `formula` and `learned` get few hands, and `amateur`, the one table that can refuse the bot, gets most.

**Beside the tables:**
- **The attackers** know our file and nobody's notes. fcpa6 plays 20,000 hands and wide-T 8,000, in sessions of 20 hands. If the two bots are one and the same bot to them, to the last digit, the page says so. It says for every table how many moves differ in 100 hands too (how many hands the council had open isn't in the rows). If not, what counts is what they win more, error included, against the limits. What they win from today's best stands in its own exam ([`../thinker/RESULTS_FIVE.md`](../thinker/RESULTS_FIVE.md)): fcpa6 10.59 ± 1.70 less than from the bot without thinking, wide-T 155 ± 35 less than from R+.
- **fcpa6 in sessions of 300 hands** (30,000 hands) sits beside the exam and decides nothing. In 20 hands a council has hardly begun to know him.
- **The exam's look at itself:** a bot that is bad for certain must be refused; the count must agree with plain chips at three tables; the file under a second name must read exactly 0 everywhere; what `D`'s thinking adds must be seen, in one chair and by two counts; at the weak tables and among strong files the ruler must agree with the plain chips of the same sessions; and two parts are played twice, digit for digit. If one of these fails by 3 errors, the exam says nothing. With six such comparisons that happens to a healthy exam about 2 in 100 times.
- **People who bet the least** (`folk:tiny`) sit beside the exam and decide nothing.
- A bad file under the good council ("cut") doesn't sit again: file, council models and limits are those of `five`'s exam, where the limits refused it.

**Whose cards and people.** Deals 1,320,481 to 1,320,510, one seed a part. Weak players 1,316,738 in test 1 and 1,316,739 in test 2: no exam has judged on them. The folk's sealed people play nowhere. Practice: 1,320,521 to 1,320,540, with the practice people.

## The chances of a pass (for one candidate, or for each of two)

Made-up exams with these errors, read by the very program that reads the real one (`sizes.py`):

| The new bot is truly better by (formula, amateur, learned) | Chance of a pass | What refuses it most often |
| --- | ---: | --- |
| +25, +10, +25 | 100% |  |
| +25, +4, +25 | 100% | amateur (0%) |
| +25, +2, +25 | 87% | amateur (13%) |
| +25, +0, +25 | 34% | amateur (66%) |
| +25, -1, +25 | 11% | amateur (89%) |
| +25, -2, +25 | 3% | amateur (97%) |
| +15, +4, +10 | 100% | amateur (0%) |
| +7, -4, +6 | 0% | amateur (100%) |
| +6, +6, +6 | 98% | no clear win (2%) |
| +4, +4, +4 | 60% | no clear win (39%) |
| +2, +2, +2 | 4% | no clear win (96%) |
| nothing at all | 0% | no clear win (100%) |

**So it is decided at `amateur`.** The best guess of the first looks is about 25 more than today's council over all weak kinds ([`../../council/alone/README.md`](../../council/alone/README.md)). Then the clear win is there twice over. Then the bot passes if it is truly 2 or more ahead at `amateur`. If it is level there, a pass is a coin toss, because the error counts against it. If it is 2 or more behind there, it is refused, as it should be. **Before launching, look at `amateur` alone in the looks so far.** With small leads (+4 at each) these louder words pass only six times in ten.

**A bot that is better among strong files alone can hardly pass here.** The rule allows it, the number of hands doesn't: level at the weak tables and truly 0.8 better at every stranger, it passes 2 times in 100, because each weak kind must stay above -2 with its error (the outside check). So a refusal wouldn't mean "no better among strong players". For these candidates it doesn't matter: their win is expected at the weak tables.

**Before the start: what may it lose among strong strangers?**

| It loses this much more than today's best to each of the three strangers | Chance of a pass, +25, +10, +25 at the weak tables | One stranger alone among five of it wins this much more | Chance of a pass |
| ---: | ---: | ---: | ---: |
| 0.10 | 100% | 0.10 | 100% |
| 0.20 | 100% | 0.20 | 100% |
| 0.30 | 99% | 0.30 | 99% |
| 0.35 | 96% | 0.35 | 98% |
| 0.40 | 90% | 0.40 | 94% |
| 0.45 | 77% | 0.45 | 85% |
| 0.50 | 62% | 0.50 | 72% |
| 0.60 | 28% | 0.60 | 33% |
| 0.75 | 2% | 0.75 | 2% |
| 1.00 | 0% | 1.00 | 0% |

**X is 0.40:** if the bot truly loses that much more than today's best to each of the three strangers, it passes 9 times in 10; at 0.5 six times, at 0.6 three times. Tonight's strong lines have an error of their own, about 0.11 with 960 sessions. So the check before the start is: **don't start if they show a loss above 0.33.** They play without thinking and look at larger pots only, so they can't promise a pass. A loss of up to about 0.4 can get through this exam unseen: the owner's limit is 0.75, error included.

## What it costs

| Part | Core hours |
| --- | ---: |
| formula | 15.0 |
| amateur | 40.0 |
| learned | 11.2 |
| strong | 39.0 |
| alone | 18.3 |
| attackers | 8.0 |
| looks at itself | 7.3 |
| beside the exam | 5.0 |
| **all** | **144** |
| with a second candidate | 267 |

One rented machine with 64 cores: 2.60 hours, $3.93. Free machines with 4 cores, whose cores are 1.5 times slower: one 54 hours, 12 machines 4.8, 16 machines 3.7, 17 machines 3.5, 18 machines 3.3, 20 machines 3.0, 24 machines 2.6, from the start to the last row. With two candidates: 16 machines 6.6, 17 machines 6.2, 18 machines 5.9, 20 machines 5.4.

The seconds a hand were worked out from the practice here, the practice of a relative on the real file and the last exam's rows, with a fifth on top. **With two candidates the hours are on the high side.** They reckon a hand at the weak and strong tables twice as slow. Timed here on the lab files (1,200 hands each, 4 cores, nothing else running), it was one and a half times:

| Core seconds a hand on a free core | One candidate | Two | Reckoned for two |
| --- | ---: | ---: | ---: |
| amateur | 0.97 | 1.48 | 1.8 |
| a strong table (the small stranger in the outside bot's chair) | 0.28 | 0.39 | 1.05 |

So two candidates should take between 5 and 6 hours on 18 machines. The real files may be slower, so the reckoning stays as it is.

**Memory:** at most 2.7 GB in one process, so a machine with 15 GB has plenty. The manager measured it with all the real files: `bot-1` in practice with both candidates (`rise=0.04`), 4 threads.

## Trade-offs (the owner's four safeguards)

1. **Fewer hands than the last exams had where one strong file sits alone** (15,000 a table and test; 50,100 at the strong tables). The two bots were one bot there in every practice. A true loss of 0.4 there is let through 9 times in 10.
   - **If a strong table shows many different moves** (more than 1 hand in 50), its error grows, and a bot that is level may be refused by bad luck. The page then names the strong table. Nothing is added afterwards: another look at more hands would be a new exam on new seeds, and the owner's to ask for.
2. **Bigger errors at the weak tables than asked** (1.9 to 2.5 instead of 0.6 in each test), because these words are louder and one machine has 3 hours. Nothing is let through more often: the 2.5 errors stay. A small lead is missed more often, see the chances.
3. **A differing move is played on 50 times instead of 300 at the weak tables.** Cost: under a twentieth of the spread.
4. The attackers play fewer hands than in the last exams (20,000 and 8,000). As long as the two bots are one bot to them that costs nothing. If they aren't, the error may refuse a bot that is good.
5. Small pots are played on without thinking where nobody looks: see "The ruler".
6. The hole finders can't sit against a bot with a memory. The page says so. `five` itself passed them.

**The free check before paying:** the first look of the braver council ([`../../council/bold/`](../../council/bold/)) against every kind of weak player; the job itself was played here in miniature. **Coverage:** three weak kinds, four strong files (three of them strangers), both seatings, two attackers with bets off our menu. **Review:** not asked for under $10. It is a new pipeline only in its ruler, and that is proved above.

## On the day

With `L=docs/research/runs/lab_machine/lab.py` and `J=docs/research/runs/exam/braver`, from the repository's root:

1. **The words' safety test is read** (`../../council/alone/safer/README.md`). On free machines the exam costs nothing and changes nothing, so the owner isn't asked before it (his standing rule of 18 December). A rented run needs his yes. Either way a pass reads "not to be adopted yet" until his line on how safe is safe enough stands in the settings.
2. **The words go in**, each that stands on the list `NOT_IN_AN_EXAM` by its name:
   ```
   python3 $J/braver.py choose 'pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02' copies counts lent pull rise
   ```
   With two candidates, all in one line, first A with its names and then B with its names:
   ```
   python3 $J/braver.py choose 'pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02' copies counts lent pull rise 'pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02' copies counts lent pull rise sizes
   ```
   A word that stands on the list is named, and only if it stands in the words; `calls`, `bluffs` and `agree` stand on none. One name too few or too many is refused, and the refusal says the right ones. The list itself stays as it is for every other exam. `settings.json` changes and nothing else.
3. `python3 -m pytest tools/exam/tests/test_braver.py`, then commit and push (all its tests hold before the words are chosen, with one candidate and with two). `"ENGINE"` in `plan.json` names the engine that was tried here. **If the engine has changed since,** the miniature runs once more (below) and `"ENGINE"` becomes `git rev-parse HEAD:engine`.

**On free machines, $0 (the likely way):**

4. `python3 $J/braver.py machines 18` (or 16, or 17) shows who plays what and needs which file, for one or two candidates as chosen. Every machine needs `five` and its mend. The strangers sit on the first ones alone:

   | File | One candidate | Two candidates |
   | --- | --- | --- |
   | the outside bot's | 1 to 2 | 1 to 2 |
   | the large stranger | 2 to 4 | 2 to 4 |
   | the small stranger | 4 to 6 | 4 to 6 |
   | `big-tree` | 6 to 9 | 5 to 8 |

   **A machine that never had the strangers takes a number from 10 up.** With 20 machines too the outside bot sits on 1 and 2 alone (the large stranger then on 3 to 5, the small one on 5 to 7, `big-tree` on 7 to 9).
   - **One form of each file.** The large stranger is the small form that sat in the last exams (1bfd3fde..., 0.42 GB). His big form has the same numbers, but the reader never reads rows of two files together. So the start line refuses any other file before the first hand, and says which.
5. **One text for all of them:** `python3 $J/braver.py start 18` prints it, filled in with the commit, the files and their sums ([`START.md`](START.md) is the form). Send it to every machine, with nothing else than its number. A machine keeps its own branch, whatever lies on it: older work is joined as history alone, and the tree is the exam's commit to the letter. **So none of these branches is ever merged into another one;** `collect` takes the rows from them. `start` refuses while the words are missing. The commit must be pushed.
6. Each machine builds, checks its files, plays its share detached, and pushes its rows unread every 20 minutes to `rows/` on its own branch. The same line goes on after a stop, in a new container too. The headline at its end: `BRAVER EXAM, MACHINE 3 OF 18: ALL ITS ROWS ARE THERE`, and only when the branch really holds them; if a push fails it goes on trying for an hour. If the program crashes at a piece, the others go on and it is tried once more at the end; if it dies again the headline says `A PART CRASHED` and names it, and `collect` prints the command that plays it elsewhere.
7. **Who is through early** goes on by itself with its neighbour's share, from the end backwards (machine 3 with 4's, the last one with the one before it). The neighbour goes on forwards. The exam is whole as soon as every row is there, whoever played it. A session that both played must be the same in both, or the reader refuses it.
8. **How far are they?** `python3 $J/braver.py collect BRANCH BRANCH ...` fetches the rows of all branches into `rows/`, unread, and says what is still missing, with the command that plays it. It can be asked at any time, and **once more after the last machine has stopped**, because a session that two machines played must be the same in both. When it says `nothing is missing`: commit `rows/`, then `python3 $J/braver.py read > $J/RESULTS.md`, once (with two candidates one page holds both). Before that the page names what is missing and says nothing else.

**On one rented machine instead,** if the owner's Mac is awake:

9. **The mend and the large stranger's small form, once** (no run has made them, so they may not be in the bucket yet): `python3 $L --job $J put five-mend ~/bots/five/big.patch` and `python3 $L --job $J put second-small ~/bots/second/strategy.bps`. It checks sizes and sha256s first. Then `python3 $L --job $J files` **must say that all files are there, these two too.** Then `price` and `settings`.
10. **Launch**, as [`../../lab_machine/LAUNCH.md`](../../lab_machine/LAUNCH.md) says: `python3 $L --job $J ready && python3 -m tools.cloud --settings SETTINGS launch`. `ready` asks `braver.py closed` and refuses while the words are missing, a name is wrong, or the engine is another one. The end of a good run: `steps.txt` says `ALL PLAYED`.
11. If the machine stops, the same launch goes on: a piece that is there isn't played again. What is still missing at the cap: `braver.py missing FOLDER` says which commands a free machine needs.
12. When all is there: `python3 $L --job $J rows RESULTS ROWS`, then `braver.py gather ROWS/rows docs/research/runs/exam/braver/rows`, commit the rows unread, and read once, as in step 8. Rows of the rented and of free machines go together only from the same commit.

## Tried here

**Practice with the new words** (`pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03`, thinking and mend in both bots; small lab files, practice seeds, one machine with 4 cores). It says how loud and how slow the hands are and where the two bots differ, and nothing about our real bot:

| Five of | Hands | Hands played otherwise, in 100 (moves) | One hand is off by | Core seconds a hand here |
| --- | ---: | ---: | ---: | ---: |
| formula | 1,200 | 93 | 11.4 bb | 0.67 |
| amateur | 1,200 | 105 | 5.7 bb | 0.9 |
| learned | 1,200 | 93 | 12.1 bb | 0.77 |
| a small stranger | 1,200 | 0.5 | 0.3 bb | 0.25 |
| our file's own copy (`big-tree`'s chair) | 1,200 | 0 | 0 | 0.3 |
| one stranger among five of ours | 1,200 | 0: the same as today's best to the last digit | 0 | 0.6 |
| fcpa6, sessions of 20 hands | 320 | 0: the same to the last digit | 0 | 0.6 |
| fcpa6, sessions of 300 hands | 2,400 | 0: the same to the last digit | 0 | 0.6 |
| wide-T, sessions of 20 hands | 120 | 0: the same to the last digit | 0 | 7 |

- **The first practice on the real file (the manager's, 29 December) crashed the ruler:** two copies of one file that differ in the last digits looked like two different bots. That is mended, with a test that crashed the old engine (`a_rounding_is_no_fork`).
- **At the weak tables the new bot plays another game.** That makes its hands loud, and it is why the sizes changed.
- **Among strong files and with five of ours it is nearly today's bot.** But a real strong stranger opens the council more often than this small one: without `rise=` that cost 1.7 ± 0.6 on the real file ("Before the start").
- **Memory:** 1.7 GB for the whole program at the weak tables and 2.5 GB with a stranger's file, both bots in it.
- **With the "safer" words** (`lent=1&calls=off&bluffs=off`): 99 moves in 100 hands otherwise at `amateur`, one hand off by 4.7 blinds; 8 moves in 2,400 hands at the stranger's table; fcpa6 met the same bot.

**The job in miniature** (small lab files, practice seeds, 2 sessions of 20 hands a part, 4 cores; the small stranger sits for the outside bot too):

```
L=~/braver-lab bash docs/research/runs/exam/braver/lab.sh                                                    # the small files, about 25 minutes
python3 docs/research/runs/exam/braver/braver.py lab ~/braver-lab                                            # the settings for them
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/braver try FOLDER                # build and play, about 20 minutes
```

- **30 December 2026, 00:48 to 01:09 UTC, the rented job with one candidate** (`lent-rise-0.02`): built and played to the end, all 32 parts, and the page came out whole.
- **At the same time two machines the free way with two candidates.** Both pushed all their rows, went on with each other's share, and `collect` said `nothing is missing`. Sessions that both had played were the same in both. **The reader then crashed:** real rows leave out an empty field that the made-up ones held. Mended, and the made-up rows now look like the real ones.
- **The two hold each other:** candidate A's rows are the same to the last digit with B beside it and without, in all 64 sessions, though the shares were cut otherwise.
- **01:11 to 01:26 UTC, once more with `lent-rise-0.02` and `trim`.** One of the two machines had a real old branch, which clashes with the exam's commit in 28 places. It was joined as history alone, and the pushes went through without force.
- **An outside check** read the kit, its reader and `free.sh` that night, with commands of its own ([its page](https://github.com/kvnwg/pokerscribe/blob/claude/yardstick-2/docs/research/runs/exam/braver/CHECK.md)). Of its nine findings all that could cost a night or a wrong word are mended, each with a test: two forms of one stranger, a push that failed unseen, one verdict beside a failed look, a crash that ended a machine's night, and a reader changed unseen.
- **01:33 to 01:47 UTC, the last rehearsal, with all of that in it** (two machines, two candidates, one real old branch): all rows pushed, both headlines there, nothing missing, both pages whole, the reader the one of the rows' commit. Then one machine was killed hard and its folder and checkout deleted: the same line took all 14 parts back from its branch, played none of them again and went on with its second share.
- **01:48 to 01:51 UTC, the counted way itself, in a copy with both candidates' words chosen** (`rise=0.04`): the real files aren't here, so machine 10 of 18 built its engine, let its parts wait, played no hand, and pushed the headline that says so. The kit's tests hold with the words in too.
- The rehearsals of the hours before were killed hard, with their folder and their checkout gone. The same line took back what had been pushed and played only the rest.
- On 40 hands a part the page says that the exam says nothing, as it must.
- With parts missing, the page gives no verdict and names them, and `braver.py missing` prints the commands that play them on a free machine.

**The reader** (`tools/exam/tests/test_braver.py`, 75 tests): a made-up win passes, a made-up tie isn't adopted, and each broken limit is named and refuses a clear win, the attackers' too. A missing row, a changed engine and a ruler that is 3 errors off its second count each leave the page without a verdict. No counted hand can be played while the words are missing, or while a word that stands on the list wasn't named.
