# The exam of our best bot with a braver council

**Status: 29 December 2026, 19:55 UTC: FIRST DRAFT, so that the manager sees sizes and price early. Nothing is launched, nothing counted is played. The noise and the seconds below are first estimates; tonight's practice replaces them.**

**Like you're five.** Our best bot has a small council of helpers that watches the other players. When somebody plays badly, the council tells the bot to take more from them. Today the council is careful. We have a braver one, which dares sooner and more. This exam lets both bots play the same cards and asks two things: does the braver one win clearly more from weak players, and does it stay as good as before against strong ones? Only the council's words are missing. Until they are set, the program refuses to play a hand that counts.

**The price:** one rented machine with 64 cores, about 2.9 hours, about $4.40, never more than $4.50 (its cap). On free machines $0: about 41 hours on one with 4 cores, about 4 on ten.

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

One small thing isn't exact, as in every exam before: in small pots that nobody looks at, a bot plays its next moves without thinking (the exam looks at a pot of 5 blinds one time in four and counts it four times). So its notes come from hands that were partly played by its file. The last exams measured that at +0.10 ± 0.10. The word `--awake yes` lets the bots think there too; whether it is needed is measured tonight.

**Proof on practice seeds, with small lab files** (`ruler.py`; nothing here says anything about our real bot):

Being played tonight. In the engine's own tests on small games it is done: the chips of the ruler are those of the two bots' own sessions to the last digit, and the priced lead is 49 ± 93 from two separate counts, at a lead of 2,178 ± 131.

## Which tables, how many hands

| | Hands a table and test | One hand is off by | Error in one test | Both tests |
| --- | ---: | ---: | ---: | ---: |
| formula | 225,000 | 3.00 bb | 0.63 | 0.45 |
| amateur | 210,000 | 2.90 bb | 0.63 | 0.45 |
| learned | 75,000 | 1.75 bb | 0.64 | 0.45 |
| the three together | | | 0.37 | 0.26 |
| strong files, each of four tables | 20,100 | 0.60 bb | 0.42 | 0.30 |
| all of them together; the strangers alone | | | | 0.15; 0.17 |
| one strong file among five of the bot | 15,000 | 0.60 bb | 0.49 | 0.35 |
| all of them together; the strangers alone | | | | 0.17; 0.20 |

**First estimates.** The noise is that of the braver council's first look on `five`, times 0.7 because the ruler is calmer.

**Beside the tables:**
- **The attackers** know our file and nobody's notes. Against them no council ever opens, so the two bots are one and the same bot to them. Both play 3,200 hands against each, and every figure must be the same to the last digit. If one digit differs, the exam says nothing. How much they win from today's best stands in its own exam ([`../thinker/RESULTS_FIVE.md`](../thinker/RESULTS_FIVE.md)): fcpa6 10.59 ± 1.70 less than from the bot without thinking, wide-T 155 ± 35 less than from R+. That saves about 40 core hours.
- **The exam's look at itself:** a bot that is bad for certain must be refused; the count must agree with plain chips at three tables; the file under a second name must read exactly 0 everywhere; what `D`'s thinking adds must be seen, in one chair and by two counts; at the weak tables and among strong files the ruler must agree with the plain chips of the same sessions; and two parts are played twice, digit for digit. If one of these fails by 3 errors, the exam says nothing. With nine such comparisons that happens to a healthy exam about 2 or 3 in 100 times.
- **People who bet the least** (`folk:tiny`) sit beside the exam and decide nothing.
- A bad file under the good council ("cut") doesn't sit again: file, council models and limits are those of `five`'s exam, where the limits refused it.

**Whose cards and people.** Deals 1,320,481 to 1,320,508, one seed a part. Weak players 1,316,738 in test 1 and 1,316,739 in test 2: no exam has judged on them. The folk's sealed people play nowhere. Practice: 1,320,521 to 1,320,540, with the practice people.

## The chances of a pass

Made-up exams with these errors, read by the very program that reads the real one (`sizes.py`):

