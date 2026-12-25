# V2's one lab test: the plan ($0, on the lab file)

**Written on 25 December 2026, 16:37 UTC, changed at 16:54 UTC and at 17:17 UTC (three machines), while the account's tables play and before any figure of them or of this test was read.**

**Known since 17:52 UTC, after the rules were fixed and before any figure of this test: V2 may fail rule 1 at `learned`.** In the account's tables it was 5.9 ± 2.2 behind V0 there. If that is the truth, this test finds it with a chance of about three in four; if the truth is 2 behind, of about one in twelve. V1b as it is was 5.4 ± 2.1 behind, so it has the same risk. **I change no rule.** Whoever wants another one for `learned` has to say so before the three blocks are read.

**V2 is `salt=1&home=seat&pays=0.19&credit=5&agree=off&bluffs=agree`** (`ACCOUNT.md`, `v2.txt`).

**V2P is out, 18:05 UTC, before any figure of this test.** X1, the fifth kind of model, didn't pass its own test (18:01 UTC: +1.8 ± 1.2 over V1b, 1.5 errors where 2.5 were asked; `../people/`). So every line about V2P below falls away: no strikes, no tables, and V2 stays as it is. The manager let every rule of this test stand (18:04 UTC): if V2 falls at `learned`, it falls.

**V2** is V1b (`agree=off&bluffs=agree`) with the account that `ACCOUNT.md` chooses. The correction for big bets (`shy=`) didn't pass its own test at 16:28 UTC, so it is out. **V2P** is V2 with the fifth kind of model, single people, if that passes its own test (X1, `../people/`, `../after_next/`), which ends at about 19:50 UTC.
So this test starts with V2, and V2P joins later **on the same cards**: the program plays the same hands and dice for every council, also in a run of its own.

## 1. Its price, before any table

- **V2 needs no new strikes.** Only the account is new, and an open hand is played the same, so V1b's 16 sessions stand for it.
- **V2P does,** because P changes what the council thinks of a player, an attacker too: notes of its own from the same 40 sessions of acting weak (1,317,941), and `trap6` at five open councils of it, 16 sessions on the very deals of V1b's strikes (1,317,942), `fcpa6` on the first eight. If X1's own page has them by then in this form, they aren't played twice.
- **The price is the higher one of two:** the strikes' rule (the loss and two errors, divided by five, rounded up), and the lowest cent at which the attacker who plans a session has an upper 95% bound under +5 bb/100, for exactly this account (`read.py shapes`).
- **If V2P loses clearly more to strikes than V1b** (2.5 errors, paired by session), that stands at the top of the page, whatever the price says.

## 2. The weak tables

In the same seat on the same cards: **V0** as frozen (0.06), **V1b** as it is at the price that holds for it (0.20), **V2** at its price, and later **V2P** at its own. If the account's rule chooses "as it is", V2 is V1b at 0.20 and there is one council less. The places of `ACCOUNT.md`, with the same models sitting out. P sits out at `learned`, whose players come from the same recorded hands.

| | Players | Tables | Cards |
| --- | --- | --- | --- |
| `folk`, the open people | 1,317,849 | sessions 200 to 319, never seen before | 1,318,610 |
| `formula` | 1,316,671 | the same | 1,318,606 |
| `amateur` | 1,316,671 | the same | 1,318,607 |
| `learned` | 1,316,671 | the same | 1,318,608 |
| `gut` | 1,316,671 | the same | 1,318,609 |

**120 sessions of 300 hands a kind, priced, read once.** From the spread of earlier tables that gives an error of about 1.5 bb/100 for V2 minus V0 over the five kinds, and 0.6 to 0.8 for V2 minus V1b. I expect V2 at least 5 ahead of V0, so three errors or more.

**V2 goes into the rented job if both hold:**

1. over the five kinds (their plain mean) it is ahead of V0 by 2.5 errors, and at none of them behind V0 by 2.5 errors;
2. over the five kinds it isn't behind V1b by one error or more. It has one part more, so it has to be at least as good.

If 2 fails, V1b as it is at 0.20 goes alone. If 1 fails for both, nothing goes into the job. **V1b sits beside V2 in the job either way,** so that the real file decides between them.

**V2P takes V2's place** if X1 passed by its own rules, if 1 holds for it, and if over the five kinds it isn't behind V2 by one error or more. Read once too, when all of its sessions are in. V2's own answer isn't changed by it.

### Three machines, a block each

| Block | Machine | Lab file |
| --- | --- | --- |
| 200 | this one | its own, the one the prices come from |
| 240 | the account's helper (...c8Qc), after block 0 | its own |
| 280 | machine 3 of the next tree (...nRtJ2) | its own `mwi` file: the same tree, 60 card groups, 40 minutes on 4 cores |

- **Same cards and players as planned, and still 120 sessions a kind.** Every difference is taken within one block, so on one file, and then all sessions of a kind are pooled. The two rules stay as they are.
- **The three files are three trainings of the same tree.** So the answer hangs less on one training than with one file. The prices come from the first file only: a strike may be worth a little more on another. The rented job works the price out anew on its own file.
- **By file it is shown too, and decides nothing.** If V2 less V0, or V2 less V1b, over the five kinds differs between two files by more than 2.5 errors of that difference, it stands at the top of the page.
- **Read once, when all three blocks are in.** If a block isn't in 2 hours after the choice of the account, this machine plays it on its own file, and only that one counts.
- **V2P later plays each block on the file that block had.** Otherwise it couldn't be compared with V2 on the same cards.
- Nothing in `engine/` on `claude/outside-base-1` changes between the choice of the account and the last block.

**For the helpers** (4 cores, about 40 minutes; nothing else heavy beside it). Start when `v2.txt` stands here, which is the commit "ACCOUNT, the answer: ...".

```
git fetch origin claude/outside-base-1 && git checkout -B v2-part origin/claude/outside-base-1      # nothing of it is pushed back there
export OUT=$HOME/v2 TARGET=$HOME/v2/target BIN=$HOME/v2/target/release
W=docs/research/runs/council/planner
bash $W/weak.sh build
export FILE=/path/to/your/mwi.bps TABLES=/path/to/its/card/groups
BLOCKS=900 SESSIONS=1 bash $W/v2.sh tables      # practice, 1 to 2 minutes: five lines, none with FAILED; then rm $OUT/v2/*-900.csv*
BLOCKS=240 bash $W/v2.sh tables                 # or 280
```

Then copy `$OUT/v2/*.csv` and `$OUT/v2-steps.txt` to `docs/research/runs/council/planner/v2/`, the steps under the name `steps-240.txt` (or 280), and push them to **your own** branch with "V2 TABLES, block 240" (or 280) as the first line. Say there which file it was and how long it was trained. Please don't read the figures.

## 3. Live, beside it

The attacker who plans a session, at five live V2, 40 sessions on cards 1,318,564, against `trap6` at five plain files on the same cards. It decides nothing: 40 sessions have an error of about 4 bb/100. It shows whether the share of open hands is what the paper says, and whether a debt behaves as written.

## Said beforehand

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| The lab file has 60 card groups, `big-tree` more | Prices and gains may differ | The rented job works out both anew |
| The parts of V2 weren't tried one by one here | A weak part hides behind a strong one | Each had its own test before; rule 2 |
| No strong strangers here | V2 may lose a little among strong files | The rented job, 2,000 sessions |
| Three lab files instead of one | More noise between blocks, none between councils | Every difference is taken on one file, and shown by file |
| V2P is read after V2, on the same cards | V2's good or bad luck there is known by then | Its rule is written here before either is read |
| Thinking time | One more kind of model is about a quarter more | Reported, never a gate |
