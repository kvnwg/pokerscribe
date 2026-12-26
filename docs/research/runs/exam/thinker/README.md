# The exam for a bot that thinks (25 and 26 December 2026, $0)

**Status: the trial is playing, 10 of its 23 rows are in (26 December, 02:05 UTC).** Nothing here is a verdict about a bot, and no rule of the exam changes by this page. At its end stands a proposal for the owner.

## In plain words

**The problem.** Our exam plays millions of hands, because luck is large and skill is small. A bot that only looks its moves up answers at once. A bot that thinks needs about a second a hand, so the same exam would cost hundreds of dollars, or be too short to see anything.

**The way out.** A bot that thinks is our file plus a few moves that it changes. All it wins or loses against the file comes from those moves. So let it play its own hands, and each time it changes a move, play the hand on from there a thousand times both ways, with the quick file in the seat. That costs almost nothing, because nobody thinks in those thousand hands. Add the differences up. On average that is exactly what the bot wins more than its file, and most of the luck is gone.

**Does it work?** So far yes:

- A bot that changes nothing reads exactly zero, on a million hands.
- Bots that we know read the same as in plain play: +37.7 against +37.4 for the one that shines among its own copies, -16.4 against -16.4 for the one we broke on purpose, +13.2 against +14.5 for our council.
- One thing isn't shown yet: that this way also catches the bot that beats only its own copies. On our small lab file that bot wins among strangers too, in both ways of counting. The real best file has to say it, and that takes a few minutes on a machine that has it.
- Real search needs 20 to 50 times fewer hands than plain play for the same certainty, and about half of the thinking can be saved on top.

**What it costs.** For one table and a certainty of ± 0.5 big blinds per 100 hands: about 8 to 24 core hours, **$0.30 to $0.90**, where plain play needs about $37. A whole exam as strict as today's comes to about **$4 to $10** without the attackers. Those are being measured now.

**What it can't do.** It compares the thinking bot with its own file, so the file itself still sits today's exam. And the other players must be ones that forget a hand when it ends, as all of today's do.

## The ways side by side

All for one table of five others, and an error of **0.5 bb/100**. "Core hours" are one processor core for an hour; a rented machine has 64 and costs about $2.30 an hour, so 100 core hours are about $3.80. Prices are for a full-size file with the search of `S_off`, which took 1.58 core seconds a hand in the runs of December (`../../s1b/searcher_check/PLAN.md`). **M** is measured, **E** is worked out from measured figures.

