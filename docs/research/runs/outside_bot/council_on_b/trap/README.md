# Does `trap6` milk the safer council on the outside bot's file B? ($0)

**Result, 25 December 2026, 06:05 UTC: B stands exactly on the line, as our lab file does.** Against `trap6` five open safer councils lose **+0.301 ± 0.020** big blinds a hand. An open hand costs the faker 0.30. By the rule below the plain figure decides, so the answer is **"yes, a strike pays for itself", but only just: by 0.001**, far
inside the error. Nothing is to spare. **A price of 0.07 instead of 0.06 would cover it** with one error to spare. Nothing is adopted here.

| Big blinds a hand | `fcpa6`, our usual attacker | `trap6`, who waits for bluffs |
| --- | --- | --- |
| **Five open councils on B lose** | +0.096 ± 0.034 | **+0.301 ± 0.020** |
| The first 16 sessions alone | +0.096 ± 0.058 | +0.304 ± 0.048 |
| On our lab file, 16 sessions (`../../../council/room_safety/`) | +0.106 ± 0.051 | +0.298 ± 0.066 |
| Does a strike pay for itself? | No, by two errors | Yes by the plain figure, within the error |

- **How much is it worth to a faker?** On paper little: the best way is to act weak for 5 hands, then strike with `trap6` for 24 hands. That is worth **+2.1 ± 0.2 bb/100** over a session of 300 hands (upper 95% bound +2.4). In the council's own test of tricks +5 was allowed. Acting weak a second time
  brings nothing there, because a strike just earns back its price.
- **So today's version isn't milked at 0.30, but it has no reserve.** A slightly better attacker than `trap6` would make it pay to act weak again and again. That is what the higher price would buy.
- **What 0.07 would cost at the weak tables isn't measured here.** `../../../council/room_safety/` plays that version at the weak tables on the lab file.
- **Seen by the way: `trap6` is also the better attacker on B alone.** It wins 0.524 ± 0.021 a hand from five plain B, `fcpa6` 0.433 ± 0.024. The difference is 0.091 ± 0.027. That difference is taken into account above: a strike is measured against the better attacker's win from plain files.

The full reading: `reading.txt`. The rows: `rows.tar.xz`. No illegal move. **The rest of this page is the plan as it was pushed before the first counted hand** (at 04:41 UTC; the time below was typed wrong). The counted run ended at 06:04 UTC, so it took 83 minutes.

**This page was written on 25 December 2026, 04:45 UTC, before the first counted hand.** Nothing is adopted here.

**The question.** `trap6` is a new attacker (`../../../council/room_safety/`). It is like our usual one, `fcpa6`, but on the flop and the turn it only folds, checks and calls, lets the council go on betting, and bets again on the river. On our lab file
it wins +0.298 ± 0.066 big blinds a hand from five open safer councils. An open hand costs a faker 0.30 there. So it stands right at the line. On B only `fcpa6` has played (`../FAKER.md`: +0.17 ± 0.08).

**Why the line matters.** A faker acts weak, the councils open, and he strikes. Every open hand is taken off his account, 0.06 for each of the five councils. If a strike brings less than that 0.30, only the credit of 7.5 is worth taking, once. If it brings more, acting weak again and again pays.

| Played | Words |
| --- | --- |
| The frozen safer council on B | `plcp:B?tables=DIR&salt=1&home=seat&pays=0.06&credit=7.5` (`../../../council/FROZEN_PAYS.md`) |
| The file under it | B's small copy, the same answers entry by entry (`../../SMALL.md`, on `claude/outside-small-1`) |

## What is played

| What | Size |
| --- | --- |
| Somebody acts weak (`small:1`: checks, and calls at most one big blind) until three of five councils are open: after 5, 10, 20 or 40 hands. The notes of that moment stay | The first **100** sessions of 130 that get there |
| `fcpa6` and `trap6` against five councils with those notes, on the same deals | 100 times 300 deals, each from all six seats: 180,000 hands an attacker |
| Both against five plain B, on the same deals | 30,000 deals |
| What acting weak truly gives away | 300 sessions of 20 hands |

**More than was asked.** The job said 16 sessions if 90 minutes allow it. With the small file a session takes 45 seconds, so 100 fit into about 80 minutes. The expected error falls from 0.066 to about 0.03. That number is fixed now, and there is one reading, at the end. The first 16 are shown beside it.

## The rule

**Counted as on the lab file, by its own reader:** an attacker's win a hand from five councils, minus its win from five plain B on the same deals, minus what it is behind the better of the two attackers at plain files, divided by the share of councils that were open. The error is by session or by deal, the larger one.

- **Above 0.30 by two errors:** a strike pays for itself.
- **Below 0.30 by two errors:** it doesn't.
- **In between:** the plain figure decides, and the page says that it was close.
- Each attacker is read by itself. If either is above the line, the answer is "yes, it can be milked".
- **The price** that would cover it: the loss to the worse attacker plus one error, divided by five, rounded up to the next 0.01. It is told either way.

**Beside it, without a bar here:** what the whole trick is worth over a session of 300 hands, on paper, as in the council's own test of tricks (there +5 bb/100 was allowed).

## What it can't show

Other attackers, other ways to act weak, and a live faker, who strikes only while the councils are open and the account pays.

## Checked before

- **The build plays as the earlier one.** Its replay of `../FAKER.md`: the councils' 12,500 notes after acting weak, all 2,400 deals against plain B, and the first 600 against councils give the same wins, row by row.
- **`run.sh` and `read.py` ran whole in miniature** on the practice seed, two sessions, never counted. So did a first try for the time it takes.

## The programs

The build is `claude/outside-small-1` plus the engine changes of `claude/outside-base-1` (`strike`, `trap6`), with the seeds below allowed in its test programs. It is never pushed. Nothing of the council itself is changed. That branch's `on_room.diff` isn't in it.

Seeds: 1,317,981 acting weak, 1,317,982 the strikes' deals, 1,317,983 practice. The weak tables' number 1,316,627 has to be given and isn't used.
