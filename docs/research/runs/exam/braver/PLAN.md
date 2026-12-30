# The exam of our best bot with a braver council

**Status: the sizes and the kit stand for tonight's likely words; the last rehearsal on the new engine is running (30 December 2026, 00:13 UTC). Nothing is launched, nothing counted is played.**

**Like you're five.** Our best bot has a small council of helpers that watches the other players. When somebody plays badly, the council tells the bot to take more from them. Today the council is careful. We have a braver one, which dares sooner and more. This exam lets both bots play the same cards and asks two things: does the braver one win clearly more from weak players, and does it stay as good as before against strong ones? Only the council's words are missing. Until they are set, the program refuses to play a hand that counts.

**The price:** one rented machine with 64 cores: about 2.7 hours, about $4.10, never more than $4.50 (its cap, 3 hours). Or free machines with 4 cores, $0: twenty need about 3.3 hours, sixteen about 4. What is still missing if the rented machine reaches its cap goes to free machines, for $0.

## Who sits

| | The new bot | Today's best |
| --- | --- | --- |
| File, mend, thinking | `five`, its own mend for very big raises, `D`'s thinking on every street after the flop | the same |
| Council | today's, with **other words** (`words` in `settings.json`) | `pays=0.06&credit=7.5` |

Today's best is the bot of [`../thinker/FROZEN_FIVE.md`](../thinker/FROZEN_FIVE.md) to the letter; a test holds the two names against each other. The new bot is the same name with other words in one place. The likely words: `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&calls=off&bluffs=off&pull=1:1:0.03`, perhaps with `bluffs=agree` instead of `calls=off&bluffs=off`, perhaps without `lent=1`, perhaps at another price. A test chooses each of these forms. What they mean: an open hand, on which the council may play its own way, costs 0.19 blinds if we surely sit alone, and 25 times that (4.75 blinds) while all five could be ours. Everybody starts with 60 blinds of trust, today with 7.5; with `lent=1` that is shared too, so 12 while all five could be ours. Words can only price, trust and listen: one that stands in today's council already (which models, how far, its gate) is refused, and so is a council without a price or a credit.

## The rule: the owner's lines for bots that think, not one word new ([`../thinker/PLAN.md`](../thinker/PLAN.md), "The rule"; [`../thinker/NEXT.md`](../thinker/NEXT.md))

- **A clear win:** 2.5 errors in test 1 and 2.5 again in test 2 on fresh cards, at the three weak kinds together or among the four strong files together. Among strong files the three strangers alone must say it too, with 2 errors.
- **No weak kind 2 worse.** Strong files, and the strangers alone, not 0.75 worse. One strong file alone among five of the bot wins at most 0.75 more. fcpa6 at most 5 more, wide-T at most 20 more than from the fixed file R+. Errors are included in every one of these.
- The table limits hold against today's best, against today's bot without its thinking, and against the fixed file, so that nobody gets worse in small steps.
- One look, when every row is there. The page says nothing before.
- **Somebody who fakes weakness** doesn't sit here. His test is its own, and how safe is safe enough is the owner's to say. Until his line is in the settings, a pass reads "not to be adopted yet".

## What the new words may break, and which part would see it