| Way | Hands | Core hours | What it could get wrong | What is proven |
| --- | --- | --- | --- | --- |
| **1. Chips, as today:** the bot and its file on the same cards and dice, all-in equity | 2.3 million (E, from ± 2.00 on 144,000 hands) | 1,010 | Nothing. It is the yardstick | Every exam so far |
| 2. Chips with early stops (the four looks) | 1.7 to 2.2 million (E) | 750 to 950 | Nothing new | Registered since 3 December. Saves only when the bot is much better, or no better at all |
| 3. AIVAT on top of the chips | 1.1 million (E, 0.48 of the hands) | 490 | The searcher must report its true chances at every decision. Not checked for a searcher | Validated for plain files alone. A check for searchers would itself cost millions of hands |
| 4. More seats a deal | The same hands in fewer deals | 1,010 | The bot then plays copies of itself in the other seats: another question | Duplicate play is standard here. It saves hands of files, but each seat of a searcher thinks for itself |
| 5. A cheaper search: fewer rounds, kept solves | As the way it is used with | A half to a fifth of any line (E) | It is another bot unless the same moves come out. "Equal" has to be shown at a table too | Nothing. Only worth it for the bot itself, not for the exam |
| 6. The truth test on the river (`../../search_next/river/truth/`) | 20 to 80 times fewer than chips (M) | 15 to 50 | Rivers of two only. It says nothing about flop and turn | Agreed with all five matches it was held against |
| 7. Forks, everybody's cards as dealt | 930,000 (M, practice on a tiny file) | 410 | As line 9 | Exact on small games. This is how the council's changes were priced |
| 8. Forks, the bot's own hand averaged | 79,000 to 217,000 (M, the trial) | 35 to 95 | As line 9, but the others' chances needn't be known | As line 9 |
| **9. Forks, all hands averaged** | **35,000 to 110,000** (M, the trial) | **15 to 47** | The others must not remember, and their chances must be known for every hand. The file must be the one under the bot. A bug in the instrument: that's what the trial is for | Exact on small games; the trial below |
| **9b. The same, small pots looked at less often** | More hands, most of them without thinking | **8 to 24** (E, from the trial's hands) | As line 9 | The weights are tested. The saving is worked out from the hands played, not yet played itself |

**Way 9 is the one, with 9b on top.** The others cost ten to a hundred times more, or see only a part. A first practice on a tiny file had promised 9,000 to 14,000 hands. **That was too good:** on the trial's file one hand spreads twice as wide.

## The idea, in plain words

The bot that thinks is the plain file plus a few decisions that it makes otherwise. All it wins or loses against the file comes from those forks. So:

1. Let the bot play its hands.
2. Wherever its mix of moves differs from the file's, play both moves out many times, **with the file in the seat from there on**. That costs microseconds, because nobody has to think.
3. Add up the differences.

That sum is, on average, **exactly** what the bot wins more than the file, not nearly. A later thought of the bot's isn't lost: it is counted at its own fork. The luck that both would have had falls out, and that luck is most of the noise.

As a formula, with `v(m)` the value of a move when the file plays on:

```text
bot - file = mean over the hands the bot plays of the sum over its decisions of [ sum over moves m of (bot's chance of m - file's chance of m) x v(m) ]
```

It holds for one seat, for five seats at once, and for a bot together with an attacker who adapts to it. It needs a file, cards and opponents without memory. The bot itself may remember.

`engine/crates/exam/src/forks.rs` is the instrument, `engine/crates/exam/examples/forks.rs` the program. `engine/crates/exam/tests/forks.rs` checks:

- on Kuhn poker with two and three players and on Leduc poker, over every card and every move: the forks add up to the difference to the last digit, for the bot alone, for one of the others among bots, and for a bot with an attacker who changes too;
- in Hold'em with made-up players: the forks give what the chips give, at each kind of table, and a bot that changes nothing reads exactly 0.

## Two questions of the manager's (25 December, 23:00 to 23:40 UTC)

### Opponents who remember

**Today's exam has none.** The strong files, the three kinds of weak players and the two attackers forget each hand when it ends, so the sum is exact at every table of it. The bot itself may remember.

If one day a council sits in the other seats, or an attacker who learns during the session, the forks miss **one** term: his notes. He has watched the bot, not the file, so he plays the later hands a little otherwise. The whole is exact again as

```text
bot - file = the forks inside each hand, with his notes as they are at that moment
           + what the plain file wins from him when his notes are about the bot, minus what it wins when they are about the file
```

- **No seat has to be played in full.** In the second line nobody thinks: keep his notes at some hands of the sessions that the bot has played anyway, and let the plain file play against them.
- It holds to the last digit on Kuhn poker (two and three players) and Leduc poker, for a second hand that depends on what was noted in the first (`against_others_who_remember...` in `engine/crates/exam/tests/forks.rs`).
- **How large is it if somebody forgets it?** As large as his notes are worth against that seat, no more. For the council among strong files that is small: all it does there is worth +0.05 ± 0.06 (`../next/RESULTS.md`), and a bot that searches is a strong player too. For an attacker who learns nothing small is promised, so there the second line must be played.
- **An attacker who learns can't know more than ours.** fcpa6 and wide-T know the bot's chances for every hand from the first deal on. A learner would have to be a better *attacker*, not a better listener. That hole is the same for a plain file.

### How many hands of thinking for "clearly", twice

For a chance of 80% that **both** tests come out at 2.5 errors or more, the error of one test must be the true edge divided by 3.75. With the trial's spread at strong tables (1.06 bb a hand) and small pots looked at less often. The first price is for 1.58 core seconds a hand (`S_off` on the old full-size file), the second for 0.6 (full search on `big-tree` itself with values on the spot, as measured by the search helper on 26 December, `claude/search-road-1`). A machine with 64 cores costs $2.34 an hour.

| The bot is truly better by | Error a test | Hands, both tests | Core hours | Price | In chips, both tests |
| --- | --- | --- | --- | --- | --- |
| 5 bb/100 | 1.33 | 12,700 | 1.1 to 2.8 | $0.04 to $0.10 | 650,000 hands, $4 to $10 |
| 3 bb/100 | 0.80 | 35,000 | 2.9 to 7.7 | $0.11 to $0.28 | 1.8 million hands, $11 to $29 |
| 2 bb/100 | 0.53 | 79,000 | 6.6 to 17 | $0.24 to $0.64 | 4.1 million hands, $25 to $65 |
| 1 bb/100 | 0.27 | 316,000 | 26 to 69 | $0.96 to $2.54 | 16 million hands, $99 to $261 |

The hands count every hand dealt to the bot; about half of the thinking in them is skipped. The figures of 25 December stood on the tiny practice file and were three times smaller.

That is **one** question, the win alone. The limits ("no kind clearly worse"), the other seating and the attackers need more than the win does, so they set the size of the whole exam (`sizes.py`; the proposal at the end).

## The proposal, a draft (the attackers' sizes follow when their rows are read)

**For the owner to decide. Until then the exam's rules stay as they are.**

1. **The file first.** The file under the thinking bot sits today's exam as a plain file, or has sat it already.
2. **Then the thinking alone.** The same tables, the same two tests on other cards, counted by forks: thinking bot minus its file. Set against today's best or against R+, the two parts are added, errors included.
3. **The same bars as for a plain file.** 2.5 errors in test 1 and again in test 2, strangers at 2, at no kind of weak player below -2, among strong files not below -0.75. Today a searcher gets wider limits (-3 everywhere), only because a narrow one couldn't be paid.
4. **The known bad bots sit in every time.** The plain file must read exactly 0, the bot that only beats its copies and the one broken on purpose must be refused, `odd` must be 0, and a quick searcher must agree with its chips. Otherwise the exam says nothing.

Sizes (`sizes.py`, with the trial's spreads; the attackers and the file's own exam come on top):

| Hands a table and test | Core hours | Price | Passes if truly better by 2 everywhere | 2 among strong files, 0 at weak tables | 1 among strong files, 0 at weak tables | No better at all |
| --- | --- | --- | --- | --- | --- | --- |
| 24,000 | 48 to 126 | $1.76 to $4.63 | 56% | 41% | 7% | 0% |
| **50,000** | **100 to 263** | **$3.66 to $9.64** | **87%** | **86%** | 43% | 0% |
| 100,000 | 200 to 527 | $7.32 to $19.27 | 99% | 99% | 79% | 0% |

The tables with five of the bot against one strong file get a quarter of the hands, because five seats think there. Their spread is worked out, not measured yet (part 3 of the trial).

**What needs the owner's word:**

- That forks may decide for a bot that thinks. Today only chips may.
- That the measuring program may look at the weak players' chances on the judging seeds. The bot never sees them, only the counting does. Without that, "own hand averaged" does it with about 1.9 times the hands at the weak tables.

**What this exam can't see:** an opponent who remembers (see above), a bot whose thinking is cut off by a clock (it plays other moves on a slower machine, so it must think a fixed number of rounds), a fault that the file and the bot share (the file's own exam is for that), and everything today's exam doesn't see either: real people, and an attacker cleverer than our two.

