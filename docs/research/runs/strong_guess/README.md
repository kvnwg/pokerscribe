# FIFTH SHARE, FRESH CARDS: YES. Beside `known=0.01`, 5% "any hand" wins +0.20 ± 0.09 over 20% at the outside bot's table (2.2 errors) and loses at none of the other four

**For the exam's candidate (all five tables in, rule read once at 10:35 UTC, 26 December 2026):** take 5%. It wins a quarter of a big blind a hundred hands among strong strangers and half a big blind among copies. At the weak tables it is worth nothing either way.

| Five of (9,000 hands a seed, bb/100, against 20%) | First seed, 5% | **Fresh cards, 5%** | Both together | Fresh cards, no share at all |
|---|---:|---:|---:|---:|
| The outside bot | +0.32 ± 0.09 | **+0.20 ± 0.09** | +0.26 ± 0.06 | +0.32 ± 0.12 |
| Copies | +0.54 ± 0.08 | **+0.51 ± 0.07** | +0.53 ± 0.05 | +0.61 ± 0.09 |
| Amateur | +0.56 ± 0.15 | **-0.08 ± 0.11** | +0.24 ± 0.09 | -0.16 ± 0.15 |
| Formula | -0.13 ± 0.11 | **-0.02 ± 0.08** | -0.08 ± 0.07 | -0.06 ± 0.11 |
| Learned | +0.10 ± 0.05 | **-0.00 ± 0.09** | +0.05 ± 0.05 | -0.04 ± 0.12 |

- **The rule, written before the hands:** over 20% by 2 errors at the outside bot's table (it is 2.2), and more than 0.5 behind at none of the others (the worst is -0.08). Both hold.
- **What I got wrong:** I expected about +0.5 at the amateurs' table again. That figure of the first seed was luck.
- **The price:** an attacker who knows exactly how we play wins 0.8 ± 0.2 bb/100 more with 5% than with 20% from the hands the outside bot really has, and up to 2.9 ± 0.5 from hands our file hardly expects. `known=0.01` itself gives him 17 (the table of holes below).
- **How far it carries:** a lab file with 20 card groups in the seat, not big-tree, and the river search alone, without the council. The size at the outside bot's table is small, and if 5% were no better, this seed alone would show 2.2 errors about once in 75 times.
- **Afterwards, under the council on `big-tree` (the manager, 10:35 UTC): no.** There 5% is 0.23 ± 0.04 behind 20% at `learned`, and +0.09 ± 0.02 and +0.04 ± 0.03 at the other two (`../council_river/README.md`). The exam's bot plays with the council, so it keeps 20%.

## The split of `known=0.01`

**`known=0.01` for bets and raises alone (`only=raises`): the attacker's holes go down to 24% (big-tree: 25%), BUT AT ALL THREE WEAK TABLES IT LOSES MOST OF WHAT THE WHOLE RULE WINS**

**BUNDLE READY: 5a45471a8** (09:43 UTC): main at d873d2fbb, this folder and its engine words, nothing else. All tests of `search` and `exam` pass (462, 0 failed, 14 ignored as on main), the whole engine compiles, `step1.sh` was tried from it, and the joined engine plays 31 rivers of
this page digit for digit as before. Every new word is off unless named: `only=`, `at=`, `upto=` beside `known=`, and in the truth program `attack`, `sizes`, `told`, `reads`, `library`, `solver`. The reviews of the search road (`../search_road/REVIEW_*.md`, `review/`) aren't in it; they came back
onto this branch one commit later. `experiments.md` isn't touched.

**26 December 2026, 09:53 UTC. Lab tables, not our best file: the file in the seat was trained for 12 minutes and has 20 card groups after the flop, big-tree has 200.** $0, one free machine, seeds 1,319,201 to 1,319,240. The
plans below were written and pushed before their figures. Nothing here meets the bar (a third of the cost among five of the outside bot).

A lab file in the seat, 9,000 hands a table, seed 1,319,211, bb/100, one standard error. "Rest" is the other half of the rule: rare checks, calls and folds held back, rare bets free.

