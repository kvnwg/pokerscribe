# The fifth plan where weak and strong sit together ($0, the rule was written at 14:58 UTC on 30 December 2026, before its first hand)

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
