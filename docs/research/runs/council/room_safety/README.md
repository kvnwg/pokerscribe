# Can the new council be tricked, and does it lose among strong players? ($0)

**Step 1 is read (25 December 2026, 03:54 UTC): stop. As it stands, the new council can be milked.** An open hand costs a faker 0.30 big blinds. Five open councils of the new kind lose more than that to both attackers, so acting weak again and again pays, and the long test isn't played.

| Five open councils lose a hand, big blinds | `fcpa6`, our usual attacker | `trap6`, who waits for bluffs |
| --- | --- | --- |
| Today's safer council | +0.02 ± 0.07 | **+0.29 ± 0.08** |
| The new one, "the average" | **+0.48 ± 0.12** | **+0.92 ± 0.13** |

**Today's council stands right at the line against `trap6`.** By the rule below, eight more sessions decide (they play now). What a safe price or a softer council costs at weak tables comes next.

The rest of this page was written before the first counted hand. The new council is the proposal of `../room/` (branch `claude/council-room-1`): the four kinds of model no longer have to agree, their plain average decides.

| | Words |
| --- | --- |
| Today's safer council | `salt=1&home=seat&pays=0.06&credit=7.5` |
| The new one, "the average" | `salt=1&home=seat&pays=0.06&credit=7.5&agree=off` |

At the three weak kinds the average wins +37 ± 4 bb/100, today's +12 ± 2. But it leaves the file's play three to five times as often, so somebody who fakes weakness has more to work with. Today's council plays beside it on the same cards everywhere, so that we see what the change costs.

**The file:** the lab file of the bigger tree, `six-mwi`, one pair, the same as in `../../trainer_hands/council_tricks/`.

**The reading in full:** `reading-step1.txt`.

## Step 1: does a strike pay for itself?

An open hand costs a faker 0.30 big blinds against five councils. As long as open councils lose less than that, only the credit of 7.5 is worth taking, and a session is safe. If they lose more, acting weak again and again pays, and no long test is needed.

**Two attackers.** `fcpa6` is our usual one. It prices a call as if nobody bet after it, so it never waits for somebody who bluffs too much. The average bluffs far more than today's council. So a second one plays too, made against it: **`trap6`**,
the same attacker, who only folds, checks or calls on the flop and the turn, lets the council go on betting, and bets and raises again on the river. Both read every council's exact play.

| What | Size |
| --- | --- |
| Acts weak (`small:1`, the cheapest way that opens councils: checks and calls at most one big blind) until three of five of the new councils are open. The notes of that moment stay | the first 8 sessions that get there |
| Each attacker against five councils with those notes, both versions on the same notes and the same deals | 8 times 300 deals, each from all six seats |
| Each attacker against five plain files | 12,000 deals, the strikes' deals among them |

**What is counted:** an attacker's win a hand from five councils minus its win from five plain files on the same deals, minus what it is behind the better of the two attackers at plain files. Divided by the share of councils that were open. The error is by session or by deal, the larger one (`../pays.py`).

**The rule, for the new council and either attacker:**

- **Stop** if it loses more than 0.30 by two errors. Then no long test. A proposal for the price, the credit or a softer council follows, with what it costs at weak tables.
- **Go on** if it loses less than 0.30 by two errors to both.
- **In between:** eight more sessions, all read once more, and then the plain figure decides.

**The same is read for today's council.** It passed its tests against `fcpa6` alone. If `trap6` makes a strike pay for itself there too, that is told at once, because the outside bot's version carries today's council.

The manager asked for 20,000 deals. These are 2,400 a version and attacker, 14,400 hands, because a deal of the new council takes 2 to 4 times as long, and 20,000 would take hours. Expected error 0.10 to 0.12.

## Steps 2 and 3: only if step 1 says go on

**The same bars as before.** The tricks and sizes are fixed here before their first counted hand.

- **The trick:** the best one, on paper or live, is worth less than **+5 bb/100** over a session of 300 hands. Among them two or three made against this council: somebody acts as the player it loves to attack, cheaply, and then turns around. Beside it, without a bar: who leaves and comes back under a new name.
- **Among strong strangers:** the council minus the plain file, less two errors, is above **-1 bb/100**, in chips and priced, and the real strangers are read alone too.

## What was tried on practice cards (never counted)

`practice.txt` has the figures. On seed 1,317,980 the first strikes of `trap6` won more than those of `fcpa6`, against both versions. That is why it is in.

## The programs

`bash build.sh FOLDER TARGET` makes the lab build: this branch, the council's room (`87c3a6d2`; its later commits change no code) and the reader of the outside bot's small file (`e6306d75`), with `on_room.diff`, which lets a council's name carry the words of a trial. It is never pushed. Without those words it plays as before: a
strike and its plain file from `../../trainer_hands/council_tricks/` came out the same, all 600 rows.

`strike` (new, `engine/crates/council/examples`) plays the strikes of a session in one program, with the same rows as `search lbr6`. `step1.sh` plays step 1, `read.py` reads it.

## Seeds (`docs/research/seeds.json`, "council-room-safety", 1,317,941 to 1,317,980)

Acting weak 1,317,941; the strikes' deals 1,317,942; the live fakers 1,317,943; among strong strangers 1,317,944 to 1,317,946; weak tables, if a softer council has to be weighed, 1,317,951 to 1,317,953 with the players 1,316,696 and 1,316,697 of the exam's tuning range;
practice and speed, never counted, 1,317,980. The rest is held.