| The new bot is truly better by (formula, amateur, learned) | Chance of a pass | What refuses it most often |
| --- | ---: | --- |
| +2 at each of the three | 96% | one stranger among five of it (3%) |
| +4 at each of the three | 96% | one stranger among five of it (3%) |
| +6 at each of the three | 96% | one stranger among five of it (3%) |
| +2 at formula and learned, 0 at amateur | 73% | no clear win (23%) |
| +2 at formula and learned, -1 at amateur | 29% | no clear win (64%) |
| +2 at formula and learned, -2 at amateur | 1% | amateur (97%) |
| +4 at formula and learned, 0 at amateur | 95% | one stranger among five of it (3%) |
| +4 at formula and learned, -1 at amateur | 59% | amateur (38%) |
| +4 at formula and learned, -2 at amateur | 2% | amateur (97%) |
| +6 at formula and learned, 0 at amateur | 95% | one stranger among five of it (3%) |
| +6 at formula and learned, -1 at amateur | 59% | amateur (38%) |
| +6 at formula and learned, -2 at amateur | 2% | amateur (97%) |
| nothing at all | 0% | no clear win (100%) |
| +4 at each of the three, and 0.4 worse among strong files | 48% | the strangers alone (47%) |
| +4 at each of the three, and a strong file alone wins 0.4 more | 38% | one stranger among five of it (57%) |

So with these sizes a real gain of 2 or more shows almost always. What decides is `amateur`: if the new bot is really 1 worse there, it is a coin toss, and at 2 worse it is refused, as it should be.

## What it costs

| Part | Core hours |
| --- | ---: |
| formula | 50.0 |
| amateur | 46.7 |
| learned | 16.7 |
| strong | 15.6 |
| alone | 18.3 |
| attackers | 2.7 |
| looks at itself | 7.7 |
| tiny | 3.3 |
| **all** | **161** |

One rented machine with 64 cores: 2.88 hours, $4.35. One free machine with 4 cores: 40 hours. Of these free machines ten: 4.0 hours.

## Trade-offs (the owner's four safeguards)

1. **Fewer hands among strong files than the last exams had** (20,100 and 15,000 a table and test; the older rule for sizes says never under 50,000, because luck passes more often in short runs). A win among strong files isn't what this council is for. The limits there need no more. The price is a chance of about one in twenty-five that a bot which is as good as today's is refused by bad luck.
2. The attackers are cited, not played whole. Cost: none as long as every digit agrees, and the exam checks that itself.
3. Small pots are played on without thinking where nobody looks: see "The ruler".
4. The hole finders can't sit against a bot with a memory. The page says so. `five` itself passed them.

**The free check before paying:** the first look of the braver council ([`../../council/bold/`](../../council/bold/)) against every kind of weak player; the job itself was played here in miniature. **Coverage:** three weak kinds, four strong files (three of them strangers), both seatings, two attackers with bets off our menu. **Review:** not asked for under $10. It is a new pipeline only in its ruler, and that is proved above.

## On the day

1. **The council's safety test is read.** If the words use `bold`, that word comes off the list `NOT_IN_AN_EXAM` in `tools/exam/make_config.py`, in the same commit as step 2 and not before: the list says that a word's own safety test hasn't passed. Its test in `tools/exam/tests/test_fourth.py` changes with it.
2. `python3 docs/research/runs/exam/braver/braver.py choose 'WORDS'` writes the words into `settings.json` and nothing else. If the words need engine code that this branch doesn't have, merge it first.
3. `python3 -m pytest tools/exam/tests/test_braver.py`, then the miniature once more (below), then `"ENGINE"` in `plan.json` becomes `git rev-parse HEAD:engine`. Commit, push. From here on nothing changes.
4. Launch as [`../../lab_machine/LAUNCH.md`](../../lab_machine/LAUNCH.md) says, with `L=docs/research/runs/lab_machine/lab.py`, `J=docs/research/runs/exam/braver`: `python3 $L --job $J price`, `settings`, `ready`, launch. `ready` asks `braver.py closed` and refuses while a word is missing or the engine is another one.
5. If the machine stops, the same launch goes on: a piece that is there isn't played again. What is still missing at the cap: `braver.py missing FOLDER` says which commands a free machine needs.
6. When all is there: `braver.py gather FOLDER docs/research/runs/exam/braver/rows`, commit the rows unread, then `braver.py read > docs/research/runs/exam/braver/RESULTS.md`, once.
7. On free machines instead: `PART="formula-1" bash docs/research/runs/exam/braver/braver.sh`, one or more parts a machine.

## Tried here

Tonight.
