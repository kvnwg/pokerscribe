# Two braver councils on the same cards

**What followed (written by hand, 30 December 2026, 10:55 UTC; everything below is the reading of 07:24 UTC, unchanged).** "Not to be adopted yet" stood for three checks that weren't read then. They are now ([`PICK.md`](PICK.md)): **B holds all three and is our best bot since the owner's yes, "Switch to careful", at 10:54 UTC** ([`FROZEN_BRAVER.md`](FROZEN_BRAVER.md)). A fails two of them and stays out.

| Candidate | Its council's words | Verdict |
| --- | --- | --- |
| **A** | `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02` | **passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: the test against somebody who fakes weakness isn't read** |
| **B** | `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02` | **passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: the test against somebody who fakes weakness isn't read** |

Each is read by itself, with the same limits, against today's best. Two tries on one set of cards: a bot without any lead still needs 2.5 errors twice.

What A wins more than B, bb/100, from the same sessions. It decides nothing:

| Five of | A less B |
| --- | --- |
| formula | +15.09 ± 1.69 |
| amateur | +0.56 ± 0.92 |
| learned | +14.21 ± 1.34 |
| **All weak tables** | **+9.95 ± 0.78** |
| **All strong files** | **-0.02 ± 0.03** |

---

# Candidate A: passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: the test against somebody who fakes weakness isn't read

Today's best is `five` with its mend, the council and `D`'s thinking. The new bot is the same, and its council's words are `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02` instead of `pays=0.06&credit=7.5`.

Played from commit 17f17437f45745dc765785031f38c23fdc10beff on every machine, by programs built from it.

The reader is the one of that commit, to the letter.

Try number 5 of a bot that thinks. Before it: `C`, on `big-tree`, thinking on the river alone, 26 December 2026: passed; `D`, on `big-tree`, thinking on every street after the flop, 26 December 2026: passed; `five` with `D`, 27 December 2026: passed; `four-flopturn` with `D` and the council's guess, 29 December 2026: level, not taken.

Why this verdict:

- a clear win against weaker players, in both tests

**Somebody who fakes weakness** doesn't sit here. How safe is safe enough is the owner's to say. His own test isn't read yet.