| Five of | **`only=raises` against the whole rule** | `only=rest` against the whole rule | The whole rule against today's search | `only=raises` against today's search | `only=rest` against today's search |
|---|---:|---:|---:|---:|---:|
| Formula | **-0.91 ± 0.31** | -0.81 ± 0.31 | +1.49 ± 0.41 | +0.58 ± 0.30 | +0.68 ± 0.29 |
| Amateur | **-2.63 ± 0.86** | -1.53 ± 0.39 | +2.99 ± 0.67 | +0.36 ± 0.75 | +1.46 ± 0.54 |
| Learned | **-1.68 ± 0.30** | +0.28 ± 0.24 | +1.13 ± 0.35 | -0.54 ± 0.25 | +1.41 ± 0.28 |
| Copies | +0.28 ± 0.37 | -0.94 ± 0.23 | +0.32 ± 0.41 | +0.59 ± 0.19 | -0.63 ± 0.40 |
| The outside bot | **+0.68 ± 0.33** | -0.41 ± 0.23 | -0.47 ± 0.37 | +0.21 ± 0.27 | -0.88 ± 0.31 |

- **By the lines I wrote before the first figure: no.** `only=raises` had to stay within 0.5 of the whole rule at the weak tables. It misses that at all three. It keeps 39%, 12% and nothing of what the whole rule wins there, and under half was my line for "the guess is wrong, and that is the end of it".
- **Among strong players it is the better half:** +0.68 ± 0.33 at the outside bot's table, +0.28 ± 0.37 among copies, and an attacker finds 24% of the holes instead of 59%.
- **Why the two sides differ.** At the amateur and learned tables search's rare calls, folds and checks lose most of the money, at the formula's table both halves about alike. My reading, not measured: search believes that they hold what our file
  would hold, and folds or calls by that. Against somebody who knows our play these same moves are what protects us: a hand that never folds, or never calls, is easy to attack. So it is a trade, not a free win.
- **What follows for D2, if big-tree says the same:** it should be better than D against the attackers and the outside bot, and worse at the weak tables. So its weak rows are the ones to look at, beside D's on the same hands. Its own written rule stays as it is.
- **What this can't say:** how large it is on big-tree. The lab file has good moves under 1% that a fine file doesn't have. The attacker's shares were the same on both files; the wins were not (at the outside bot's table the whole rule loses 0.47 ± 0.37 here and wins 0.88 ± 0.10 on big-tree).

## With `known=0.01` in place

`known=0.01` is the find of claude/anchored-1: search makes no move that the file makes less than 1% of the time with that hand. All guesses below are held against it. A lab
file in the seat, 9,000 hands a table, seed 1,319,211, bb/100, one standard error.

| Wins over the search with `known=0.01` and 20% "any hand" | Outside bot | Copies | Formula | Amateur | Learned |
|---|---:|---:|---:|---:|---:|
| **No "any hand"** | **+0.41 ± 0.12** | **+0.74 ± 0.11** | -0.06 ± 0.17 | **+0.80 ± 0.21** | +0.08 ± 0.06 |
| 5% "any hand" | +0.32 ± 0.09 | +0.54 ± 0.08 | -0.13 ± 0.11 | +0.56 ± 0.15 | +0.10 ± 0.05 |
| 10% "any hand" | +0.21 ± 0.06 | +0.39 ± 0.06 | -0.03 ± 0.08 | +0.39 ± 0.11 | +0.08 ± 0.04 |
| Doubt 0.05 / 0.2 / 0.22, no "any hand" | +0.18 ± 0.06 | +0.15 ± 0.06 | -0.12 ± 0.11 | +0.23 ± 0.13 | -0.16 ± 0.04 |
| 20%, but only of hands about as strong | +0.34 ± 0.11 | +0.59 ± 0.10 | -0.09 ± 0.14 | +0.69 ± 0.21 | +0.02 ± 0.07 |
| Our file and a solve of the turn, no "any hand" | +0.39 ± 0.12 | | | | |
| The solve of the turn alone, no "any hand" | +0.18 ± 0.19 | | | | |
| The real hands | +2.43 ± 0.30 | +0.75 ± 0.11 | +3.56 ± 0.54 | +4.06 ± 0.66 | +0.00 ± 0.18 |
| Today's search, which may make any move | +0.47 ± 0.37 | -0.32 ± 0.41 | **-1.49 ± 0.41** | **-2.99 ± 0.67** | **-1.14 ± 0.35** |
| Today's search with the real hands | +5.08 ± 0.59 | +0.79 ± 0.43 | +4.98 ± 0.78 | +3.29 ± 0.90 | -0.16 ± 0.39 |