## The trial: what is played, and how it is read

**Written on 25 December 2026, before the first counted hand.** A lab trial of the instrument. It says nothing about our real bots, because the files are small.

Who is measured against the plain file B:

| Name | What it is | What must come out |
| --- | --- | --- |
| `same` | B itself | Exactly 0 at every table, no hair more |
| `thinker` | The exam's known bad searcher: it takes everybody for a copy of itself | Among copies it wins a lot (the audit: about +30). Among strangers it must fail: not a clear win |
| `big-pot` | The searcher that is broken on purpose: its fault is in pots of three and more | Among copies clearly negative (the exam so far: -7.36 ± 0.86 on another small file) |
| `search` | Search after the flop in every pot of two, the setting of `S_off` in `../../s1b/searcher_check/` | Among copies clearly positive (R+: +8.04 ± 2.00). At the weak tables positive over the three together (R+ at the seven old tables: +4.82 ± 0.75). Among strangers: whatever comes out, it is the news |
| `council` | Today's council on B, with its notes, 300 hands a session | At `formula` clearly positive |

Rules:

1. **Clear** means 2.5 standard errors, the error counted over table numbers.
2. **The forks must agree with the chips** where the chips can be played in numbers: `thinker` (among copies and among strangers), `big-pot` and `council`. Apart by less than 3 errors of the difference. If one of them is apart by more, the instrument has failed, whatever else comes out.
3. `odd` must stay 0: a bot asked about all its hands at once says the same for its own hand as when it plays.
4. The figure is the way "all hands averaged". Beside `search` stands "own hand averaged": it needs no look into the others' heads, and on the exam's judging seeds nobody may open the weak players' books. It decides nothing here.
5. Each run is read once, at the size written here. A run that the clock stops is read as far as it came, by table number, and the page says so. How long a hand takes doesn't depend on who wins, so this doesn't lean to one side.
6. `both` minus `council` is reported, no bar hangs on it. It shows whether the question for our real best bot (does search add something on top of the council?) can be asked this way.
7. A repeat on fresh deals: the first tables of `search` are played a second time under other seeds, **and on another training of the lab file** (decided on 25 December, 23:40 UTC, before the first counted hand, so that other machines can play them at the same time). So the repeat also asks whether the reading hangs on one lab file. The two aren't added together.

