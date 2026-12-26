# The exam for a bot that thinks (25 December 2026, $0)

**Status: being built.** Nothing here is a verdict, and no rule of the exam changes by this page. At the end stands a proposal for the owner.

**The question.** Today's exam plays millions of hands. A plain file answers in microseconds, a bot that thinks needs seconds a hand, so the exam would cost hundreds of dollars or see nothing. How can its three questions (strong players with strangers among them, at least three kinds of weak players, attackers) be answered for such a bot, as strictly as for a file (2.5 errors, twice on fresh deals, no kind clearly worse), for about $5 to $10 a time?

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
| 7. Forks, everybody's cards as dealt | 930,000 (M, practice) | 410 | As line 8 | Exact on small games. This is how the council's changes were priced |
| **8. Forks, all hands averaged** | **9,000 to 14,000** (M, practice on a tiny file) | **4 to 6** | The others must not remember, and their chances must be known for every hand. The file must be the one under the bot. A bug in the instrument: that's what the trial is for | Exact on small games; the trial below |

**Way 8 is the one.** The others either cost a hundred times more, or see only a part.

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

For a chance of 80% that **both** tests come out at 2.5 errors or more, the error of one test must be the true edge divided by 3.75. With the practice spread of 0.6 bb a hand (the trial's figures replace it below) and 1.58 core seconds a hand on a machine at $2.34 an hour for 64 cores:

| The bot is truly better by | Error a test | Hands a test | Both tests | In chips, both tests |
| --- | --- | --- | --- | --- |
| 5 bb/100 | 1.33 | 2,000 | 4,100 hands, 1.8 core hours, $0.07 | 650,000 hands, $10 |
| 3 bb/100 | 0.80 | 5,600 | 11,300 hands, 4.9 core hours, $0.18 | 1.8 million hands, $29 |
| 2 bb/100 | 0.53 | 12,700 | 25,300 hands, 11 core hours, $0.41 | 4.1 million hands, $65 |
| 1 bb/100 | 0.27 | 50,700 | 101,000 hands, 45 core hours, $1.63 | 16 million hands, $261 |

That is **one** question, the win alone. The limits ("no kind clearly worse"), the other seating and the attackers need more than the win does, so they set the size of the whole exam (`sizes.py`; the proposal at the end).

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

`trial.sh` plays them, and `read.py` reads them. The main machine plays 970 to 976 and 978. The rest can go to helpers, each with `PART=N bash helper.sh`:

| Part | Rows | Needs |
| --- | --- | --- |
| 1 | `strangers-2`, `copies-2` | B and S of its own |
| 2 | `formula-2`, `amateur-2`, `learned-2` | B of its own |
| 3 | `lone`, `wide-t` | B and S of its own |
| 4 | `both` at the three weak tables | B of its own |

A part that nobody takes is played on the main machine afterwards.

## The trial's results

Each row read once when it was complete, bb/100 more than the plain file B in the same seat on the same cards. "Spread" is that of one hand in big blinds, and "for ± 0.5" what an error of 0.5 takes.

| Row | Hands | Forks, all hands averaged | Chips on the same hands | Apart | Spread: forks, chips | For ± 0.5: forks, chips |
| --- | --- | --- | --- | --- | --- | --- |
| `thinker` among copies | 1,000,000 | **+37.65 ± 0.28** | +37.41 ± 0.84 | +0.24 ± 0.80 | 2.80, 8.38 | 314,000, 2.8 million |

`same` read exactly 0 on all 1,000,000 hands, and `odd` was 0.

## Seeds

The block 1,318,961 to 1,319,000, "exam-thinker" in `../../../seeds.json`. Weak players come from the exam's tuning range alone (1,316,601), never from its judging or sealed ranges.

| Seed | For |
| --- | --- |
| 1,318,961 and 1,318,962 | The card tables of the lab file B and of the stranger S |
| 1,318,963 and 1,318,964 | The training of B and S |
| 1,318,965 | B's leaf tables |
| 1,318,966 to 1,318,969 | Practice and the tests. Never counted |
| 1,318,970 to 1,318,979, 1,318,984 to 1,318,987 | The trial, by the table above |
| 1,318,988 to 1,318,999 | The helpers' own lab files, three for each part: B, its leaf tables, S (`helper.sh`) |
| The rest | Held |

## The lab files

`lab.sh` makes them: the tree of our best bot (`six-mwi`) on card tables with ten groups. B is the file under the searcher, with its leaf tables. S is a stranger, trained on other card tables.
