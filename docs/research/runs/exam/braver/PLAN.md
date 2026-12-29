# The exam of our best bot with a braver council

**Status: READY, only the council's words are missing (29 December 2026, 22:55 UTC). Nothing is launched, nothing counted is played.**

**Like you're five.** Our best bot has a small council of helpers that watches the other players. When somebody plays badly, the council tells the bot to take more from them. Today the council is careful. We have a braver one, which dares sooner and more. This exam lets both bots play the same cards and asks two things: does the braver one win clearly more from weak players, and does it stay as good as before against strong ones? Only the council's words are missing. Until they are set, the program refuses to play a hand that counts.

**The price:** one rented machine with 64 cores: about 2.7 hours, about $4.10, never more than $4.50 (its cap). Or free machines, $0: about 37 hours on one with 4 cores, about 4 hours on ten. What is still missing if the rented machine reaches its cap goes to free machines, for $0.

## Who sits

| | The new bot | Today's best |
| --- | --- | --- |
| File, mend, thinking | `five`, its own mend for very big raises, `D`'s thinking on every street after the flop | the same |
| Council | today's, with **other words** (`words` in `settings.json`) | `pays=0.06&credit=7.5` |

Today's best is the bot of [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) to the letter; a test holds the two names against each other. The new bot is the same name with other words in one place. Candidates: `pays=0.19&credit=5&agree=off&bluffs=agree` (called V2), `pays=0.06&credit=7.5&bold=0.19:1:agreed`, or what tonight's three workers find. The words can only price and trust: a word that stands in today's council already (which models, how far, its gate) is refused, and so is a council without a price or a credit.

## The rule: the owner's lines for bots that think, not one word new ([`../thinker/PLAN.md`](../thinker/PLAN.md), "The rule"; [`../thinker/NEXT.md`](../thinker/NEXT.md))

- **A clear win:** 2.5 errors in test 1 and 2.5 again in test 2 on fresh cards, at the three weak kinds together or among the four strong files together. Among strong files the three strangers alone must say it too, with 2 errors.
- **No weak kind 2 worse.** Strong files, and the strangers alone, not 0.75 worse. One strong file alone among five of the bot wins at most 0.75 more. fcpa6 at most 5 more, wide-T at most 20 more than from the fixed file R+. Errors are included in every one of these.
- The table limits hold against today's best, against today's bot without its thinking, and against the fixed file, so that nobody gets worse in small steps.
- One look, when every row is there. The page says nothing before.
- **Somebody who fakes weakness** doesn't sit here. His test is its own, and how safe is safe enough is the owner's to say. Until his line is in the settings, a pass reads "not to be adopted yet".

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
| formula | 84,000 | 2.60 bb | 0.90 | 0.63 |
| amateur | 160,200 | 3.00 bb | 0.75 | 0.53 |
| learned | 45,000 | 1.60 bb | 0.75 | 0.53 |
| the three together | | | 0.46 | 0.33 |
| strong files, each of four tables | 15,000 | 0.50 bb | 0.41 | 0.29 |
| all of them together; the strangers alone | | | | 0.14; 0.17 |
| one strong file among five of the bot | 15,000 | 0.50 bb | 0.41 | 0.29 |
| all of them together; the strangers alone | | | | 0.14; 0.17 |

**How the errors were guessed.** No hand of a braver council has been played by this ruler on `five`, so these are worked out, not measured. In the first looks on `five` one hand of V2's lead was off by 4.3 big blinds at `formula`, 4.2 at `amateur` and 2.5 at `learned`; the other braver words were about as loud (5.3, 3.9, 2.3). Those looks looked at pots from 20 blinds up. The last exam's own rows say how much calmer it gets when smaller pots are looked at too. A guess can be a quarter off either way; the exam's errors come from its own rows, never from this table.

**Smaller pots are looked at, at the weak tables.** The exams before looked at every pot from 20 blinds up and at smaller ones now and then. Here it is 10 blinds at `formula` and `learned`, and 5 at `amateur`. A hand then costs more, but fewer hands do the same work, and no single lucky hand counts twenty times.

**What isn't as asked: 0.6 at each weak kind in each test doesn't fit in $5 and 3 hours.** It would take about 227 core hours: 4 hours of the machine, about $6. So the hours go where they decide something. `amateur` is the table that can refuse the new bot, so it gets the most (0.75). At `formula` 0.9 is enough: a lead of 2 or more there is far from its limit of -2. The three together, which is what "a clear win" is read from, are at 0.46 in each test.