8. **Added on 26 December, 01:36 UTC, after the rows of `search` among strangers and copies and the helper's part 2 had been read, and before either new row was played.** The chips say too little in the short rows of `search`, and two of the five are apart by 2 errors. So the same search code is held against chips in numbers, with settings that are quick: `quick` thinks a twentieth of the rounds, `river` only thinks on the last card. They are worse bots, which doesn't matter here. Rule 2 counts for both: apart by 3 errors or more, and the instrument has failed.

9. **Added on 26 December, 02:05 UTC, before it is played.** `thinker` on our real best file, `big-tree`, among five of the outside bot, where a machine has both. The exam knows this answer in kind: on R+ it lost -10.62 ± 0.68 against the stranger. It must come out **below 0 by 2.5 errors or more**, and agree with its chips by rule 2. If it wins clearly there, forks don't catch this bad bot, and the proposal falls.

| Seed | Table | Bots | Hands a number | Numbers | Pairs of play-outs |
| --- | --- | --- | --- | --- | --- |
| 1,318,970 | Five copies of B | `thinker`, `same` | 1,000 | 1,000 | 300 |
| 1,318,971 | Five of S | `thinker`, `same` | 1,000 | 1,000 | 300 |
| 1,318,972 | Five copies of B | `big-pot` | 500 | 200 | 1,000 |
| 1,318,973 | `formula` | `council` | 300 | 300 | 300 |
| 1,318,974 | Five of S | `search` | 20 | 250 | 1,000 |
| 1,318,975 | Five copies of B | `search` | 20 | 250 | 1,000 |
| 1,318,976 | `formula`, `amateur`, `learned`, each | `search` | 20 | 150 | 1,000 |
| 1,318,977 | One S among five of the bot | `search` | 20 | 100 | 1,000 |
| 1,318,978 | The attacker fcpa6 against five of the bot | `search` | 20 | 200 | 100 |
| 1,318,979 | The attacker wide-T against five of the bot | `search` | 10 | 100 | 100 |
| 1,318,987 | `amateur`, `formula`, `learned`, each, if the night is long enough | `council`, and `both`: the same council with `search` wherever it would play as the file | 300 | 40 | 300 |
| 1,318,984 to 1,318,986 | As 974 to 976, the repeat | `search` | the same | the same | 1,000 |
| 1,318,980 | Five of S | `quick` | 500 | 200 | 300 |
| 1,318,982 | Five of the outside bot, `big-tree` in the seat (a helper) | `thinker`, `same` | 1,000 | 500 | 300 |
| 1,318,981 | `amateur` | `river` | 2,000 | 250 | 300 |

`trial.sh` plays them, and `read.py` reads them. The main machine plays 970 to 976 and 978. The rest can go to helpers, each with `PART=N bash helper.sh`:

| Part | Rows | Needs |
| --- | --- | --- |
| 1 | `strangers-2`, `copies-2` | B and S of its own |
| 2 | `formula-2`, `amateur-2`, `learned-2` | B of its own |
| 3 | `lone`, `wide-t` | B and S of its own |
| 4 | `both` at the three weak tables | B of its own |

A part that nobody takes is played on the main machine afterwards.

## The trial's results

Each row read once when it was complete, bb/100 more than the plain file B in the same seat on the same cards. "Spread" is that of one hand in big blinds, and the last column says how many hands an error of 0.5 takes.

