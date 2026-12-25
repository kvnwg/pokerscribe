# The exam for a bot that thinks (25 December 2026, $0)

**Status: being built.** Nothing here is a verdict, and no rule of the exam changes by this page. At the end stands a proposal for the owner.

**The question.** Today's exam plays millions of hands. A plain file answers in microseconds, a bot that thinks needs seconds a hand, so the exam would cost hundreds of dollars or see nothing. How can its three questions (strong players with strangers among them, at least three kinds of weak players, attackers) be answered for such a bot, as strictly as for a file (2.5 errors, twice on fresh deals, no kind clearly worse), for about $5 to $10 a time?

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
6. A repeat on fresh deals: the first tables of `search` are played a second time under other seeds.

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
| 1,318,984 to 1,318,986 | As 974 to 976, the repeat | `search` | the same | the same | 1,000 |

`trial.sh` plays them in the order of the table, `read.py` reads them.

## Seeds

The block 1,318,961 to 1,319,000, "exam-thinker" in `../../../seeds.json`. Weak players come from the exam's tuning range alone (1,316,601), never from its judging or sealed ranges.

| Seed | For |
| --- | --- |
| 1,318,961 and 1,318,962 | The card tables of the lab file B and of the stranger S |
| 1,318,963 and 1,318,964 | The training of B and S |
| 1,318,965 | B's leaf tables |
| 1,318,966 to 1,318,969 | Practice and the tests. Never counted |
| 1,318,970 to 1,318,986 | The trial, by the table above |
| 1,318,987 to 1,319,000 | Held |

## The lab files

`lab.sh` makes them: the tree of our best bot (`six-mwi`) on card tables with ten groups. B is the file under the searcher, with its leaf tables. S is a stranger, trained on other card tables.