The manager's three questions:

1. **Is dropping "any hand" worth more or less now?** Among strong players the same (+0.41 where it was +0.46 at the outside bot's table, +0.74 where it was +1.09 among copies). At the weak tables more: without `known` it lost
   0.76 at the formula's table and 0.52 at the learned one, with it nothing. The share kept search from leaving the file on a wrong guess, and `known=0.01` does that better.
2. **How much of the 4.6 is still there?** Half. With `known=0.01` the real hands win +2.43 ± 0.30 more, without it +4.61 ± 0.48. The other half needs moves the file never makes. So nobody can take both:
   the better the guess, the more `known=0.01` costs.
3. **What does an attacker win?** From the smaller share a little, from `known=0.01` itself a lot. Next section.

- **The solve of the turn beside the file adds nothing** (+0.39 beside +0.41). Alone it is no better than our file. That was the last idea on the list.
- **On this lab file `known=0.01` itself wins nothing at the outside bot's table** (today's search is 0.47 ± 0.37 better). On our best file the other session counted +0.88 ± 0.10 for it there. A lab file with 12 minutes of training
  has good moves under 1% that a real one doesn't have. So the lab can say what the guess is worth beside `known=0.01`, not what `known=0.01` is worth.

## What an attacker wins

An attacker who knows exactly how we play every hand, and answers best on the river: check, call, fold, the file's own bet sizes, the pot, all in. Worked out exactly on 410 rivers of the outside bot's table (4,500 hands, `Attack` in
`search/src/quality/rest.rs`, tested against a count by hand). This is the most anybody can win there with these moves, not what a real opponent wins. bb/100 more than he wins from the search with `known=0.01` and 20%:

| Our river | With the hands the outside bot really has | With any hand | With hands our file hardly expects |
|---|---:|---:|---:|
| The plain file | +11.8 ± 1.5 | +12.5 ± 1.5 | +12.5 ± 1.6 |
| **Today's search (any move)** | **-17.3 ± 1.2** | **-18.1 ± 1.3** | **-18.1 ± 1.4** |
| `known=0.01`, 20% | 0 | 0 | 0 |
| `known=0.01`, 10% | +0.3 ± 0.1 | +1.6 ± 0.3 | +1.8 ± 0.4 |
| `known=0.01`, 5% | +0.8 ± 0.2 | +2.7 ± 0.5 | +2.9 ± 0.5 |
| `known=0.01`, none | +1.3 ± 0.4 | +4.2 ± 0.6 | +4.6 ± 0.7 |

- **`known=0.01` gives back more than half of what search takes from an attacker.** The plain file is 29 bb/100 easier to attack on the river than today's search, and `known=0.01` stands 17 of those 29 away from today's search.
- **The smaller share costs far less:** at 5% an attacker wins 1 to 3 bb/100 more, with no share 1 to 5. Every row with search stays harder to attack than the plain file.

**The same on our best file** (big-tree-small, sha256 05a2ae68..., played by the session of claude/anchored-1, 407 rivers of the outside bot's table, same table numbers;
its page is `docs/research/runs/anchored/`). What an attacker wins there with the hands the outside bot really has, against `known=0.01`:

| Our river | Lab file | Holes left | Big-tree | Holes left |
|---|---:|---:|---:|---:|
| The plain file | +11.8 ± 1.5 | 100% | +14.6 ± 1.7 | 100% |
| `known=0.01` | 0 | 59% | 0 | 61% |
| `only=rest` | -3.3 ± 0.7 | 48% | -2.1 ± 0.7 | 55% |
| **`only=raises`** | -10.2 ± 0.9 | **24%** | -13.5 ± 2.4 | **25%** |
| Today's search | -17.3 ± 1.2 | 0% | -22.6 ± 1.7 | 0% |

I expected a big file to have fewer holes. That was wrong: it has as many, and the split falls the same way. So the lab table is a fair stand-in for this question. The command, from a checkout with this page in it:

```
OPT="streets=river&blind=0.2&known=0.01" ARMS="by=ours&blind=0 by=ours&blind=0.05" ATTACK=1 LABEL=split SEED=1319211 \
ALSO="streets=river&blind=0.2 streets=river&blind=0.2&known=0.01&only=raises streets=river&blind=0.2&known=0.01&only=rest" \
  bash docs/research/runs/strong_guess/programs/step1.sh FILE.bps CARD_TABLES outside:B-small.plcp:buckets-200 OUT 150
```

`FILE.bps` is the unlocked file, `CARD_TABLES` its 200 groups. In what it prints, `guess` is the search with `known=0.01`. Without `ATTACK=1` and with 600 in the place of 150 it tells the wins more exactly. `ALSO` takes any other
searcher too (`step=`, `anchor=`), a space between them.

## The split: which forbidden moves give the attacker his 17 back? (written 08:03 UTC, before a figure)

Two new words, off unless named: `known=0.01&only=raises` holds back rare bets and raises alone, `known=0.01&only=rest` rare calls, folds and checks alone. And a softer form: `upto=0.05` leaves a rare move up to 5% of
the hand's play. All at the five lab tables on seed 1,319,211 beside `known=0.01`, and the exact attacker at the outside bot's table (the same 150 table numbers).

- **The manager's guess:** the bad rare moves are bets and raises, the attacker's gain comes from folds and calls the file never makes. Then `only=raises` keeps the wins and gives little back.
- **Mine:** the same way round, but not so clean. A bet the file never makes also tells the attacker less, so I expect `only=raises` to give back a quarter to a third of the 17, `only=rest` the most of it. Of the wins at the weak
  tables I expect two thirds with `only=raises`. `upto=0.1` should keep little of either.
- **What would change my mind:** if `only=raises` gives back more than half of the 17, or keeps less than half of the wins at the weak tables, the guess is wrong, and that is the end of it.
- **It counts as right if** at the three weak tables and among copies `only=raises` is no more than 0.5 behind `known=0.01`, not behind it by more than 2 errors at the outside bot's table, and the attacker gets back less than a third of the 17.

### What came out: the attacker (08:17 UTC)

The outside bot's table, the same 410 rivers, bb/100 with the hands the outside bot really has. "Holes": how much of what the plain file gives an attacker beyond today's search is still there.

| Our river | Attacker wins, against `known=0.01` | Outright | Holes left |
|---|---:|---:|---:|
| The plain file | +11.8 ± 1.5 | +44.3 | 100% |
| Rare moves up to 5% of the hand's play | -3.0 ± 0.2 | +29.5 | 49% |
| **`known=0.01`** | 0 | +32.4 | **59%** |
| `known=0.01`, 5% "any hand" | +0.8 ± 0.2 | +33.3 | 62% |
| `known=0.01`, no "any hand" | +1.3 ± 0.4 | +33.7 | 64% |
| **`only=rest`: rare calls, folds and checks held back** | -3.3 ± 0.7 | +29.1 | **48%** |
| Rare moves up to 10% | -5.0 ± 0.4 | +27.4 | 42% |
| **`only=raises`: rare bets and raises held back** | **-10.2 ± 0.9** | +22.2 | **24%** |
| Today's search, any move | -17.3 ± 1.2 | +15.2 | 0% |