| Row | Hands | Forks, all hands averaged | Chips on the same hands | Apart | Spread: forks, chips | Hands for ± 0.5: forks, chips |
| --- | --- | --- | --- | --- | --- | --- |
| `thinker` among copies | 1,000,000 | **+37.65 ± 0.28** | +37.41 ± 0.84 | +0.24 ± 0.80 | 2.80, 8.38 | 314,000, 2.8 million |
| `big-pot` among copies | 100,000 | **-16.42 ± 0.38** | -16.44 ± 1.57 | +0.02 ± 1.55 | 1.21, 4.98 | 59,000, 1.0 million |
| `thinker` among strangers | 1,000,000 | **+12.41 ± 0.24** | +13.86 ± 0.84 | -1.46 ± 0.81 | 2.44, 8.36 | 238,000, 2.8 million |
| `council` at `formula` | 90,000 | **+13.17 ± 0.61** | +14.45 ± 1.43 | -1.27 ± 1.26 | 1.82, 4.30 | 132,000, 739,000 |
| `search` among strangers | 5,000 | **+3.96 ± 1.32** | +8.31 ± 8.84 | -4.35 ± 8.92 | 0.93, 6.25 | 35,000, 1.6 million |
| `search` among copies | 5,000 | **+6.05 ± 1.68** | -16.90 ± 11.39 | +22.95 ± 11.48 | 1.19, 8.05 | 57,000, 2.6 million |
| `search` at `formula` | 3,000 | +3.04 ± 2.08 | +10.21 ± 14.13 | -7.17 ± 14.04 | 1.14, 7.74 | 52,000, 2.4 million |
| Another training, played by a helper: `search` at `formula` | 3,000 | -1.64 ± 2.26 | +19.94 ± 10.44 | -21.58 ± 9.86 | 1.24, 5.72 | 61,000, 1.3 million |
| The same at `amateur` | 3,000 | -0.13 ± 3.00 | -4.92 ± 13.48 | +4.78 ± 12.85 | 1.65, 7.39 | 108,000, 2.2 million |
| The same at `learned` | 3,000 | +2.63 ± 1.85 | +1.77 ± 15.50 | +0.86 ± 15.35 | 1.01, 8.49 | 41,000, 2.9 million |

`same` read exactly 0 on all 2,000,000 hands, and `odd` was 0 in every row.

What it says so far:

- **Rule 2 holds.** The four rows with chips in numbers (`thinker` twice, `big-pot`, `council`) are apart by 0.3, 1.8, 0.0 and 1.0 errors. In the short rows of `search` the chips are too noisy to say much; the largest gaps there are 2.0 errors (copies) and 2.2 (`formula`, the repeat), on opposite sides. Two rows more hold search itself against chips in numbers (rule 8).
- **One expectation of mine was not met: `thinker` clearly wins among strangers here, +12.41.** It is not the counting, the chips say the same. It is the lab file. B has 10 card groups, so there is much that any thinking repairs. The audit had seen this (`../../audit_2026_12_23/APPENDIX.md`: with 10 groups the thinker keeps +4.0 ± 2.6 and +6.6 ± 4.0 among strangers, with 200 groups it loses), and I overlooked it when I wrote the table. **So this trial hasn't shown yet that the forks catch the bad bot that beats only its own copies.** That needs a file with 200 groups in the seat: rule 9. It also means that a win of `search` among strangers on this lab file promises nothing for `big-tree`.
- **Search among copies is clearly positive** (3.6 errors), as it had to be, and so it is among these strangers (3.0).
- **At the weak tables the repeat shows nothing clear:** the three together +0.29 ± 1.39. "Positive over the three together" isn't met there. The main machine's own three tables follow.
- **A few hands make most of the noise.** In 5,000 hands the ten largest forks hold about 70% of it. They come from pots that were big from the start, and those cost next to no thinking. That is why looking less often at small pots saves half.

## Seeds

The block 1,318,961 to 1,319,000, "exam-thinker" in `../../../seeds.json`. Weak players come from the exam's tuning range alone (1,316,601), never from its judging or sealed ranges.

| Seed | For |
| --- | --- |
| 1,318,961 and 1,318,962 | The card tables of the lab file B and of the stranger S |
| 1,318,963 and 1,318,964 | The training of B and S |
| 1,318,965 | B's leaf tables |
| 1,318,966 to 1,318,969 | Practice and the tests. Never counted |
| 1,318,970 to 1,318,982, 1,318,984 to 1,318,987 | The trial, by the table above |
| 1,318,988 to 1,318,999 | The helpers' own lab files, three for each part: B, its leaf tables, S (`helper.sh`) |
| The rest | Held |

## The lab files

`lab.sh` makes them: the tree of our best bot (`six-mwi`) on card tables with ten groups. B is the file under the searcher, with its leaf tables. S is a stranger, trained on other card tables.
