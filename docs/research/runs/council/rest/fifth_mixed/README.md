# The fifth plan where weak and strong sit together ($0, the rule was written at 14:58 UTC on 30 December 2026, before its first hand)

**Status: ANSWERED, 30 December 2026, 15:59 UTC: the fifth plan is no burden at mixed tables, it is clearly ahead: +6.05 ± 1.05 bb/100 (5.8 errors) on top of the told form.** Both together win **+15.09 ± 1.37** more than our best bot there, without the thinking and without the lock against cheats. It adopts nothing.

| bb/100, priced, 672 sessions of 300 hands | `folk` | `formula` | `amateur` | `learned` | `gut` | Together |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The fifth plan alone,** two weak ones | +0.8 ± 1.8 | +3.1 ± 1.5 | +1.7 ± 2.3 | +4.7 ± 2.2 | +7.6 ± 4.2 | +3.58 ± 1.16 |
| Three weak ones | +9.3 ± 2.7 | +3.4 ± 2.4 | +11.1 ± 3.0 | +3.4 ± 2.5 | +15.4 ± 4.8 | +8.52 ± 1.44 |
| **Told and with the door, over our best bot,** two | +12.3 ± 2.9 | +8.2 ± 2.1 | +6.9 ± 3.2 | +5.7 ± 2.5 | +2.0 ± 3.6 | +7.02 ± 1.30 |
| Three | +10.1 ± 2.8 | +14.4 ± 3.1 | +5.0 ± 3.0 | +7.5 ± 2.9 | +18.2 ± 4.6 | +11.05 ± 1.50 |
| **Both, over our best bot,** two | +13.0 ± 2.5 | +11.3 ± 2.3 | +8.7 ± 3.0 | +10.4 ± 2.5 | +9.6 ± 4.5 | +10.60 ± 1.36 |
| Three | +19.4 ± 3.7 | +17.8 ± 3.1 | +16.1 ± 3.2 | +10.9 ± 3.1 | +33.7 ± 6.7 | +19.57 ± 1.87 |

- On the way the told form with its second door has repeated itself on fresh cards: +9.04 ± 1.21 over our best bot (part 7 of [`SITS_ALONE.md`](../../alone/SITS_ALONE.md) had +11.8 ± 0.8 without the door). Its council is open in 13.5% of the hands with two weak ones and in 22.6% with three, our best bot's in 2.7% and 6.3%.
- **One look too many, and it changed nothing:** all three machines were whole at 15:57 UTC, but fetching the third one's rows failed, and the reader ran at 15:58 UTC over the other two (496 sessions: +6.56 ± 1.57 for the fifth plan, +15.11 ± 2.23 for both). The figures above are those of all three, as the rule asks, read a minute later with nothing chosen in between.

**Like you're five.** When our robot tries out a move in its head, it may also imagine that it goes on playing by its own good book. Against five weak players that looks good. But at real tables only two or three of the others are weak. Does it help there too, or does it do harm?

**What is asked.** The form that is to sit the next exam is our best bot's council told that it sits alone, with the second door ([`../../alone/SITS_ALONE.md`](../../alone/SITS_ALONE.md), part 7; [`../../../exam/told/PLAN.md`](../../../exam/told/PLAN.md)). Its lock against cheats is still being built and isn't in here. Does the same form with `plans=file` ([`../PLANNING.md`](../PLANNING.md), [`../fifth_real/README.md`](../fifth_real/README.md)) win more at the exam's mixed tables?

**What is played.** Part 7's kit (`../../alone/told_real.sh`) on the real file without the thinking: two and three weak ones of five, all five kinds, 300 hands, `small` and `second` in turn beside them, the outside bot on the machine that has him. Later rounds than part 7's (from round 40 on), so cards nobody has played. Three forms on the same cards: `trim-rise-0.02` (our best bot), `trim-rise-0.04-door-told`, `trim-rise-0.04-door-file-told`. One hour on three to four free machines.

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT W=$HOME/fifth-mixed BRANCH=YOUR-OWN-BRANCH TABLES="2 3" BESIDE= FROM_ROUND=40 MINUTES=60 \
  MACHINE=1/2 STRANGERS="small second" FORMS="trim-rise-0.02 trim-rise-0.04-door-told trim-rise-0.04-door-file-told" bash docs/research/runs/council/alone/told_real.sh
```

**The rule, read once when all machines are whole** ([`read.py`](read.py), priced, by session, every kind the same weight, the more careful of two errors):

1. **It is a veto, no prize.** The fifth plan may sit in the exam's form only if it has passed its own two pages (five weak ones on the real file, and the cheat) **and** isn't behind here by more than one error in the mean of both tables.
2. The size is written down beside it, and whether it is clearly ahead (2.5 errors).

It adopts nothing.
