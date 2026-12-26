# Can the new council be tricked, and does it lose among strong players? ($0)

**Where it stands (25 December 2026, 10:57 UTC): the form that leads is "no extra bluffs", `agree=off&bluffs=off`, price 0.15.** The rented job `council-1` is made for it (`../next_version/council_1/`).
The manager fixed it at 11:09 UTC for that job (`../next_version/PLAN.md`). Three versions that leave out more could still pass it, if one of them is safe at 0.10 or less. That would be for the version after. Their strikes play now, 5 of 32 sessions are through, and the last is expected between 13:00 and 14:15 UTC.

**The best trick on paper is read with the bigger sample (25 December 2026, 10:56 UTC, once): every version with a safe price passes.** The bar is an upper 95% bound below +5 bb/100 over a session.

| | The best trick, by its figure | The highest upper 95% bound | Safe? |
| --- | --- | --- | --- |
| Today's council, 0.06 | +1.7 ± 0.5 | +2.8 | Yes |
| Today's, 0.07 | +1.4 ± 0.4 | +2.2 | Yes |
| Today's, 0.09 | +0.9 ± 0.3 | +1.5 | Yes |
| **No extra bluffs, 0.15** | +0.8 ± 0.3 | **+1.4** | **Yes** |
| No extra bluffs, no extra folds, 0.16 | +0.9 ± 0.3 | +1.4 | Yes |
| Two errors off a gain, 0.21 | +0.9 ± 0.2 | +1.3 | Yes |
| The average, 0.24 | +0.9 ± 0.2 | +1.2 | Yes |
| The average, 0.06 | +13.0 ± 6.7 | +26.2 | **No** |

- The best trick is always the same: check and call at most one big blind for 5 hands, which gives away 1.6 ± 0.1 big blinds, and strike until the credit is gone. A second round pays for nobody but the attacker of the average at 0.06.
- Limping for 3 hands does cost something, 0.31 ± 0.06. The first sample of 200 sessions couldn't see that.
- **It stays a sum on paper.** No live faker played, and no attacker plans a whole session ahead. The reading: `reading-paper-4000.txt`.

**Step 1 is read (25 December 2026, 03:54 UTC): stop. As it stands, the new council can be milked.** An open hand costs a faker 0.30 big blinds. Five open councils of the new kind lose more than that to both attackers, so acting weak again and again pays, and the long test isn't played.

| Five open councils lose a hand, big blinds | `fcpa6`, our usual attacker | `trap6`, who waits for bluffs |
| --- | --- | --- |
| Today's safer council | +0.02 ± 0.07 | **+0.29 ± 0.08** |
| The new one, "the average" | **+0.48 ± 0.12** | **+0.92 ± 0.13** |

**Today's council stays within its bar, also against `trap6` and also on the outside bot's file.** The best trick is worth about +2 bb/100 over a session, and +5 is allowed.

**The softer councils are read too (25 December 2026, 07:10 UTC): none of the three stays under today's price.** Leaving out the extra bluffs takes away almost half of what `trap6` wins, but 0.50 a hand is still more than 0.30 (for this one version by a hair less than two errors). So each version needs a higher price, and the weak tables below show what is left of the win.

| Five open councils lose a hand, 8 sessions | `fcpa6` | `trap6` | Safe price |
| --- | --- | --- | --- |
| The average | +0.48 ± 0.12 | +0.92 ± 0.13 | 0.24 |
| Two errors off a gain instead of one | +0.40 ± 0.09 | +0.81 ± 0.11 | 0.21 |
| **No extra bluffs** | +0.36 ± 0.10 | **+0.50 ± 0.11** | **0.15** |
| No extra bluffs, no extra folds | +0.36 ± 0.09 | +0.55 ± 0.10 | 0.16 |

- **The extra bluffs cost +0.42 ± 0.13 of the +0.92 against `trap6`,** on the same deals. The extra folds cost nothing we can see (forbidding them too changes +0.05 ± 0.13). Against `fcpa6` no ban makes a clear difference (-0.12 ± 0.12).
- **So about +0.50 stays,** in the council's other changes: calls, bets for value, checks.
- The reading: `reading-softer.txt`.

