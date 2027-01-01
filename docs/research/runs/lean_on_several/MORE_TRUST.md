# More trust, once more: three quarters, without the brake, on the flop too

Like you're five: our bot has five playbooks for what the others do. It can believe them a little or a lot. The form that was refused on New Year's night believes them half, and an old safety rule
holds it back. When three forms played whole evenings, the one that believes them three quarters, without the old rule, won 2.2 more in 100 hands. But it only sat there to be looked at, so that
doesn't count. Now it's asked in earnest, on cards that nobody has seen, and it may believe them on the flop as well.

**Plan, 1 January 2027, 10:15 UTC, before a hand of it was played.** Two things stood before it: [evenings/README.md](evenings/README.md) says that it is the next to be asked if the books' choice among
our own moves ([EQUALS.md](EQUALS.md)) fails, and seven practice rivers say that this choice may be an open door for somebody who knows the rule ([KNOWN.md](KNOWN.md), 09:58 UTC). That isn't read yet.
This form doesn't wait for it, because nothing that is ready lies idle: it goes to the machines first, and the evenings of the choice that haven't begun come after it.

- **The form, `trust-flop`:** the thinking leans on the five files with three quarters of its trust, without the brake (`lean-known=0`), on the flop, the turn and the river; from the flop's end on the
  other one goes on as our file does, with the same chance (`lean-ends=on:flop`). Nothing else differs from f, the form of the refused exam: half the trust on the turn and the river, with the brake.
- **What is known of it.** In whole evenings three quarters on the turn and the river won +2.23 ± 0.65 more than f, as one of two looks (bot +3.80, `second` +0.06, `small` +2.08, ours that thinks
  +2.97). On the flop, one move at a time, it wins +0.57 ± 0.17 over today's thinking, and +0.70 ± 0.18 with the word for the round's end ([FLOP.md](FLOP.md), looks too). On the river somebody who
  knows everything wins 6.17 ± 0.41 **less** from it than from today's thinking ([FREE.md](FREE.md)). Its weak spot: on the river a strong stranger who thinks gives 0.31 ± 0.12 less for it than for
  today's thinking, and f takes 0.26 ± 0.05 more from him than today's thinking does.
- **Who plays, and where:** it sits straight against f, in one chair, both with the council of the refused exam, 80 evenings of 150 hands at each of **five** tables: the outside bot, `second`, `small`,
  our own bot that thinks, and a new one, `thinker`: five strangers who think (the file `second` with our thinking on all three streets, without our brake). The cards of the first four are those of
  EQUALS.md (1,323,641 to 644), of which nobody has read a row: so if the choice is read too, the two forms can be held against each other evening by evening. The fifth table has 1,323,648.
- **The rule.** D is what it wins more than f at the first four tables together, each counting the same, and e its error. **It goes into the next bot** if D is over 0 by 2.5 errors and it is 2 errors
  behind at none of the five. **It is out** if D + 2e is under +0.5, or if it is 2 errors behind at one of the five and still is after 80 evenings more there. In between: 80 evenings more at the
  first four, and then 2.7 errors, the last word. The fifth table is always shown by itself, and if he gives less there than for f, that goes to the owner beside everything else, whatever its error.
- **With the two forms of the choice these are three tries** at 2.5 errors, so luck alone lets one through at most 1.9 times in 100.
- **(11:13 UTC: the choice is out on the river, [KNOWN.md](KNOWN.md), so this form stands alone. Its lines stay as they were written.)**
- **If the choice passes as well** (its evenings and KNOWN.md), the one with the larger D goes on, and within one error of each other the one from which somebody who knows the rule wins less.
- **Before any exam:** the same form is asked what somebody wins who knows it by heart on the flop and the turn (KNOWN.md, with its lines), what the attacker wins who knows our file
  ([ATTACKER.md](ATTACKER.md)), and whether it is harmless at the three weak kinds with the council in front (evenings/README.md's rule).
- **What I expect:** D about +2 (the look was the best of three, so rather +1.5, and the flop adds half a blind); at the thinking strangers about half a blind less than f.
- **Tried at the fifth table** (10:37 UTC, four practice evenings, nothing counts): 780 to 985 seconds of one core an evening, and the bot says the same when it is asked as when it plays.
- **Cost:** about 24 machine hours, nothing else. Read once, when all packs are there: `python3 -B evenings/read.py PACKS`; until then `read.py noise PACKS` says only how many there are, and the errors.