- **Which half does he live from? Mostly our folds and calls.** Holding those back gives him 14.0 of the 17.3 back, holding back bets and raises 7.1. (More than 17.3 together: many holes can be closed by either.)
- **So the guess has the right direction, but it misses my line.** I allowed `only=raises` a third of the 17, it gives back 41%. It is not wrong by the other line either (more than half).
- The softer forms are no way out: even at 10% most of the rule's price stays. At the five tables they lose to the whole rule everywhere too, 0.3 to 1.4 with up to 5% and 0.4 to 2.0 with up to 10%.
- "Outright" counts the pot he comes for, so only the differences say something about our play.

## Where the last 24% come from (written 08:48 UTC, before a figure; not played)

**Not played:** `only=raises` is no candidate any more, since the weak tables. The program stands (`programs/sizes.sh`), should somebody want it.

`only=raises` still leaves an attacker 24% of the holes. Two cuts, on the first 100 table numbers of the same seed at the outside bot's table:

- **By our spot:** the rule put on at one spot alone (`at=`): we are first to act, we were checked to, we face a bet of up to a third of the pot, of about the pot, of more, or we were raised. How much of the 24% comes back with each?
- **By his bet:** he may use only one kind of bet size (up to a third of the pot, up to 1.1 pots, more). He also gets bets of 0.2, 0.33 and 2 pots that our file doesn't know.

What I expect: more than half comes from the two spots where nobody has bet yet. There the file has many hands that it never bets, so he knows that our check holds them and that he may check or bet behind for free. Rare raises
over his bet should count for less than a third. By size I expect the usual bets first and the tiny ones second, since a tiny bet can only be punished by a raise.

**It is one thing** if one spot or one size makes up more than half. Then the cheap rule is to leave our rare moves free just there, and I count at the five tables what that costs. If no spot reaches a third, there is no cheap rule and I say so.

## The confirming seed (question A written 07:50 UTC, before any of its hands)

Seed 1,319,221, the same five tables, 9,000 hands each, read once when all five are in:

- **5% "any hand" beside `known=0.01`, against 20%.** It keeps three quarters of what no share at all wins (+0.32 of +0.41) for two thirds of what that gives an attacker. **Yes** if it wins over 20% at the outside bot's
  table by 2 errors and loses more than 0.5 at none of the other four.
- No share at all plays beside it, for the page only.
- **What I expect (09:54 UTC):** the same as on the first seed: +0.2 to +0.4 at the outside bot's table, about +0.5 among copies and the amateurs, nothing at the formula's and learned tables. It would change my mind if it lost more than 0.3 anywhere, or won less than 0.1 at the outside bot's table.
- **Changed at 09:53 UTC, by the manager's word:** two more questions (`only=raises` in the place of the whole rule) are dropped, since the weak tables answered them. 32 table numbers of the outside bot had been played with that rule in the seat; they were deleted unread. The seed's cards are the same, so nothing was seen.
  Amateur and the outside bot play first, and their figures may be told as a first look, because the exam's candidate is named at about 10:40 UTC. The rule is still read on all five.
- **Read at 10:35 UTC, once, with all five in: YES.** The figures stand at the top of this page.

## The ceiling: what would a twin of the stranger win?

A twin is the stranger's own recipe (card groups, bet sizes), trained a second time with other random numbers. No guess that doesn't know the stranger's hands can hope for much more. We can't make a twin of the outside
bot, so this is a lab table: a lab stranger in our seat, five of another lab file in the others. 9,000 hands, 749 rivers, seed 1,319,211, no "any hand" in any row.

| The others' moves read by | Wins over today's guess | Of the cost | Wins over our own file |
|---|---:|---:|---:|
| Their own file (the real hands) | +2.68 ± 0.26 | all | +2.11 ± 0.22 |
| **A twin of it** | **+1.62 ± 0.24** | **60%** | +1.05 ± 0.21 |
| Our file and two others of the lab, no twin | **+1.27 ± 0.21** | **47%** | **+0.70 ± 0.15** |
| The same and the twin | +1.48 ± 0.21 | 55% | +0.91 ± 0.16 |
| One other file of the lab | +1.09 ± 0.28 | 41% | +0.53 ± 0.23 |
| Our own file | +0.57 ± 0.15 | 21% | |