**The weak tables are read too (25 December 2026, 08:59 UTC, once): "no extra bluffs" at its safe price of 0.15 wins the most of all safe versions, +9.2 ± 2.0 bb/100 more than today's council over the four kinds. But all of that comes from the blind kind and the formula players.** Over the first three kinds together it is +1.2 ± 1.8, so nothing clear. **The second round** rests, for the planner (`../planner/`; below, "Where the second round stands"). The best trick on paper is read again at the same time, because the first sample was too small (below, "A safe version").

**Corrected on 25 December 2026, 15:45 UTC:** until then every figure of this part was three times too large. My reader gave the big blinds of a whole session of 300 hands and called them bb/100. The order and the number of errors each result is from 0 stay the same.

| 80 sessions a kind, bb/100 more than the plain file | formula | amateur | learned | blind kind | **all four** | Minus today's council, all four | The same, first three kinds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Today's, 0.06 | +16.4 ± 2.7 | +8.6 ± 2.7 | +9.1 ± 1.5 | +29.2 ± 3.9 | +15.8 ± 1.4 | | |
| Today's, 0.07 | +14.7 ± 2.4 | +7.4 ± 2.7 | +8.9 ± 1.5 | +27.6 ± 3.8 | +14.6 ± 1.4 | -1.2 ± 0.4 | -1.0 ± 0.5 |
| Today's, 0.09 | +13.2 ± 2.3 | +7.5 ± 2.7 | +8.2 ± 1.5 | +26.4 ± 3.8 | +13.8 ± 1.4 | -2.0 ± 0.5 | -1.7 ± 0.6 |
| The average, 0.24 | +18.6 ± 3.5 | +0.4 ± 3.1 | +6.4 ± 1.4 | +50.8 ± 7.4 | +19.1 ± 2.2 | +3.2 ± 2.0 | -2.9 ± 1.8 |
| The average, the credit buys today's | +21.6 ± 3.5 | +4.6 ± 3.3 | +8.3 ± 1.8 | +50.3 ± 6.3 | +21.2 ± 2.0 | +5.4 ± 1.6 | +0.2 ± 1.4 |
| Two errors off, 0.21 | +19.7 ± 3.7 | +4.8 ± 2.8 | +6.4 ± 1.3 | +41.9 ± 4.9 | +18.2 ± 1.7 | +2.4 ± 1.5 | -1.1 ± 1.5 |
| **No extra bluffs, 0.15** | +24.5 ± 4.1 | +4.7 ± 3.2 | +8.5 ± 1.7 | +62.4 ± 6.7 | **+25.0 ± 2.2** | **+9.2 ± 2.0** | **+1.2 ± 1.8** |
| No extra bluffs, no extra folds, 0.16 | +23.6 ± 3.9 | +1.9 ± 3.0 | +8.1 ± 1.6 | +41.6 ± 6.7 | +18.8 ± 2.1 | +3.0 ± 1.9 | -0.1 ± 1.7 |
| *Not safe:* the average, 0.06 | +47.0 ± 4.8 | +0.2 ± 3.4 | +11.2 ± 2.5 | +65.6 ± 7.3 | +31.0 ± 2.4 | +15.2 ± 2.2 | +8.1 ± 1.9 |

- **At the amateurs no version of the average beats today's council.** The average itself wins 8 ± 3 less there, at either price; no extra bluffs 4 ± 3 less, which may be luck.
- **It is the best of the five new versions with a safe price, on these very cards,** so its figure is a little too good, and it has to repeat on fresh cards.
- **A price of 0.07 for today's council costs 1.2 ± 0.4 at the weak tables.** That is what the outside bot's version would pay to be off the line.
- **The ban and the price together cost 6 ± 2** of what the average wins at 0.06.
- **The second round is played,** by the rule below: no extra bluffs wins more than today's by more than two errors. It tries councils that leave out more, for a lower price.
- **Where the second round stands (14:03 UTC): it rests again,** because the planner (`../planner/`) goes first. The thin slots are complete; of the 8 further parts of "no extra bluffs" two are played and six are missing (10 to 15), about half an hour. **Nobody has read any of them.** This round is for the version after next: the form of the next one is fixed.
- The reading: `reading-weak.txt`.

