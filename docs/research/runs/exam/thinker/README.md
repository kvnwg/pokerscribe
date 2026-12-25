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

## Seeds

The block 1,318,961 to 1,319,000, "exam-thinker" in `../../../seeds.json`. Weak players come from the exam's tuning range alone (1,316,601), never from its judging or sealed ranges.

| Seed | For |
| --- | --- |
| 1,318,961 and 1,318,962 | The card tables of the lab file B and of the stranger S |
| 1,318,963 and 1,318,964 | The training of B and S |
| 1,318,965 | B's leaf tables |
| 1,318,966 to 1,318,969 | Practice and the tests. Never counted |
| 1,318,970 to 1,319,000 | The trial. Given out here before use |

## The lab files

`lab.sh` makes them: the tree of our best bot (`six-mwi`) on card tables with ten groups. B is the file under the searcher, with its leaf tables. S is a stranger, trained on other card tables.