**Hidden holes:** nobody has looked for them in this very bot. The two exploiters that learn (BR6, and the one in the bot's own tree) can't sit against a bot with a memory; the file under both bots passed them.

**People who bet the least, beside the exam; it decides nothing:** the new bot wins +21.55 ± 6.77 more from them than today's best.

**fcpa6 in sessions of 300 hands, beside the exam; it decides nothing:** he wins +0.00 ± 0.00 more from the new bot than from today's best, and the two are one bot to him. In the exam's own sessions of 20 hands a council has hardly begun to know him.

bb/100 that the new bot wins more than today's best, one standard error after the ±. Each plays its own sessions, and each hand is judged in one chair. The last two columns: the plain chips of the same sessions, and the lead over today's bot without its thinking, for which how far today's best stood over that one in its own exam is added.

| Five of | Hands a test | Moves that differ in 100 hands, test 1; 2 | Test 1 | Test 2 | Both | In plain chips, both | Over the bot without thinking |
| --- | --- | --- | --- | --- | --- | --- | --- |
| formula | 60,000 | 108.6; 110.0 | +52.74 ± 2.94 | +49.21 ± 3.30 | +50.98 ± 2.21 | +45.21 ± 3.82 | +51.53 ± 2.24 |
| amateur | 120,000 | 112.6; 112.3 | +9.84 ± 1.34 | +6.67 ± 1.35 | +8.25 ± 0.95 | +5.23 ± 2.08 | +9.96 ± 1.01 |
| learned | 45,000 | 89.6; 91.0 | +33.38 ± 1.88 | +38.26 ± 2.24 | +35.82 ± 1.46 | +31.43 ± 4.42 | +37.75 ± 1.50 |
| **All weak tables** | | | +31.99 ± 1.25 | +31.38 ± 1.41 | **+31.68 ± 0.94** | +27.29 ± 2.07 |  |
| big-tree | 50,100 | 0.0; 0.0 | -0.07 ± 0.07 | -0.02 ± 0.02 | -0.04 ± 0.04 | -0.01 ± 0.04 |  |
| small (stranger) | 50,100 | 4.0; 3.8 | -0.13 ± 0.10 | +0.19 ± 0.25 | +0.03 ± 0.14 | +0.31 ± 0.97 |  |
| second (stranger) | 50,100 | 1.7; 2.0 | +0.08 ± 0.08 | -0.24 ± 0.13 | -0.08 ± 0.08 | -1.05 ± 0.72 |  |
| bot (stranger) | 50,100 | 1.8; 1.5 | -0.14 ± 0.20 | -0.11 ± 0.05 | -0.13 ± 0.10 | +0.94 ± 0.64 |  |
| **All strong files** | | | -0.07 ± 0.06 | -0.04 ± 0.07 | **-0.06 ± 0.05** | +0.05 ± 0.34 | +3.85 ± 0.11 |
| **The strangers alone** | | | | | **-0.06 ± 0.06** | | +3.38 ± 0.13 |

Where the lead comes from, by the street of the move. It decides nothing:

| | before the flop | flop | turn | river |
| --- | --- | --- | --- | --- |
| formula | +12.75 ± 0.54 | +24.40 ± 1.34 | +9.26 ± 0.99 | +4.56 ± 0.80 |
| amateur | +3.51 ± 0.25 | -0.88 ± 0.38 | +0.40 ± 0.50 | +5.21 ± 0.66 |
| learned | +14.92 ± 0.55 | +11.84 ± 0.87 | +5.76 ± 0.59 | +3.31 ± 0.47 |
| Strong files | +0.00 ± 0.00 | -0.04 ± 0.01 | -0.03 ± 0.03 | +0.01 ± 0.03 |

What one strong file wins more when it sits alone among five of the new bot (less is better), and what the attackers win more:

| | More than from today's best | More than from today's bot without its thinking | Limit, error included |
| --- | --- | --- | --- |
| big-tree | -0.00 ± 0.01 | | |
| small | +0.20 ± 0.20 | | |
| second | +0.09 ± 0.14 | | |
| bot | -0.02 ± 0.09 | | |
| **All of them** | **+0.07 ± 0.06** | -3.84 ± 0.20 | 0.75 |
| **The strangers alone** | **+0.09 ± 0.09** | -3.27 ± 0.25 | 0.75 |
| fcpa6 (20,000 hands) | +0.00 ± 0.00, the two bots are one to him | -10.59 ± 1.70 | 5 |
| wide-t (8,000 hands) | +0.00 ± 0.00, the two bots are one to him | -24.21 ± 2.42 | 20 over the fixed file, from which he wins -155.31 ± 35.45 more |

The exam's look at itself: check-bad -9.68 ± 0.60 (chips -10.45 ± 0.92), check-strong +3.24 ± 0.25 (chips +3.45 ± 0.80), check-weak +7.95 ± 0.56 (chips +7.22 ± 0.80).
The ruler on what `D`'s thinking adds, at big-tree: +5.61 ± 0.35, by two counts +5.95 ± 0.62, -0.34 ± 0.51 apart.
The ruler beside the plain chips of the same sessions: +4.39 ± 2.04 apart at the weak tables, -0.10 ± 0.34 among strong files.

---

# Candidate B: passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: the test against somebody who fakes weakness isn't read

Today's best is `five` with its mend, the council and `D`'s thinking. The new bot is the same, and its council's words are `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02` instead of `pays=0.06&credit=7.5`.

Played from commit 17f17437f45745dc765785031f38c23fdc10beff on every machine, by programs built from it.

The reader is the one of that commit, to the letter.

Try number 6 of a bot that thinks. Before it: `C`, on `big-tree`, thinking on the river alone, 26 December 2026: passed; `D`, on `big-tree`, thinking on every street after the flop, 26 December 2026: passed; `five` with `D`, 27 December 2026: passed; `four-flopturn` with `D` and the council's guess, 29 December 2026: level, not taken; the first of the two candidates on these very cards.

Why this verdict:

- a clear win against weaker players, in both tests

**Somebody who fakes weakness** doesn't sit here. How safe is safe enough is the owner's to say. His own test isn't read yet.

**Hidden holes:** nobody has looked for them in this very bot. The two exploiters that learn (BR6, and the one in the bot's own tree) can't sit against a bot with a memory; the file under both bots passed them.

**People who bet the least, beside the exam; it decides nothing:** the new bot wins +18.04 ± 6.59 more from them than today's best.

**fcpa6 in sessions of 300 hands, beside the exam; it decides nothing:** he wins +0.00 ± 0.00 more from the new bot than from today's best, and the two are one bot to him. In the exam's own sessions of 20 hands a council has hardly begun to know him.

bb/100 that the new bot wins more than today's best, one standard error after the ±. Each plays its own sessions, and each hand is judged in one chair. The last two columns: the plain chips of the same sessions, and the lead over today's bot without its thinking, for which how far today's best stood over that one in its own exam is added.

| Five of | Hands a test | Moves that differ in 100 hands, test 1; 2 | Test 1 | Test 2 | Both | In plain chips, both | Over the bot without thinking |
| --- | --- | --- | --- | --- | --- | --- | --- |
| formula | 60,000 | 109.7; 110.9 | +35.59 ± 2.26 | +36.19 ± 2.65 | +35.89 ± 1.74 | +29.80 ± 3.39 | +36.45 ± 1.78 |
| amateur | 120,000 | 114.0; 113.6 | +8.94 ± 1.25 | +6.45 ± 1.27 | +7.70 ± 0.89 | +8.44 ± 2.13 | +9.40 ± 0.96 |
| learned | 45,000 | 90.7; 92.4 | +18.52 ± 1.68 | +24.70 ± 1.91 | +21.61 ± 1.27 | +13.06 ± 3.96 | +23.53 ± 1.32 |
| **All weak tables** | | | +21.02 ± 1.03 | +22.45 ± 1.17 | **+21.73 ± 0.78** | +17.10 ± 1.88 |  |
| big-tree | 50,100 | 0.0; 0.0 | +0.00 ± 0.00 | -0.00 ± 0.01 | -0.00 ± 0.01 | -0.02 ± 0.04 |  |
| small (stranger) | 50,100 | 4.0; 3.8 | -0.13 ± 0.10 | +0.04 ± 0.16 | -0.05 ± 0.09 | +0.07 ± 0.96 |  |
| second (stranger) | 50,100 | 1.7; 2.0 | +0.12 ± 0.06 | -0.17 ± 0.12 | -0.02 ± 0.07 | -1.12 ± 0.71 |  |
| bot (stranger) | 50,100 | 1.8; 1.5 | -0.11 ± 0.19 | -0.06 ± 0.04 | -0.09 ± 0.10 | +0.85 ± 0.63 |  |
| **All strong files** | | | -0.03 ± 0.06 | -0.05 ± 0.05 | **-0.04 ± 0.04** | -0.06 ± 0.34 | +3.87 ± 0.11 |
| **The strangers alone** | | | | | **-0.05 ± 0.05** | | +3.39 ± 0.13 |

Where the lead comes from, by the street of the move. It decides nothing:

| | before the flop | flop | turn | river |
| --- | --- | --- | --- | --- |
| formula | +10.90 ± 0.51 | +17.87 ± 0.96 | +6.52 ± 0.82 | +0.60 ± 0.75 |
| amateur | +1.94 ± 0.24 | -1.34 ± 0.33 | +1.28 ± 0.48 | +5.82 ± 0.63 |
| learned | +7.95 ± 0.44 | +6.63 ± 0.58 | +3.92 ± 0.53 | +3.11 ± 0.76 |
| Strong files | +0.02 ± 0.00 | -0.02 ± 0.01 | -0.04 ± 0.02 | +0.00 ± 0.03 |

What one strong file wins more when it sits alone among five of the new bot (less is better), and what the attackers win more:

| | More than from today's best | More than from today's bot without its thinking | Limit, error included |
| --- | --- | --- | --- |
| big-tree | -0.01 ± 0.01 | | |
| small | +0.08 ± 0.19 | | |
| second | +0.02 ± 0.13 | | |
| bot | -0.05 ± 0.10 | | |
| **All of them** | **+0.01 ± 0.06** | -3.90 ± 0.20 | 0.75 |
| **The strangers alone** | **+0.02 ± 0.08** | -3.34 ± 0.25 | 0.75 |
| fcpa6 (20,000 hands) | +0.00 ± 0.00, the two bots are one to him | -10.59 ± 1.70 | 5 |
| wide-t (8,000 hands) | +0.00 ± 0.00, the two bots are one to him | -24.21 ± 2.42 | 20 over the fixed file, from which he wins -155.31 ± 35.45 more |

The exam's look at itself: check-bad -9.68 ± 0.60 (chips -10.45 ± 0.92), check-strong +3.24 ± 0.25 (chips +3.45 ± 0.80), check-weak +7.95 ± 0.56 (chips +7.22 ± 0.80).
The ruler on what `D`'s thinking adds, at big-tree: +5.61 ± 0.35, by two counts +5.95 ± 0.62, -0.34 ± 0.51 apart.
The ruler beside the plain chips of the same sessions: +4.63 ± 1.85 apart at the weak tables, +0.02 ± 0.33 among strong files.