**Beside the tables:**
- **The attackers** know our file and nobody's notes. Against them no council ever opens, so the two bots are one and the same bot to them. Both play 3,200 hands against each, and every figure must be the same to the last digit. If one digit differs, the exam says nothing. How much they win from today's best stands in its own exam ([`../thinker/RESULTS_FIVE.md`](../thinker/RESULTS_FIVE.md)): fcpa6 10.59 ± 1.70 less than from the bot without thinking, wide-T 155 ± 35 less than from R+. That saves about 40 core hours.
- **The exam's look at itself:** a bot that is bad for certain must be refused; the count must agree with plain chips at three tables; the file under a second name must read exactly 0 everywhere; what `D`'s thinking adds must be seen, in one chair and by two counts; at the weak tables and among strong files the ruler must agree with the plain chips of the same sessions; and two parts are played twice, digit for digit. If one of these fails by 3 errors, the exam says nothing. With six such comparisons that happens to a healthy exam about 2 in 100 times.
- **People who bet the least** (`folk:tiny`) sit beside the exam and decide nothing.
- A bad file under the good council ("cut") doesn't sit again: file, council models and limits are those of `five`'s exam, where the limits refused it.

**Whose cards and people.** Deals 1,320,481 to 1,320,508, one seed a part. Weak players 1,316,738 in test 1 and 1,316,739 in test 2: no exam has judged on them. The folk's sealed people play nowhere. Practice: 1,320,521 to 1,320,540, with the practice people.

## The chances of a pass

Made-up exams with these errors, read by the very program that reads the real one (`sizes.py`):

| The new bot is truly better by (formula, amateur, learned) | Chance of a pass | What refuses it most often |
| --- | ---: | --- |
| +2 at each of the three | 93% | no clear win (6%) |
| +4 at each of the three | 99% | one stranger among five of it (1%) |
| +6 at each of the three | 99% | one stranger among five of it (1%) |
| +2 at formula and learned, 0 at amateur | 43% | no clear win (57%) |
| +2 at formula and learned, -1 at amateur | 11% | no clear win (86%) |
| +2 at formula and learned, -2 at amateur | 0% | amateur (97%) |
| +4 at formula and learned, 0 at amateur | 96% | amateur (3%) |
| +4 at formula and learned, -1 at amateur | 48% | amateur (52%) |
| +4 at formula and learned, -2 at amateur | 3% | amateur (97%) |
| +6 at formula and learned, 0 at amateur | 96% | amateur (3%) |
| +6 at formula and learned, -1 at amateur | 48% | amateur (52%) |
| +6 at formula and learned, -2 at amateur | 3% | amateur (97%) |
| nothing at all | 0% | no clear win (100%) |
| +4 at each of the three, and 0.4 worse among strong files | 52% | the strangers alone (45%) |
| +4 at each of the three, and a strong file alone wins 0.4 more | 53% | one stranger among five of it (44%) |

So a real gain of 2 or more at all three shows nearly always. What decides is `amateur`. If the new bot is truly level there, it passes nearly always as long as the other two gain 4. If it is truly 1 worse there, it is a coin toss. At 2 worse it is refused, as it should be. 

**What tonight's looks say about that** ([`../../council/bold/README.md`](../../council/bold/README.md), all four kinds of model seated, no thinking): `bold=0.19:1:agreed` was 12.9 ± 4.3 ahead at `formula`, 11.1 ± 4.3 at `learned` and -0.8 ± 4.4 at `amateur`; V2 10.6 ± 4.7, 10.9 ± 4.6 and -2.6 ± 4.6, and in another look -4.4 ± 1.3 at `amateur`. So the clear win is likely, and `amateur` is where this exam is won or lost. Words that are 2 or more behind there needn't be examined: the exam refuses them 97 times in 100. The rented test of the words has more hands at `amateur`; read it first.

## What it costs

| Part | Core hours |
| --- | ---: |
| formula | 24.7 |
| amateur | 69.4 |
| learned | 13.8 |
| strong | 11.7 |
| alone | 18.3 |
| attackers | 2.7 |
| looks at itself | 7.4 |
| tiny | 1.7 |
| **all** | **150** |

One rented machine with 64 cores: 2.69 hours, $4.07. One free machine with 4 cores: 37 hours. Of these free machines ten: 3.7 hours.

## Trade-offs (the owner's four safeguards)