| The harm | Would this exam see it? |
| --- | --- |
| **Strong strangers.** A strong stranger is surely unlike us sooner or later. Then a hand costs 0.19 blinds, and 60 blinds of trust last for more than a session of 300 hands (today: 0.06 and 7.5, about 125 hands). So among strong strangers the account no longer shuts the council; only its gate and its hedge do | **Yes, this is what the strong tables are for.** Three of the four seat strangers, in both seatings, 24,000 hands a table and test. A true loss of 0.4 is refused four times in ten, 0.75 nearly always. In the practice the new bot moved otherwise than today's in 1 hand of 200 at the stranger's table. **Not seen:** tables with weak and strong players mixed |
| **Five of ours and an attacker.** A hand costs 25 prices, so 60 blinds of trust are about 12 hands (with `lent=1` 2 or 3), then as many as gifts pay for | **Half.** fcpa6 and wide-T sit with five of ours, in sessions of 20 hands. In the practice both met the very same bot as today, to the last digit. fcpa6 also sits in sessions of 300 hands, beside the exam (the same bot there too, in 2,400 hands). **Not seen:** a player who fakes weakness until the council opens. His test is its own. Neither are two, three or four of ours at one table |
| **One strong player and five of ours** (four mates in the new bot's chair). If a mate were taken for a stranger, a hand would cost 16 or 9 prices instead of 25 | **Yes,** the seating "one strong file among five of the bot", same hands, same limit of 0.75 |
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
| amateur | 160,200 | 6.40 bb | 1.60 | 1.13 |
| learned | 45,000 | 4.30 bb | 2.03 | 1.43 |
| the three together | | | 1.19 | 0.84 |
| strong files, each of four tables | 24,000 | 0.60 bb | 0.39 | 0.27 |
| all of them together; the strangers alone | | | | 0.14; 0.16 |
| one strong file among five of the bot | 24,000 | 0.60 bb | 0.39 | 0.27 |
| all of them together; the strangers alone | | | | 0.14; 0.16 |

**How the errors were guessed.** No hand of the new words has been played by this ruler on `five`, so these are worked out, not measured.
- The rented rows hold 80 sessions of 300 hands a kind on `five` with near relatives of the new words, at a credit of 30 and 60. Their lead over today's council was off by 7.1 to 7.4 big blinds a hand at `formula`, 7.4 to 7.8 at `amateur` and 4.9 to 5.2 at `learned`. `pull=` adds about a tenth. Only the spread was taken from there, not who leads.
- Those rows look at pots from 20 blinds up and don't think. This ruler looks at smaller pots too, so no single lucky hand counts for so many. By the last exam's rows that takes a third off. In the practice of a relative on the real file it took off two thirds at `formula`, half at `learned` and nothing at `amateur`, where one session of eight weighed 276 blinds.
- **Taken: three quarters.** If it is the whole, every error at the weak tables is a third larger, and `amateur` is at 1.5 instead of 1.1. The exam's errors come from its own rows, never from this table.

**Smaller pots are looked at, at the weak tables:** from 10 blinds at `formula` and `learned`, from 5 at `amateur`, instead of 20.

**A move that differs is played on 50 times at the weak tables** (300 among strong files). Which cards come matters far more than how often one move is played on: that part made less than a twentieth of the spread, and took 4 hours in 10. The proof above holds with 60.

**What isn't as asked: 0.6 at each weak kind in each test doesn't fit in $5 and 3 hours.** The braver the council, the louder its hands: with these words it would take about 800 core hours. It isn't needed either. A lead of 20 or more shows at once, so `formula` and `learned` get few hands, and `amateur`, the one table that can refuse the bot, gets most.

**Beside the tables:**
- **The attackers** know our file and nobody's notes. fcpa6 plays 20,000 hands and wide-T 8,000, in sessions of 20 hands. If the two bots are one and the same bot to them, to the last digit, the page says so. If not, what counts is what they win more, error included, against the limits. What they win from today's best stands in its own exam ([`../thinker/RESULTS_FIVE.md`](../thinker/RESULTS_FIVE.md)): fcpa6 10.59 ± 1.70 less than from the bot without thinking, wide-T 155 ± 35 less than from R+.
- **fcpa6 in sessions of 300 hands** (30,000 hands) sits beside the exam and decides nothing. In 20 hands a council has hardly begun to know him.
- **The exam's look at itself:** a bot that is bad for certain must be refused; the count must agree with plain chips at three tables; the file under a second name must read exactly 0 everywhere; what `D`'s thinking adds must be seen, in one chair and by two counts; at the weak tables and among strong files the ruler must agree with the plain chips of the same sessions; and two parts are played twice, digit for digit. If one of these fails by 3 errors, the exam says nothing. With six such comparisons that happens to a healthy exam about 2 in 100 times.
- **People who bet the least** (`folk:tiny`) sit beside the exam and decide nothing.
- A bad file under the good council ("cut") doesn't sit again: file, council models and limits are those of `five`'s exam, where the limits refused it.

**Whose cards and people.** Deals 1,320,481 to 1,320,510, one seed a part. Weak players 1,316,738 in test 1 and 1,316,739 in test 2: no exam has judged on them. The folk's sealed people play nowhere. Practice: 1,320,521 to 1,320,540, with the practice people.

## The chances of a pass

Made-up exams with these errors, read by the very program that reads the real one (`sizes.py`):

| The new bot is truly better by (formula, amateur, learned) | Chance of a pass | What refuses it most often |
| --- | ---: | --- |
| +40, +4, +25 | 99% | one stranger among five of it (0%) |
| +40, +2, +25 | 94% | amateur (6%) |
| +40, +0, +25 | 43% | amateur (57%) |
| +40, -1, +25 | 14% | amateur (86%) |
| +40, -2, +25 | 3% | amateur (97%) |
| +40, -4, +25 | 0% | amateur (100%) |
| +15, +4, +10 | 99% | one stranger among five of it (0%) |
| +15, +0, +10 | 43% | amateur (57%) |
| +7, -4, +6 | 0% | amateur (100%) |
| +6, +6, +6 | 98% | no clear win (1%) |
| +4, +4, +4 | 64% | no clear win (34%) |
| +2, +2, +2 | 5% | no clear win (95%) |
| nothing at all | 0% | no clear win (100%) |
| +40, +4, +25, and 0.4 worse among strong files | 57% | the strangers alone (40%) |
| +40, +4, +25, and a strong file alone wins 0.4 more | 58% | one stranger among five of it (39%) |

**So it is decided at `amateur`.** If the first look is right (+41 ± 8 in the mean of four weak kinds, no thinking), the clear win is there twice over. Then the bot passes if it is truly 2 or more ahead at `amateur`. If it is level there, a pass is a coin toss, because the error counts against it. If it is 2 or more behind there, it is refused, as it should be. **Before launching, look at `amateur` alone in the looks so far.** With small leads (+4 at each) these louder words pass only two times in three.

## What it costs

| Part | Core hours |
| --- | ---: |
| formula | 15.0 |
| amateur | 53.4 |
| learned | 11.2 |
| strong | 18.7 |
| alone | 29.3 |
| attackers | 8.0 |
| looks at itself | 7.3 |
| beside the exam | 5.0 |
| **all** | **148** |

One rented machine with 64 cores: 2.67 hours, $4.03. Free machines with 4 cores, whose cores are 1.5 times slower: one 55 hours, 12 machines 5.1, 16 machines 4.0, 20 machines 3.3, 24 machines 2.8, from the start to the last row.

The seconds a hand were worked out from the practice here, the practice of a relative on the real file and the last exam's rows, with a fifth on top. **Memory:** the new words take no more than today's (see "Tried here").

## Trade-offs (the owner's four safeguards)

1. **Fewer hands among strong files than the last exams had** (24,000 a table and test; the older rule for sizes says never under 50,000). A win among strong files isn't what this council is for, and the limits there need no more. The price: a true loss of 0.4 among strong files is let through more than half the time.
   - **If a strong table shows many different moves** (more than 1 hand in 50), its error grows, and a bot that is level may be refused by bad luck. The page then names the strong table. Nothing is added afterwards: another look at more hands would be a new exam on new seeds, and the owner's to ask for.
2. **Bigger errors at the weak tables than asked** (1.6 to 2.5 instead of 0.6 in each test), because these words are louder and one machine has 3 hours. Nothing is let through more often: the 2.5 errors stay. A small lead is missed more often, see the chances.
3. **A differing move is played on 50 times instead of 300 at the weak tables.** Cost: under a twentieth of the spread.
4. The attackers play fewer hands than in the last exams (20,000 and 8,000). As long as the two bots are one bot to them that costs nothing. If they aren't, the error may refuse a bot that is good.
5. Small pots are played on without thinking where nobody looks: see "The ruler".
6. The hole finders can't sit against a bot with a memory. The page says so. `five` itself passed them.

**The free check before paying:** the first look of the braver council ([`../../council/bold/`](../../council/bold/)) against every kind of weak player; the job itself was played here in miniature. **Coverage:** three weak kinds, four strong files (three of them strangers), both seatings, two attackers with bets off our menu. **Review:** not asked for under $10. It is a new pipeline only in its ruler, and that is proved above.

## On the day

With `L=docs/research/runs/lab_machine/lab.py` and `J=docs/research/runs/exam/braver`, from the repository's root:

1. **The words' safety test is read,** and the owner has said that it is safe enough to be examined.
2. **The words go in**, each that stands on the list `NOT_IN_AN_EXAM` by its name:
   ```
   python3 $J/braver.py choose 'pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&calls=off&bluffs=off&pull=1:1:0.03' copies counts lent pull
   ```
   `lent`, `pull` and `sure` are named only if they stand in the words; `calls`, `bluffs` and `agree` never. One name too few or too many is refused, and the refusal says the right ones. The list itself stays as it is for every other exam. `settings.json` changes and nothing else.
3. `python3 -m pytest tools/exam/tests/test_braver.py`, then commit and push. `"ENGINE"` in `plan.json` names the engine that was tried here. **If the engine has changed since,** the miniature runs once more (below) and `"ENGINE"` becomes `git rev-parse HEAD:engine`.
4. **The mend, once** (no run has made it, so it isn't in the bucket yet; it lies on the owner's Mac): `python3 $L --job $J put five-mend ~/bots/five/big.patch`. It checks the file's 18,115,954 bytes and its sha256 first.
5. `python3 $L --job $J files` **must say that all files are there, `five-mend` too.** Then `price` and `settings`.
6. **Launch**, as [`../../lab_machine/LAUNCH.md`](../../lab_machine/LAUNCH.md) says: `python3 $L --job $J ready && python3 -m tools.cloud --settings SETTINGS launch`. `ready` asks `braver.py closed` and refuses while the words are missing, a name is wrong, or the engine is another one.
7. The end of a good run: `steps.txt` says `ALL PLAYED`, and `python3 $L --job $J result RESULTS` lists build and play as done.
8. If the machine stops, the same launch goes on: a piece that is there isn't played again. What is still missing at the cap: `braver.py missing FOLDER` says which commands a free machine needs.
9. When all is there: `python3 $L --job $J rows RESULTS ROWS`, then `braver.py gather ROWS/rows docs/research/runs/exam/braver/rows` (once more for each free machine's rows), commit the rows unread, then `braver.py read > docs/research/runs/exam/braver/RESULTS.md`, once.
10. **On free machines instead: ready to be split today.** `python3 $J/braver.py machines 20` says what each of 20 machines plays, and the third one gets `MACHINE=3/20 bash docs/research/runs/exam/braver/braver.sh`. The same command goes on after a stop. Each commits its folder `rows/` unread. The reader says nothing, and names what is missing, until the last row is there.
    - **How many:** twenty play the whole exam in about 3.3 hours, eighteen in 3.5, sixteen in about 4. A machine that starts later or runs slower than reckoned (cores 1.5 times slower than rented ones) ends later by as much.
    - **What each needs:** 4 cores, 15 GB of memory, 15 GB of free disk. On it before the start: `five` in its small form (`~/bots/five/strategy.bps`, 0.75 GB) and its mend (`~/bots/five/big.patch`, 18 MB) on every machine; `big-tree` in its small form (0.99 GB) and our two strangers (0.4 GB, and 5.9 GB as the full file) where they sit, which `machines 20` shows: with 20 machines the large stranger on 1 to 10, the small one on 10 to 20, `big-tree` on five. The engine and the card tables are built there, about 20 minutes. Machines 1 to 3 also make the outside bot's file themselves: 28.3 GB fetched, twice, about 50 minutes, 20 GB more disk for a while and 11 GB of memory.
    - A part whose file isn't there waits and stops nothing else.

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
- **Among strong files and with five of ours it is nearly today's bot.** So the limits there should hold, unless a real stranger opens the council more often than the small one did.
- **Memory:** 1.7 GB for the whole program at the weak tables and 2.5 GB with a stranger's file, both bots in it.

**The job in miniature** (small lab files, practice seeds, 2 sessions of 20 hands a part, 4 cores; the small stranger sits for the outside bot too):

```
L=~/braver-lab bash docs/research/runs/exam/braver/lab.sh                                                    # the small files, about 25 minutes
python3 docs/research/runs/exam/braver/braver.py lab ~/braver-lab                                            # the settings for them
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/braver try FOLDER                # build and play, about 20 minutes
```

- The job in miniature with the first of the likely words is running.
- The rehearsal before it was killed hard in the middle of two parts and started again with the same command: what was there stayed as it was, and it went on with those two.
- With parts missing, the page gives no verdict and names them, and `braver.py missing` prints the commands that play them on a free machine.

**The reader** (`tools/exam/tests/test_braver.py`, 34 tests): a made-up win passes, a made-up tie isn't adopted, and each broken limit is named and refuses a clear win, the attackers' too. A missing row, a changed engine and a ruler that is 3 errors off its second count each leave the page without a verdict. No counted hand can be played while the words are missing, or while a word that stands on the list wasn't named.