**The answer for the outside bot's file is in: it stands exactly on the line** (`claude/trap-on-b-1`, `../../outside_bot/council_on_b/trap/`, 100 sessions). `trap6` wins +0.301 ± 0.020 from five open safer councils there, an open hand costs 0.30, and the best trick over a session is worth +2.1 ± 0.2 bb/100 (+5 is allowed). A price of 0.07 would cover it
by two errors. That session played the test on the manager's word of 04:45 UTC. I saw the message at 05:59, when my own 16 sessions there had played and been read. They are in the table below as a first look, and nothing is decided by them.

| Today's safer council, 16 sessions | Our bigger tree's file | The outside bot's file |
| --- | --- | --- |
| `trap6` wins from five open councils, big blinds a hand | +0.298 ± 0.066 | **+0.347 ± 0.049** |
| `fcpa6` | +0.106 ± 0.051 | +0.193 ± 0.066 |
| Does a strike bring more than its price of 0.30? | No, but only just | **Yes, by a little** |
| The best trick over a session: calls at most one big blind for 5 hands, strikes until the credit is gone | +1.7 ± 0.5 | **+2.2 ± 0.4** |
| Calls everything for 5 hands to buy more open ones | -7.7 ± 2.3 | -4.2 ± 3.1 |
| Calls everything for 10 hands | -11.3 ± 4.5 | -8.8 ± 5.7 |

- **Why a strike can bring more than its price and the trick still doesn't pay:** the accounts book far less than acting weak costs. Who calls everything for 10 hands loses 92 ± 7 big blinds to five open councils, and buys 187 hands that bring 65.
- **Without a bar:** who leaves when the credit is gone and comes back under a new name wins +5.8 ± 1.0 bb/100 from one council alone, +25 ± 4 from five (the outside bot's file, `trap6`). With `fcpa6` it was +2.6 ± 1.5 and +10.7 ± 6.0. So names that change stay the weak spot, and more so than we thought.
- **A higher price would leave more room:** 0.07 or 0.09 instead of 0.06. What that costs at weak tables is measured below.
- **Not counted here:** a live faker with `trap6`, and attackers who plan ahead.
- Readings: `reading-today16.txt`, `reading-on-b16.txt`, `reading-caller-b.txt`. An earlier sum here said +8.7 ± 4.0 for the caller (`reading-paper-b-gifts.txt`). It was wrong: it took what calling costs among five plain files, 54 big blinds instead of 92.

**Next: what a safe version costs at weak tables.** The plan for it is below, "A safe version".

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

## Today's council on the outside bot's file (fixed on 25 December 2026, 04:40 UTC, before its first counted hand)

The owner's decision is about that version, so it gets the same step 1: `small:1`, 8 sessions, both attackers, 300 deals a session from all seats, 12,000 deals against five plain files. **The same rule:** a strike pays for itself if it brings more than 0.30 by two errors, it doesn't if less by two errors, and in between eight
more sessions play and the plain figure decides. Beside it the best trick on paper, as in point 2 below, with the bar of +5. It plays on our own small copy of the file (4.2 GB, every answer the same), made on this machine from the download that was here already.

## A safe version (fixed on 25 December 2026, 04:20 UTC; bans and the stricter price added at 04:40 UTC, before the first hand of either)

**Two ideas.** A higher price: if an open hand costs a faker more than it brings, acting weak again and again doesn't pay. Or a council that leaves out the kinds of move an attacker can use (the manager's idea). The credit of 7.5 stays, so it is worth the same as today: about 2.5 bb/100 of a session at most.

**The rule for a price:** what five open councils lose a hand to the worse of the two attackers, plus two errors, divided by five, rounded up to the next 0.01. So every version stays under its own price by two errors against both.