- **Even a twin leaves 40% on the table.** Two files of one recipe don't play the same hands the same way.
- **A library works among lab strangers, and not among five of the outside bot** (+0.38 ± 0.15 there, no better than our file alone with +0.46 ± 0.14). All lab files sort cards by one method, with other random numbers and
  other bet sizes. So a library helps as far as it holds files *like* the stranger, and the lab's table flatters it. The outside bot's table is the one that counts.

## Step 2, first ideas

A lab file in the seat, 9,000 hands a table (551 to 777 rivers), seed 1,319,211. bb/100 won over today's guess, one standard error. "Doubt": this share of the time a move says nothing
about the hand, before the flop / on the flop / on the turn.

| Guess of the others' hands | Five of the outside bot | Five copies | Formula | Amateur | Learned |
|---|---:|---:|---:|---:|---:|
| The real hands (what is there to win) | +4.61 ± 0.48 | +1.10 ± 0.15 | +6.47 ± 0.86 | +6.29 ± 0.80 | +0.98 ± 0.23 |
| **Our file, no "any hand"** | **+0.46 ± 0.14** | **+1.09 ± 0.15** | **-0.76 ± 0.33** | +0.19 ± 0.25 | **-0.52 ± 0.12** |
| Our file, 5% "any hand" | +0.38 ± 0.10 | +0.84 ± 0.13 | -0.50 ± 0.24 | +0.17 ± 0.18 | -0.29 ± 0.09 |
| Our file, 10% "any hand" | +0.23 ± 0.07 | +0.60 ± 0.08 | -0.26 ± 0.14 | +0.20 ± 0.13 | -0.15 ± 0.06 |
| Doubt 0.05 / 0.2 / 0.22, no "any hand" | +0.28 ± 0.08 | +0.25 ± 0.07 | -0.02 ± 0.16 | +0.32 ± 0.14 | -0.18 ± 0.06 |
| The same, 5% "any hand" | +0.15 ± 0.07 | -0.03 ± 0.05 | +0.02 ± 0.18 | +0.22 ± 0.13 | -0.17 ± 0.05 |
| Doubt 0.1 / 0.4 / 0.45, no "any hand" | -0.15 ± 0.13 | **-0.87 ± 0.11** | -0.07 ± 0.23 | +0.20 ± 0.18 | -0.28 ± 0.10 |
| Doubt 0.1 / 0.4 / 0.45, 5% "any hand" | -0.25 ± 0.15 | -1.07 ± 0.12 | -0.04 ± 0.22 | +0.14 ± 0.18 | -0.23 ± 0.10 |
| A library of four files, 20% "any hand" | -0.04 ± 0.16 | | | | |
| A library of four files, no "any hand" | +0.38 ± 0.15 | | | | |

1. **Doubt by street: no.** It brings the guess nearer to the real hands in bits (2.0 to 1.8), and it loses money. The reason: "the move says nothing" adds weak hands. The others' average hand at the river beats 68% of
   all hands. Our file's own guess says 68%, today's guess with 20% "any hand" says 65%, and doubt says 65% too. Money hangs on how strong the others are, more than on which cards they hold.
   My advice of 03:55 UTC to put doubt in was wrong.
2. **A library of four files: no gain in money**, though it is the nearest guess of all (1.6 bits).
3. **Our file's guess has no lean.** Without "any hand" it is right on average after every line of play I looked at (checks, calls and bets on each street, small and big pots). So there is no simple correction to learn.
4. **Dropping "any hand" wins a little here.** On our best file the tries of 24 December already found at most +0.13 ± 0.08 for a smaller share. It is there for safety, so its price is known, not its worth.
5. **At the weak tables "any hand" earns its keep.** Taken away whole, it costs -0.76 ± 0.33 at the formula's table and -0.52 ± 0.12 at the learned one, both past the 0.5 we allow. With 10% nothing is
   lost past 0.26. So the share would have to depend on who sits there: little against players our file foretells well, today's 20% against the others. Not built, and with `known=0.01` not needed.