1. **Fewer hands among strong files than the last exams had** (15,000 a table and test; the older rule for sizes says never under 50,000). A win among strong files isn't what this council is for, and the limits there need no more. The price: a bot that is truly as good as today's is refused by bad luck among them about once in a hundred times. And a small loss of 0.4 among strong files would be seen only half the time.
2. **Bigger errors at `formula` and `learned` than asked** (0.9 and 0.75 instead of 0.6 in each test), so that all fits in one machine. A true lead of 2 at all three is then missed 7 times in 100. Nothing is let through more often: the 2.5 errors stay.
3. The attackers are cited, not played whole. Cost: none as long as every digit agrees, and the exam checks that itself.
4. Small pots are played on without thinking where nobody looks: see "The ruler".
5. The hole finders can't sit against a bot with a memory. The page says so. `five` itself passed them.

**The free check before paying:** the first look of the braver council ([`../../council/bold/`](../../council/bold/)) against every kind of weak player; the job itself was played here in miniature. **Coverage:** three weak kinds, four strong files (three of them strangers), both seatings, two attackers with bets off our menu. **Review:** not asked for under $10. It is a new pipeline only in its ruler, and that is proved above.

## On the day

1. **The council's safety test is read.** If the words use `bold`, that word comes off the list `NOT_IN_AN_EXAM` in `tools/exam/make_config.py`, in the same commit as step 2 and not before: the list says that a word's own safety test hasn't passed. Its test in `tools/exam/tests/test_fourth.py` changes with it.
2. `python3 docs/research/runs/exam/braver/braver.py choose 'WORDS'` writes the words into `settings.json` and nothing else. If the words need engine code that this branch doesn't have, merge it first.
3. `python3 -m pytest tools/exam/tests/test_braver.py`, then the miniature once more (below), then `"ENGINE"` in `plan.json` becomes `git rev-parse HEAD:engine`. Commit, push. From here on nothing changes.
4. Launch as [`../../lab_machine/LAUNCH.md`](../../lab_machine/LAUNCH.md) says, with `L=docs/research/runs/lab_machine/lab.py`, `J=docs/research/runs/exam/braver`: `python3 $L --job $J price`, `settings`, then once `python3 $L --job $J put five-mend ~/bots/five/big.patch` (five's own mend: no run has made it, so it isn't in the bucket yet; the plan wants it beside `five`'s file, 18,115,954 bytes), `ready`, launch. `ready` asks `braver.py closed` and refuses while a word is missing or the engine is another one.
5. If the machine stops, the same launch goes on: a piece that is there isn't played again. What is still missing at the cap: `braver.py missing FOLDER` says which commands a free machine needs.
6. When all is there: `python3 $L --job $J rows RESULTS ROWS`, then `braver.py gather ROWS/rows docs/research/runs/exam/braver/rows` (once more for each free machine's rows), commit the rows unread, then `braver.py read > docs/research/runs/exam/braver/RESULTS.md`, once.
7. On free machines instead: `PART="formula-1" bash docs/research/runs/exam/braver/braver.sh`, one or more parts a machine.

## Tried here

**The job in miniature** (small lab files, practice seeds, 2 sessions of 20 hands a part, 4 cores; the small stranger sits for the outside bot too):

```
L=~/braver-lab bash docs/research/runs/exam/braver/lab.sh                                                    # the small files, about 25 minutes
python3 docs/research/runs/exam/braver/braver.py lab ~/braver-lab                                            # the settings for them
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/braver try FOLDER                # build and play, about 20 minutes
```

- 29 December 2026, 22:21 to 22:37 UTC, on the engine that `plan.json` names: built, all 31 parts played, gathered, read. An hour before, on the engine without main's new council words, every figure was the same. Both attackers met one and the same bot twice, to the last digit. The two parts that are played twice came out the same. The page came out whole, and it said what it must say of 40 hands a part: the exam says nothing, because so few hands can't show that the bad bot is bad.
- The rehearsal before it was killed hard in the middle of two parts and started again with the same command: what was there stayed as it was, and it went on with those two.
- With parts missing, the page gives no verdict and names them, and `braver.py missing` prints the commands that play them on a free machine.


**The reader** (`tools/exam/tests/test_braver.py`, 18 tests): a made-up win passes, a made-up tie isn't adopted, and each broken limit is named and refuses a clear win. A missing row, a changed engine, an attacker who tells the two bots apart and a ruler that is 3 errors off its second count each leave the page without a verdict. No counted hand can be played while the words are missing.