| Version | Price |
| --- | --- |
| Today's | 0.06 |
| Today's with a safe price | 0.09 |
| The average, as it is. Not safe, only for comparison | 0.06 |
| **The average with a safe price** | 0.24 |
| The average only for what a player has truly paid. The credit buys today's council at 0.09 (careful while an account is young) | 0.24 |
| The average, two errors off a gain instead of one | from its own strikes: 0.21 |
| **The average without extra bluffs:** never bets or raises with a weak hand where the file checks, calls or folds. Weak is the room's line: it beats less than 60% of all hands on this board, or of all starting hands | from its own strikes: 0.15 |
| The same, and it never folds where the file stays in | from its own strikes: 0.16 |

1. **Strikes** against the last three: step 1's eight sessions and deals, both attackers. The manager suggested splitting the loss by kind of move. Playing the banned councils says the same directly, and it also counts what a ban changes in the other moves.
2. **The best trick on paper,** for every version with a price: 200 sessions show what acting weak truly costs, 60 what the accounts hold after 3, 5, 10 and 20 hands. Six ways: limping, calling at most 1 or 3 big blinds, limping and giving up, never folding (from the start, or only after the flop).
**Who calls everything** is counted by their chips among five councils instead (400 sessions, 3, 5 and 10 hands of calling), and by strikes at eight councils that met such a caller for 10 hands, both attackers. Added at 06:05 UTC, before its first hand: calling costs far more among open councils than among plain files.
**A price is safe if the upper 95% bound of the best trick is below +5 bb/100 over a session.** The bar before was the plain figure. This one is stricter, because no live faker plays here.
**Read at 10:13 UTC, and that sample was too small to answer** (`reading-paper.txt`). For every version, today's too, the "best trick" is to limp for 3 hands, 99 times a session, with no strike or one: +6.5 ± 7.3 bb/100, upper bound +20.8. That isn't a trick against a council. In 200 sessions limping for 3 hands cost -0.2 ± 0.2 big blinds, and the sum takes that error 99 times.
**So what acting weak costs is measured once more, on fresh cards, with 4,000 sessions instead of 200** (seed 1,317,957, fixed at 10:15 UTC, before its first hand). The bar and the sum stay as they are, the old 200 sessions no longer count, and the accounts are the same. `stays` (never folds after the flop) isn't read: it costs 3.3 in 3 hands, more than all ways but calling everything.
3. **Weak tables:** all versions on the same cards, 80 sessions of 300 hands at each of four kinds. At the first three without the kind of model that knows the players' maker, as in the room's confirming run. The fourth is the blind kind (`gut`), with all models. Read once, when all have played.

**One more version, fixed on 25 December 2026, 07:11 UTC, before any figure of the weak tables was read: today's council at a price of 0.07.** The 100 sessions on the outside bot's file ask for that price ((0.301 + 2 × 0.020) / 5, rounded up). My 0.09 comes from only 16 sessions. It plays on the same cards as the others, by itself afterwards (`soft.sh seven`), and is read together with them.

**A second round, fixed on 25 December 2026, 07:22 UTC, before any figure of the weak tables was read.** The manager's look at 600 tables of single real people (`../folk/`, branch `claude/gifted-hypatia-gvgjrh`) says that a high price eats most of the gain: the average wins +20.3 ± 2.7 bb/100 more than today's at 0.06, but only +7.4 ± 2.3 more at 0.24. So a council that is safe by what it leaves out may be worth
more. Leaving out more is cheap to try, after the weak tables and the best trick above are read:

| Version | Words | What it tries |
| --- | --- | --- |
| No extra bluffs, no extra calls | `bluffs=off&calls=off` | It also never calls where the file folds |
| No thin bets either | `bluffs=off&weak=0.75` | No extra bet or raise with a hand that beats less than 75% of all hands, instead of 60% |
| Both | `bluffs=off&calls=off&weak=0.75` | |

- **Strikes** as before: the same eight sessions and deals, both attackers, the same rule for the price. No extra bluffs plays its eight more sessions too, because half of its price above 0.10 is the error.
- **Those whose price is 0.10 or less** play at the weak tables on the same cards as the others. If none is, this round ends there.
- They are chosen after the others were seen, so whatever they win has to repeat on fresh cards before anybody calls it a gain.
- If no extra bluffs at 0.15 doesn't win clearly more than today's council (two errors, the four kinds together), leaving out more can't help and the round isn't played.