Step 1 on our best file is off since 05:15 UTC: its answer would change nothing now.

## Step 1: where the guess is wrong

A lab file (12 minutes of training) sits in the seat. Among five of the outside bot a wrong guess costs it 3.83 ± 0.39 bb/100, close to the 4.07 ± 0.18 of our best file there. So
this small table is a fair stand-in. Figures: bb/100 won over today's guess.

| The real chances put in for | Five of the outside bot, 9,330 of 18,000 hands | Five lab strangers, 18,000 hands |
|---|---:|---:|
| **All moves, and no "any hand": the whole cost** | **+3.83 ± 0.39** | **+2.25 ± 0.16** |
| All moves, but the 20% of "any hand" stay | +2.49 ± 0.29 | +1.41 ± 0.12 |
| Only the moves before the flop | +0.12 ± 0.10 | +0.26 ± 0.05 |
| Only the moves on the flop | +0.53 ± 0.22 | +0.42 ± 0.07 |
| **Only the moves on the turn** | **+1.34 ± 0.18** | **+0.55 ± 0.09** |
| Only checks | +0.64 ± 0.13 | +0.28 ± 0.05 |
| Only calls | +0.85 ± 0.15 | +0.54 ± 0.07 |
| Only raises of a size our file knows | +0.37 ± 0.10 | +0.47 ± 0.08 |
| Only raises of a size it doesn't know | +0.36 ± 0.23 | (there are none) |
| No move, but the 20% taken away | +0.08 ± 0.38 | +0.10 ± 0.25 |

One bot in all five other seats; one standard error. The outside bot's table was stopped at half its length: its answer was clear, and the machine was needed.

**What it says:**

1. **The turn is the worst read street.** Before the flop hardly anything is lost, although two in three of the outside bot's raises there have a size we don't know.
2. **Odd sizes are not the main thing.** Rivers after an odd raise cost more because their pots are bigger. The real chances of the checks, or of the calls, win more than those of the odd raises.
3. **The 20% of "any hand" is a third of the cost** (1.3 of 3.8, and 0.8 of 2.3). It is worth nothing today and it stands in the way of any better guess. So a better guess has to come
   **with** a smaller share: with the 20% in place even a perfect reading of every move wins back only two thirds.

## Why the turn is read so badly

A move says something about the hand. Counted in bits, for each move by itself, how much of that does each reader catch? (Each with its own best share of doubt. 274 rivers.)

| Moves of the outside bot | All there is | Our lab file | A second lab file, other card groups | Both | Both and a solve of the turn |
|---|---:|---:|---:|---:|---:|
| Before the flop | 1.45 | 0.81 | 0.82 | 0.91 | |
| Flop | 0.61 | 0.11 | 0.10 | 0.13 | |
| Turn | 0.59 | 0.11 | 0.11 | 0.14 | 0.16 |

- **Before the flop our file catches more than half, after it less than a fifth.** On the flop and the turn two strong files make the same move with different hands.
- **A twin catches four fifths.** A file with the *same* card groups and bet sizes, trained a second time with other random numbers, reads 0.33 of 0.41 bits on the turn. A file with other card groups reads 0.15 of it.
  So what differs between strangers is mostly how they put hands together, not luck in the training.
- **So today's guess believes far too much after the flop.** The best share of "this move says nothing" is about 0.4 on the flop and 0.45 on the turn, and 0.05 to 0.2 before it. That holds for both strangers,
  the lab's and the outside bot. Today's guess has no such doubt about a single move, and 20% of "any hand" at the end instead.
