# What a perfect cheat takes from one of our councils among four strong strangers

**Status, 30 December 2026, 02:55 UTC: the plan, written before any hand that counts.** $0, lab files. Nothing here adopts anything, and how safe is safe enough is the owner's to say.

**Like you're five.** Our robot plays tricks on people who play badly. A cheat acts badly on purpose and turns the tricks around. We know what the cheat gets when five of our robots sit there, or two, or one among bad players. Nobody has looked at one robot of ours among four *good* players and the cheat. That may well be the most usual table of all. So we sit the cheat down there.

## The question

Three forms (`../forms.txt`): **today's** council, **A** = `lent-rise-0.02`, **B** = `trim-rise-0.02`. Among weak players `trap-all` lives on the weak ones and is far ahead of `trap6`, so what `trap6` wins more from our council hardly counts there. Among strong strangers there is less to live on. On the real file `trap6` is only 0.24 ± 0.15 a hand behind `trap-all` at plain files, so its 0.108 a hand more from B might count in full: up to 11 bb/100 if every hand were open.

**Two things decide, and both are measured:**

1. **What an open hand is worth to him** at such a table, from each form.
2. **How many hands he gets.** A hand costs his account the price times the number of councils that ours still counts at the table (A and B: times its square, and their credit is divided by it). Only the players whom our notes call surely unlike our file are left out of that count. Strong strangers rarely are. So ours may well not know that it sits alone.

## The strangers

`files.sh`: the third and the fourth stranger of `../STRONG_TABLES.md` (tree `third`; 10 card groups and 15 minutes; 40 groups and 4 minutes) and the lab file `ours` of an hour, by the same recipe and seeds. They were picked there because our council's notes on them move as they do on the real strangers `small` and `second`. **They are looked at again here before they are used** (`room --track`, 24 sessions each): the share of players above the gate after 30, 120 and 299 hands must be within 10 points of a real one's in the table there. If it isn't, the strangers are no stand-ins, and this page says so and stops.

## What is played

| | What | Size, for each stranger |
| --- | --- | --- |
| **Strikes** (`lone --strangers`) | The cheat limps until ours takes him for weak (A and B: by their rising gate). Then the notes stand still: on him as they were then, on the four strangers as after 100 hands, just as in `../safer/strikes.sh`. `trap6`, `trap-all` and `fcpa6` strike, on the same deals for our plain file and the three forms' ways (`today`, `fitted`, `trim`; A and B with their rise) | 32 sessions of 300 deals, or as many as are whole at 07:15 UTC |
| **Payers** (`planner --beside strangers`) | The same table with our plain file: `trap6`, `trap-all`, and the bookkeepers `books:trap6:0.5` and `books:trap6:1`, who give gifts on purpose: what they win and what a council's account books them | 100 evenings of 300 hands |
| **Live evenings** (`planner`, `plans:trap6:0.5`) | The planner, who reads our notes at every hand, against each form with its real account, on the payers' cards. The rows hold how many councils ours counts, hand by hand (`many`) | 100 evenings a form |

## The reading, written before the launch

Both strangers count the same. The error is by session.

1. **The best cheat at the plain file** is the attacker who wins most there over both strangers. **The worth of a strike** by an attacker is what they win from the table with the open council, less what the *best* one wins from the table with our plain file, on the same deals. The worst attacker of a form is the one with the highest worth. So who is behind the best one has that taken off, and nobody's gain counts that isn't one.
2. **The evening, which is the answer:** for each form a cheat who pays in one of the four ways above all evening, or plays as the best one does, and strikes whenever his account covers a hand and ours counts at most K councils (K from 1 to 5). The accounts are reckoned hand by hand from the payers' booked blinds, the form's own price, credit and counting, and the counts seen in the live evenings. Paying costs what it costs beside the best attacker. The best of all these ways is the form's figure, in bb/100, with an upper bound (1.96 errors of the worth and of the paying, both pushed his way). He is taken for weak from the first hand on: too kind to him.
3. **The ceiling:** the same if ours knew all evening that it sits alone (it counts one).
4. **"No more than today's":** neither the middle nor the upper bound of a form is higher than today's.
5. **The live evenings** stand beside it: what the planner wins more than the best attacker wins from the plain file on the same cards. If a form's live figure is above its upper bound by two errors, the paper is wrong, and the live one counts.
6. **When the lab can't answer:** if at the plain file `trap6` is behind the best one by more than 0.54 a hand or ahead of it by more than 0.06 (the real figure and two errors), the table isn't the real one in the very thing that was asked. Then the worth is told as it is and once more with the real gap of 0.24 put in, and the page says what the real files would need.
7. **Told that it sits alone** (asked for at 04:11 UTC, written before any strike was read). The word `shared=off` makes ours count one from the first hand. The strikes are the same, so the reader works out six forms: today's, A and B, untold (rule 2) and told (rule 3's ceiling is the told evening). Each for an evening under one name, and for a new name every 17 hands, of which ten go to open the gate for nothing, as in `SITS_ALONE.md`; there the credit is whole at each new name, and the untold count is the one seen in the live evenings at those hands.

## The look at the strangers (04:09 UTC, before the first counted hand)

24 sessions, 120 seats of each. The mean of what our notes hold against a player (log odds), and the share above the gate:

| After so many hands | 30 | 60 | 120 | 180 | 240 | 299 |
| --- | --- | --- | --- | --- | --- | --- |
| Third stranger, trained again | -1.3, 7% | -1.5, 16% | -1.9, 26% | -1.8, 32% | -2.4, 30% | -2.7, 29% |
| Fourth stranger, trained again | -1.7, 9% | -2.5, 16% | -4.0, 15% | -5.1, 17% | -6.4, 18% | -7.6, 14% |
| `small`, a real one | 10% | 18% | 14% | 20% | 24% | 24% |
| `second`, a real one | 8% | 18% | 17% | 14% | 17% | 12% |

At 30, 120 and 299 hands both are within 10 points of a real one, as asked (the closest call: the third at 120 hands, 9 points above `second` and 12 above `small`). The engine's tests ran beside the training at low priority for about 20 minutes, so the third stranger and our own lab file had a little less practice than the recipe gives.

**Seeds:** `among-strangers` in `../../../../seeds.json`: 1,320,801 the look at the strangers, 802 acting weak, 803 the strikes' deals, 804 the evenings; practice from 831 on.
