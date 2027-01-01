# council: play more against weaker players, without losing to strong ones

Our strategy file plays. At each of our decisions four very different kinds of model of a weaker player
are asked what every move would win, by playing the hand out. Another move than the file's is made
only if **every** kind says that it gains, each after taking off one standard error, and after weighing
what it would cost against copies of our own file.

Offline only. Nothing here touches the live app. The plan, the rules fixed before the runs and the
results: `docs/research/runs/council/PLAN.md`.

## The four kinds

| Letter | Kind | How many |
| --- | --- | --- |
| G | Invented players: soft thresholds on a hand's place, with numbers drawn wide | 300 |
| T | Types learned from recorded hands (`data/README.md`) | 16 |
| D | Doubles of single real people, by a small network | 16 |
| R | Hand-written amateurs, who think in "top pair" and "a draw" | 200 |

Twelve of each kind are asked about each opponent (six in the audit's program).

**A fifth kind, W, is there for tests and off unless it is named** (`wrong.rs`): players who think a hand through but want the wrong thing. Each is a small
strategy file whose training had bent results (`training.goal` in the blueprint README). `kinds=GTDRW&wrong=DIR` asks them too, with `DIR` the folder of the files
and their card groups. `docs/research/runs/council/kinds/README.md` has who they are and what they bring.
**A fifth kind, off unless its letter is asked for: P, single people** (`people.rs`), 200 of them. Each is one small network with a style of its own, by the
maker of `engine/crates/folk`, learned from other sites' hands than the folk (`data/README.md`). They have moods: what they do hangs a little on what everybody saw them win and lose. No council
that is frozen or sits an exam asks them. What they are worth: `docs/research/runs/council/people/`.

## One decision

1. **Read** (`reading.rs`). For each model: which hands would it hold, after what this player did in this hand?
2. **Play out** (`playout.rs`). Deal hidden cards from that, try each move, and let everybody play on.
   First 24 deals a kind, then 72 more for the moves still in the race. We play on in four simple ways,
   and the best one counts.
3. **Compare** (`rule.rs`). Every kind must see a gain of more than one standard error.
4. **Hedge** (`rule.rs`). Play the same moves out against copies of our own file, 100 deals, with a weight of 0.3. `hedge=X` sets
   another weight. A heavier one is cheap, but it doesn't make the council safe without the gate.

**As a fixed strategy** (`salt=N`: `fixed.rs`, `deals.rs`), the same spot always gets the same answer. It hangs on what
everybody can see, our two cards, the salt and the notes, and on nothing else.

- The deals of a spot come from one stream, dealt as if we held nothing. A hand of ours uses the first 24, then
  the next 72, that share no card with it. So nothing hidden can have a say, and all our hands can be asked about at once,
  each with exactly the answer it gets alone.
- Before the flop the suits don't count, as they don't for the file: all hands of a kind get one answer.
- The twelve models of a kind are always the same ones: the most unlike ones (`unlike.rs`). With six it mattered which six.
- The kinds have their say one after the other, the quickest first. A move that one kind sees no gain in is out.

Without a salt it is the audit's program, whose dice come from the deal. That one stays as the thing to measure against.

Two switches come on top (`notes.rs`):

- **Notes.** After each hand of a session, how well did each model foretell each player? The twelve that fit
  best are asked. Notes end with the session.
- **Gate.** The council may act only when everybody still in is 95% sure to be unlike our file.
  - `pays=0.06` (off by default, for fixed councils) lets the council act only while everybody still in has paid for it in hands with shown cards (`account.rs`):
    0.06 big blinds a hand, and as much again for everybody else at the table who may be a council too (`shared=off` drops that). `credit=7.5` is what every account
    starts with. `docs/research/runs/council/PLAN.md`, "Pays first".
  - `loudest=1` caps what a single hand may say for "not like us": a factor of e at most, the hand being played included. What it says for
    "like us" isn't capped, so the gate closes faster than it opens. Without the cap one odd hand can open it, a limp for example,
    and an attacker can use that (`docs/research/runs/council/PLAN.md`, part 4). Off by default. **It isn't enough:** who limps at
    every chance for 20 hands opens the gate all the same.

## On the outside bot's file

`council:plcp:FILE?tables=DIR` stands on the outside bot's file, read by our own reader (`outside::plcp`), and takes every option but `read=`.
That file has gaps: hands and spots without a stored answer, where the bot plays a rule on hand strength. There (`gaps.rs`):

- **A gap never speaks against anybody.** For the gate and the notes it counts as if the file would surely have made the player's move.
- **The council is quiet:** the file's own move is made if our hand has no stored answer, and for the rest of the hand if at a move of somebody still in
  more than one in twenty of the hands that player could hold had none.
- **One place says "this hand doesn't count":** `Council::hand_counts`. It is asked before any gate.
- **The account of `pays=` books nothing** for a shown hand that met a gap at one of the player's moves, neither a gift nor a gain.
- `quiet=X` sets another share, `quiet=1` leaves only the first rule, `quiet=off` neither.

Our own files always have an answer. On them nothing changes. `--example gaps` counts how often it happens at a table.
`docs/research/runs/outside_bot/COUNCIL_ON_B.md` has the figures and the reasons.

## Use

As an agent (`engine/crates/arena/agents.json`), wherever a program takes a name:

```
council:FILE?tables=DIR&read=never-all-in+near-all-in&map=1
council:FILE?tables=DIR&notes=off&gate=off
council:FILE?tables=DIR&kinds=GTD
council:FILE?tables=DIR&salt=1
council:plcp:FILE?tables=DIR&salt=1&home=seat
```

- `kinds=` leaves a kind out, for a test at a table made from that kind. `kinds=none` is the plain file.
- `salt=N` makes it a fixed strategy. `asked=N` (12) is how many models of each kind it asks, `set=N` (0) which ones: the
  first twelve in order of unlikeness, the next twelve, and so on.
- `home=salt` (the default with a salt) draws the file's own move from the spot, our cards and the salt.
  `home=seat` draws it at the table like the plain file, with the same number, for comparisons.

- `limit=MS` is the time for one decision at the table. When it is up, the file's move is made. Whoever reads the
  council's chances gets the answer without a clock.

### The next version's words

Off unless a name asks for them, and only with `salt=N` (a fixed council). Without them a council plays its very hands as before: a test holds that, and so do the tables of `docs/research/runs/council/room_safety/`. No frozen council has any of them.

| Word | What it does |
| --- | --- |
| `agree=off` | The plain average over the kinds of model decides. Usually every kind has to see a gain |
| `bluffs=off` | Never bets or raises with a weak hand where the file checks, calls or folds |
| `bluffs=agree` | The same, unless every kind of model sees the gain. Then the bluff is weighed by the kind that sees the least, as in the frozen council. For `agree=off` |
| `folds=off` | Never folds where the file stays in |
| `calls=off` | Never calls where the file folds. A raise there is `bluffs=off`'s matter |
| `calls=agree`, `sizes=agree` | Like `bluffs=agree`, for calls where the file folds and for another size where the file bets or raises too. `sizes=off`: never another size (`docs/research/runs/council/worth_price/ALONE.md`) |
| `weak=X` (0.6) | For `bluffs=`: a hand is weak if it beats less than this share of all hands |
| `debts=on` | The account of `pays=` may go below 0. Usually it stops there, so bad luck in the bookings is forgotten and good luck counts (`docs/research/runs/council/planner/ACCOUNT.md`) |
| `counts=now` | With `pays=` or `second-pays=`: what was used on a player counts once for everybody who can still be a council **now**, not for as many as could be in the hand in which it was used. The same against five councils, cheaper among weak players once we know them (`docs/research/runs/council/cheaper_safety/README.md`) |
| `clean=CREDIT:PRICE[:debts]` | With `shared=off&door=X&counts=now`: the told door has a purse of its own, and the account belongs to the other door alone, kept to the last bit as if there were no told door. A hand that only the told door opens (at its start or at one of our decisions) costs PRICE. Only what he gives to us while we play our file fills the purse: moves before our fold, in hands in which the council was open to him at none of our decisions. CREDIT is for those who sit there in the first hand of our session; a later name starts with nothing. `docs/research/runs/council/alone/told_cheat/clean/README.md` |
| `upper=FREE:RATE` | With `shared=off&door=X&counts=now`: the told door is shut to whoever the notes are surer of than FREE + RATE x hands when the hand starts (the logarithm of the odds that the player isn't like our file). Somebody who strikes at an open council plays far more unlike the file than weak people do. The other door has no such line, and an account of its own as with `clean=`; the told door's purse never runs dry unless `clean=` names one, but whoever comes later than the first hand of our session has none. `docs/research/runs/council/alone/told_cheat/upper/README.md` |
| `fits=FREE:RATE` | With `shared=off&door=X&counts=now`: the told door is shut to whoever none of our weak kinds explains: the player's moves and shown hands cost the kind that fits best more than FREE + RATE x hands bits above what it expected itself (`src/surprise.rs`), when the hand starts. Weak people stay around 0, somebody who strikes at an open council is over 1 bit a hand. The other door knows nothing of it. Same page |
| `shout=X` | With `shared=off&door=X`: at the told door no single hand may say more than X for "not like us", the hand being played included; what it says for "like us" isn't bounded. A real weak player is a little unlike us in nearly every second hand. Somebody strong who limps now and then, only to look unlike us, is so loudly and seldom. With `shout=1&rise=0` he has to do it in more than half of his hands, and that costs him more than he wins. The other door counts every hand in full, as without the word (`docs/research/runs/council/alone/told_cheat/third/README.md`) |
| `copies=X` | With `pays=`: where several councils may share what a player gives, a hand costs the price times their number to the power X, from 1 (as always) to 4. At 2 it costs 25 times the price beside four strangers and once the price when we surely sit alone, so the credit can be large (`docs/research/runs/council/alone/README.md`) |
| `sure=X` | How sure the council must be that a player is unlike us before it acts against them, and before it takes them for no council: from 0.95 (as always) to below 1. A strong player who isn't one of us passes the usual line by luck now and then. Off in every named council: a measurement (`docs/research/runs/council/alone/README.md`) |
| `rise=X` | How much surer the council must be with every hand that it has notes on a player for: from 0 (as always) to 0.5, added to the logarithm of the odds, where 95% is 2.94. Against weak players the notes grow surer by 0.1 to 0.25 a hand, and a strong player who isn't one of us stays just above the usual line all evening. Off in every named council: a measurement (`docs/research/runs/council/alone/README.md`) |
| `own=X` | With `counts=now`, for that study only: where everybody else is surely no council, a player's own account need cover only the part X of what is used on them, and the rest comes from what the whole table gave. 0.75 is the smallest X that keeps somebody who sits with one of ours within today's bot's own bound, by a thin margin, and it didn't win enough on fresh cards (+3.0 ± 1.6 where 2.5 errors were asked) |
| `shy=C:C:C:C:C:C` | The models fold to big bets more often than they say, by six sizes of bet. `shy=G..._T..._D..._R...`: six numbers for each kind (`docs/research/runs/council/big_bets/README.md`). Right about people, stopped in chips |
| `second=FILE2&second-pays=X` | **A second strategy file** (`src/second.rs`, `docs/research/runs/council/two_files/PLAN.md`). At our first decision of a hand: if everybody still in is surely unlike us and has X in the account, the whole hand is played from FILE2. A hand costs an account the council's price if the council was open, else X. Copies, readings, bookings and the hedge stay with the first file. Same tables of card groups for both. The two words go together. Read on 25 Dec 2026: nobody passed (`README.md` there). **With them a player is "maybe one of us" if either file explains him,** or a switcher between both, for the gate and for the price |
| `second-gate=X` | The second file asks to be X sure that a player is unlike us (0.95 to below 1; usually 0.95 as the council) |
| `stranger=FILE@CARDS[@RULES]` | **A third answer in the notes: strong, but not one of us.** Once for each file of another strong player, with its own card groups and how it hears bets (`plcp:FILE` for the outside bot). Nobody whom one of these files explains is called weak, for the gate and for the price. The files play nothing and nobody is dealt cards by them. At a table that such a file wasn't made for (other stacks, two players) our own file answers wherever it is lost (`src/strange.rs`). Not with `second=` or `loudest=`. Off in every named council: a measurement (`docs/research/runs/council/strong_stranger/README.md`) |
| `guests=PAYS:FROM[:WAY]` | The council may also be open while somebody is still in who hasn't paid or isn't surely unlike us (a guest), as long as somebody else in the hand has and is (a host). A guest holds what our file would hold and plays on by it. Every hand dealt with a guest at the table costs the fullest host's account PAYS more, and that much plus FROM must be there beyond the usual price. WAY as in `bold=`; without it as the other words say (`docs/research/runs/council/mixed/README.md`) |
| `plans=file` | When a move is tried out, we may also play on by our own file: a fifth plan beside the four simple `PLANS` (`docs/research/runs/council/own_plan/README.md`) |
| `plans=file-before` | The same at our decisions before the flop only. After it the four simple plans, as ever |
| `ahead=N:K` | When a move is tried out, we may also play on by asking the council again at each of our later decisions of the hand: one plan more beside the simple ones. It is asked with N deals of each kind of model and K models for each player and kind, drawn by what it believes where the move is made. `12:2` is the form that was judged: +33.1 ± 2.5 bb/100 over our best bot's council at five weak ones, for 255 to 270 ms a move on one core (`docs/research/runs/council/rest/PLANNING_BUILD.md`) |
| `trust=FREE:RATE` | With the notes and `ahead=` or `plans=file`: those two count only while one of our weak kinds explains everybody still in, as `fits=` counts it, and nobody of them came late (30 hands or fewer, and fewer than half of the longest sitter's). Against anybody else the council plays to the letter as without the two words. It opens and shuts no door, and works in a told council and in one that isn't (`docs/research/runs/exam/told/PLANNING.md`) |
| `raises=average` | After the flop, a raise with a good hand (`weak=`) where the file calls: the plain average of the kinds decides, still one error off. About every other move each kind must see the gain, as ever (`docs/research/runs/council/own_plan/README.md`) |
| `draws=real` | **A strong draw is four to a flush with a card of theirs in it, or two ways to a straight**, for the invented players, the amateurs and our own play-outs. Without the word three to a flush on the flop counts too, even with a single card of theirs: 36 of 100 hands instead of 7. The learned kinds and the doubles keep the label they were learned with (`docs/research/runs/council/draws/README.md`) |
| `doubles=large`, `doubles=small` | The doubles copy 16 people drawn from a smooth distribution of styles, whom nobody ever was, and no longer 16 rows of recorded ones (`data/styles.txt`, `docs/research/runs/council/smooth_d/README.md`). `:1` to `:3` after it: another draw, for measuring |
| `moves=off` | Keeps the notes and the accounts and chooses the file, but changes no move. Fast: nothing is played out |

`kinds=GTDRP` adds single real people as a fifth kind of model (`docs/research/runs/council/people/README.md`). It isn't a word of this table: a name could always choose its kinds.

**A crowd remembered from earlier evenings, only in a trial** (`crowd=FILE+FILE...`; `crowd-part=`, `crowd-first=`; `src/crowd.rs`, `docs/research/runs/council/crowd/README.md`): one kind more in the average, the blank average of
our four kinds corrected by what earlier evenings with other people taught. Tonight's hands say which of the files is heard, and whether any is. It has no say in the gate, the accounts or `trust=`, and
no name leads to one. `--example lesson` plays the evenings that teach, `tools/council/crowd/learn.py` makes the files: sums over everybody of an evening, nothing of a single person.

**A price belongs to one set of words.** `agree=off` alone at today's `pays=0.06` can be milked (`docs/research/runs/council/room_safety/README.md`).

**The lab program**, `cargo run --release -p council --example lab`, plays versions and the plain file at the exam's weak tables
(tuning seeds only), at five strangers, or at players who change after 150 hands: the same cards and dice for all.
`docs/research/runs/council/read.py` reads its rows.

**How much is left, and which step leaves it**, `--example room` (tables of the exam's three kinds, `gut`, the open people of `folk`, or our own practice players): the plain file, the council with one step of caution after another, and somebody who knows
the very strategies that sit there. That last one is **a measuring tool and no bot**: it has no agent's name and may never sit an exam. The other ways of weighing (`agent::Trial`: without an
error taken off, more deals, all kinds in one pot) can't be asked for by a name either. `docs/research/runs/council/room/room.py` reads it, `README.md` there has what came out.
It also plays a second file: an arm may hold `second=`, or be `file=PATH`, that file alone in every hand. `--table files --five 'NAME;NAME'` seats strategy files, or live councils (`council:NAME`). `--price 0` leaves the priced figures out. The switch is priced like a move: each hand that the second file plays is played out by both files from our first decision (column `switched`). The rows say how many hands came from the second file, in how many the council was open, and what was charged and booked (`docs/research/runs/council/two_files/two_files.sh`).

**How well our models foretell a player**, `--example bits`: bits lost for each decision, with the player's cards known, by the truth, the right maker, each kind, softer weights and models that are fitted during the session. `docs/research/runs/council/reading/bits.py` reads it.
Its ways of reading are switches of `room` too, off by default and without an agent's name: `within=P` and `between=P` (a model counts by its fit to the power P, within its kind and between the kinds; above 1 it is a number of hands N, and the power is N / (N + hands)), `keep=X` (with `between=`: every kind keeps the part X of an equal say, whatever it foretold), `pull=B:A:F` (every model asked
is corrected towards what this player did, `B` and `A` say how strongly it is pulled back before and after the flop, `F` is the least chance of any move) `fitted=N` (how many models of a kind are corrected, 64), and `deals=X` (X times the deals for every kind, to compare few kinds with many at the same number of deals in all). `docs/research/runs/council/reading/README.md` has what came out: nothing that is adopted. `keep=` is from `docs/research/runs/council/say/README.md`: better in bits, stopped in chips.
The numbers of `shy=` (above) are counted and asked for by `examples/big.rs`. `diary=X` writes down what the council believed about every move that isn't the file's, and asks again on X times the deals (`src/diary.rs`, `room --diary FILE`, `docs/research/runs/council/huge_bets/README.md`). It changes no move.

**Every candidate, not only the chosen one:** `log=on` with `room --log FILE` writes down every candidate move at every open decision (`src/ledger.rs`): what each kind says of it in both looks, its worth among copies,
what is known of the players, how surprised each kind is by them (`src/surprise.rs`), and its true price. It changes no move. `docs/research/runs/council/judge/log.py` reads it, `README.md` there has what it is for.

**What the players of kind W are like**, `--example wrong`: how many hands each plays, raises, folds and shows among practice players, and what it wins.

**What players give away**, `--example gifts`: somebody sits down with five copies of our file, and every move is priced against the file's own,
with the player's cards and with what the others would hold. No council plays. `docs/research/runs/council/shown.py` reads it.

**Somebody who knows `pays=`**, `--example faker`: they sit down with five live councils, act weak until they have paid, strike as fcpa6 while the councils are open, and pay again.
`docs/research/runs/council/pays.py` reads it.

**Somebody who plans a whole session around the account**, `--example planner`: ways of paying among five councils that never open (`--who limps:1`, `trap6`, `books:trap6:1`), and an attacker who reads five live councils' books at every hand
(`--who plans:trap6:0 --council 'salt=1&...'`). `docs/research/runs/council/planner/read.py` reads its rows. It is a measuring tool and no bot.
`--example account` works out from those rows what such a session wins at most, for one price or for two (`second-pays=`), and the lowest prices that keep it under a bar. The same sums as `read.py modes`, for a machine without numpy (`tests/account.rs`).

## For the attackers

LBR6 reads a fixed council as it reads a file (`strategy.rs`, `search lbr6`):

```
search lbr6 --settings fcpa6 --against 'council:FILE?tables=DIR&map=1&salt=1&home=seat&notes=off&gate=off' --play blueprint:FILE
```

- **Its chances for every hand at once.** With `home=seat` our file still mixes at the table, so a hand has a chance for each
  move. With `home=salt` every hand has one move, and the attacker knows it.
- **Only the hands it may still hold are judged.** A hand that its own moves so far would have brought here less than a
  thousandth as often as its likeliest one gets the file's chances. It hardly weighs in anybody's sums. A hand that is
  really held is always judged. `seldom=N` sets another bar than 0.001, and 0 judges every hand.
- **With notes**, the attacker needs to know what the council knows. `frozen=NOTES@SESSION@HANDS` gives it notes that stay as
  they are, one council a place. `examples/warm.rs` makes them: somebody acts weak among five councils for a while.
  Its `--odds` tells after every hand how sure each council is that a player isn't like our file.
- **A council on trial can be read too**, by `warm`, `strike`, `lone` and `faker`: `--council` takes the words of a trial, a name still doesn't. With `pull=` a line of
  notes also holds the models fitted to the player. A council takes only those that were fitted in its own way, and says so if they aren't there. `faker --again N` looks
  at the notes again every N hands of a strike, for councils that change much from hand to hand.
- **`--example paper` checks it on a real file:** five councils sit with somebody who acts weak, their notes go to paper, and every move of the next hand is made again from
  there. It ends with an error if one differs. Run it for every version with new words before it is tested against fakers (`docs/research/runs/council/reading/FAKERS.md`).

LBR6's report counts the spots and the time (`council` in its JSON). What a reading costs: `docs/research/runs/council/PLAN.md`.

**The models at the trainer's practice table**, `--example practise`: a lab training in which every other seat is a player of these kinds with a
chance p, for a whole hand (`src/population.rs`, `blueprint::WeakSeats`). `docs/research/runs/trainer_hands/weak_seats/` has what came out.

## What is checked

- **At the practice table they are themselves** (`tests/practice_table.rs`): at 400 random points of the bigger tree a kind, the moves drawn in the
  trainer are the shares that the model gives, and its bets land on the menu's sizes by the mapping's chances.
- **It is the audit's council.** `tests/port.rs` plays stored hands again that the audit's program played, and
  makes the same move each time.
- **The fixed strategy** (`tests/fixed.rs`). The cards nobody sees are dealt again and the chairs moved: no answer may
  differ, with notes and gate or without. All hands at once get the answers they get one by
  one. An ignored test does all this on a real strategy file (`COUNCIL_FILE`).
- **What the attackers read** (`tests/strategy.rs`) is what it plays: at the table, for all hands at once, and with frozen
  notes in the next hand of a session.
- **Notes on paper** (`tests/paper.rs`) rebuild the council at the table, whatever the trial: no move of the hands that follow may differ. The test also makes the moves from
  notes without the hands and the fitted models, and wants to see a difference there, so it would notice.
- `tests/notes.rs`: with the cap no hand says more than it may, and an odd hand now and then opens the gate far less often.
- `tests/ledger.rs`: a log changes no move, and from the log alone the council's rule makes the council's very move.
- `tests/table.rs`: at the arena's tables every move is legal, and nothing is carried from one session to the next.
