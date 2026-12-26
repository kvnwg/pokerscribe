# The next exam: `D`, the bot that thinks on every street but stays near its book

**Status, 26 December 2026, 11:00 UTC: being prepared, no hand is played.** `C`'s exam (the river alone) plays now. $0.

In plain words: `D` thinks on the flop, the turn and the river. But if its book almost never makes a move with a hand, `D` doesn't make it either. Among five of the outside bot it won 3.50 ± 0.37 more than the plain file, about twice what `C` wins there (`runs/anchored/full/README.md`). If it also holds at the weak tables with the council on top, it sits this exam.

## What is different from `C`'s exam

**Two bots sit beside it, on the same cards:** our best file with the council and without search, and `C`. Nobody knows today which of them is our best bot when this is read.

| | |
| --- | --- |
| **Whom `D` has to beat** | Today's best at that moment: `C` if it passed and the owner took it, else the bot without search. It is written into the settings (`"against"`) **before any row is opened**, and the page prints it. The program refuses to read before that |
| **A clear win** | Over that one: 2.5 errors in test 1 and again in test 2, as always |
| **The limits** (2 at each weak kind, 0.75 among strong files in both seatings) | Against that one, against the bot without search, and against the fixed file R+. So they can't creep from thinker to thinker |
| **The attackers** | As for `C`: fcpa6 at most 5 more than from the plain file under the bot, wide-T at most 20 more than from R+. What they win more from `D` than from `C` stands beside it and decides nothing |
| **The other of the two** | `D`'s figures against it stand on the page too, and decide nothing |
| **Earlier tries** | `C`'s sitting is named on the page (`"tries before"`) |

Everything else is `C`'s exam: the same tables, checks, reading of the others' bets and rule, by the same program with `EXAM=D` in front (`kit/settings-D.json`, rows in `kit/rows-D/`). The program reads `C`'s page as before: 180 made-up pages came out the same, letter for letter, from this one and from 1bc86c927.

## What is still open

| What | How it is settled |
| --- | --- |
| Whether `D` sits at all | The manager: `formula` and `learned` under the council, about 12:30 UTC. Its best figure at each weak kind has to be above -1, and the table of chances has to give it one half or more |
| **The size** | By the rule in `PLAN.md` from `D`'s own noise. It is measured on the lab file now (spread and time alone, practice seeds), against the bot without search and against `C`. The larger of the two decides, because both may be asked |
| The hours | At 125,000 hands and with today's speed 16 hours on 15 machines. `claude/weak-seats-1` makes the same search faster; its engine comes in if every answer is the same to the last digit |
| Seeds | Deals: 1,319,791 to 1,319,820, lent by the manager. **Asked for: two new seeds of weak players from the judging range** (the next free ones). The people of the row `tiny`: 1,317,857 again, the folk's open ones |
| `"against"` | After `C`'s page and the owner's word, before any row of `D` is opened |