- **More files help, slowly.** Two files catch a third more than one. By the usual rule for averages (each two files agree about 40%), eight files with card groups of their own would catch twice as much as one, and no number of them more than 2.3 times.
- A solve of the turn (Pluribus's way) reads as well as a file does, not better, and adds a little beside one. In our code today the others' moves are never read by the solve.
- Blurring our own file over other card groups helps very little (0.11 to 0.12).

## The question

On the river our search has to guess which hands the other player holds. Today it reads every move of the others with our own file: how often would *we* make this move with each
hand? Then it mixes in 20% of "any hand at all". Among five of the outside bot that search wins +1.04 ± 0.26 bb/100 over the plain file. With the others' true hands it would win
+5.11 ± 0.30 ([`../search_next/river/truth`](../search_next/river/truth)). So the wrong guess costs **4.07 ± 0.18 bb/100**. How much of that can be won back without
knowing the stranger's file?

**The bar**, as on 24 December: win back a third of the cost (1.36 of 4.07 among five of the outside bot) by 2 errors, and lose at most 0.5 among copies and at each weak kind.
Choose on one seed, confirm once on another. This is a measurement, not a gate: somebody else reviews it before it decides anything.

## What the rows we have already say

The 5,091 rivers of big-tree among five of the outside bot, split again (no new hands):

| Raises of the other player before the river | Rivers | What the wrong guess costs, bb/100 | Of the pot |
|---|---:|---:|---:|
| All of a size our file knows (within 10%) | 49% | 0.88 ± 0.05 | 1.7% |
| One is up to 50% off | 33% | 1.92 ± 0.14 | 2.7% |
| One is further off | 18% | 1.27 ± 0.11 | 2.5% |

So four fifths of the cost come after a size that our file doesn't know. But those are also the big pots: as a share of the pot the guess is only one and a half times worse there.

## The plan for step 1

`exam::reads` (`engine/crates/exam/src/reads.rs`) puts the player's real chances in for some of the moves only. The rest
is read by our file as today, and the 20% of "any hand" stay. Then today's search plays the same river with that guess, and its play is worked out exactly over all hands, as in the truth test.

- By street: before the flop, flop, turn. By kind: check, call, a raise of a size our file knows, a raise more than 10% off (`odd`).
- Each one alone put right, and each one alone left wrong. The parts don't add up: a guess is a product of its moves.
- Beside them: the 20% taken away from today's guess, and the 20% added to the truth.
- **Two checks:** all moves read by our file must give today's search digit for digit, and all moves read truly without the 20% must give the truth. Both are tests (`exam/tests/reads.rs`).
- A second measure that needs no search: how far the guess is from the real hands, in **bits**. 0 is the truth. It has much less luck in it than bb/100, so ideas are sorted by it first and then judged in bb/100.

Tables: a lab file (12 minutes of training) in the seat, 100 bb, six players.

| Table | Others | Hands |
|---|---|---:|
| Lab strangers | Five of a lab file with other card groups and the same bet sizes | 18,000 |
| The outside bot | Five of its small file: other card groups **and** other bet sizes | 18,000 |
| Copies | Five of the seat's own file | 6,000 |

The outside bot against a lab file is a harder table than against big-tree. So these figures say **where** the guess is wrong; how much it is worth has to be counted with big-tree in the seat, on a
machine that has it. Seeds: 1,319,201 the trial (108 rivers, to time the program), 1,319,202 step 1.

## The plan for step 2

1. **A library of strong files** with other card groups and other bet sizes. Every move is read by each of them, and each counts by how well it foretold this player's moves so far.
   The file that sits in the others' seats is never in the library.
2. **Pluribus's way:** where search has solved a street itself, the others' moves there are read by the solve, with the size that was really bet in its tree. In our code today that isn't so: only our own hand is read
   by the solve, the others' always by the file (`search/src/over.rs`, `ranges`: the solve is asked only for `m.seat == me`).

Chosen by bits and bb/100 on seed 1,319,211, confirmed once on 1,319,221, with big-tree in the seat if a machine has it.