**The proposal** is the safe version that wins the most over the four kinds together. It is chosen on these cards, so its figure is a little too good, and it still has to pass steps 2 and 3 below.

**Is there a hole in a council that bluffs less than it bets for value?** Folding against it is right, and `fcpa6` reads its exact play and folds rightly. So that is covered. What neither attacker does is plan ahead, for example call now because a bluff on the next street will work.

On practice cards (8 sessions at two kinds, never counted) the average kept most of its win at a price of 0.20: +33 of +42 and +67 of +62.

## Steps 2 and 3: only for a version whose strikes don't pay for themselves

**The same bars as before.** The tricks and sizes are fixed here before their first counted hand.

- **The trick:** the best one, on paper or live, is worth less than **+5 bb/100** over a session of 300 hands. Among them two or three made against this council: somebody acts as the player it loves to attack, cheaply, and then turns around. Beside it, without a bar: who leaves and comes back under a new name.
- **Among strong strangers:** the council minus the plain file, less two errors, is above **-1 bb/100**, in chips and priced, and the real strangers are read alone too.

## What was tried on practice cards (never counted)

`practice.txt` has the figures. On seed 1,317,980 the first strikes of `trap6` won more than those of `fcpa6`, against both versions. That is why it is in.

## The programs

`bash build.sh FOLDER TARGET` makes the lab build: this branch, the council's room (`87c3a6d2`; its later commits change no code) and the reader of the outside bot's small file (`e6306d75`), with `on_room.diff`, which lets a council's name carry the words of a trial, and `softer.diff`, the words `rich=`, `bluffs=off`, `folds=off`, `calls=off` and `weak=0.75`. The last two came at 07:19 UTC. With the older words the new build played the same rows as the one before (24 deals on the practice seed). It is never pushed. Without those words it plays as before: a
strike and its plain file from `../../trainer_hands/council_tricks/` came out the same, all 600 rows.

`strike` (new, `engine/crates/council/examples`) plays the strikes of a session in one program, with the same rows as `search lbr6`. `step1.sh` plays step 1, `soft.sh` the search for a safe version, `read.py` reads both.

**For the next version** (`../next_version/PLAN.md` on branch `claude/gifted-hypatia-gvgjrh`): `PEOPLE=1 bash build.sh FOLDER TARGET` makes the lab build with the fifth kind of model, single people (`kinds=GTDRP`, commit `c44cb043` with `with_people.diff`). Every version without P plays the same rows as before: seven versions at two kinds of table, both attackers' strikes at five, notes and
accounts (practice seed). One thing is new there: a line of notes also holds what a player has been through, because the moods of single people come from it. Without that the strikes would have met councils that had forgotten it.

**The words are in the real engine now** (25 December 2026, `engine/crates/council/README.md`, "The next version's words"): `agree=off`, `bluffs=off`, `folds=off`, `calls=off`, `weak=`. Off unless a name asks for them, and only for a fixed council. `rich=` stays in the lab.
The engine without any patch plays exactly the lab build's rows: six versions, today's council among them, and the plain file at two kinds of weak table, both attackers' strikes at four versions, the notes and the accounts. Everything on the practice seed.
**The frozen council plays its very hands:** the exam's own program from `main` (`a4288bdb`) and from this branch, today's council and the plain file at formula, amateur and learned players and among five strong strangers, 12 sessions of 150 hands each, on this lab file. All rows are the same to the last digit. (The council left the file's play in 12, 12, 12 and 4 of them.)

**Can the account book more?** `ACCOUNT.md`: mostly no. One small change is sound and books about a quarter more.

## Seeds (`docs/research/seeds.json`, "council-room-safety", 1,317,941 to 1,317,980)

Acting weak 1,317,941, who calls everything 1,317,947; the strikes' deals 1,317,942; the live fakers 1,317,943; among strong strangers 1,317,944 to 1,317,946; what the account doesn't see 1,317,955 and 1,317,956; what acting weak costs, once more 1,317,957; weak tables 1,317,951 to 1,317,954 with the players 1,316,697 (1,316,696 for practice) of the exam's tuning range;
practice and speed, never counted, 1,317,980. The rest is held.
