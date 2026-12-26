# SAFE RIVER, lab: no. The promise can be kept, but it wins next to nothing that fewer "any hand" don't win too

**The answer (26 December 2026, 17:04 UTC), first seed and fresh cards.** A river search can promise that no hand wins more from it than from our file (section 5). Is that worth something?

- **By the written rule: no.** `safe=0.2&known=0.01` was the only one of five forms to pass on the first seed. On fresh cards it passes five of six conditions and misses the first: at the outside bot's table it wins +0.171 ± 0.069 over `known=0.01`, 2.497 errors, and the rule asks for 2.5. **That is a miss by a hair, and a miss.**
- **The hair isn't what matters.** Over both seeds it does win there (+0.21 ± 0.06, 3.8 errors). But 5% "any hand" beside `known=0.01`, which we have had since this morning, wins the same:

| `safe=0.2&known=0.01` less 5% "any hand" with `known=0.01`, paired | First seed | Fresh cards | Both |
|---|---:|---:|---:|
| Outside bot | +0.04 ± 0.06 | -0.07 ± 0.07 | -0.02 ± 0.05 |
| Copies | -0.03 ± 0.04 | -0.24 ± 0.06 | **-0.14 ± 0.04** |
| Learned | -0.18 ± 0.04 | -0.10 ± 0.07 | **-0.14 ± 0.04** |
| Formula | -0.03 ± 0.10 | +0.04 ± 0.08 | +0.01 ± 0.06 |
| Amateur | +0.23 ± 0.11 | +0.07 ± 0.08 | +0.15 ± 0.07 |
| **The attacker wins more from it** | -0.99 ± 0.20 | -0.92 ± 0.28 | **-0.96 ± 0.17** |

- **What the promise is good for:** the attacker, and that did repeat. He wins about 1 bb/100 less from it than from the 5%, of 28 to 32 in all.
- **It doesn't hold the weak tables without `known=`.** Every such form loses 1.3 to 2.8 there on the first seed, like today's search.
- **It doesn't close the gap to the real hands** (+2.4 and +2.7 at the outside bot's table). That gap is knowledge of what he holds, and a promise knows nothing.

**The last form is out too (18:03 UTC).** `safe=0.05&known=0.01` passed the whole rule on the fresh cards and fails on its second seed, at two conditions: outside bot +0.13 ± 0.13 (0.9 errors, 2.5 asked), learned -0.12 ± 0.05 (2.4 errors behind, 2 allowed). It plays like 5% "any hand" (section 10).
**No form goes on.**

**My advice:** don't take it to big-tree, and don't build it for the turn. The promise takes about 1 from the attacker's 28 to 32, and costs 0.14 among copies and at the learned table. What makes our river play easy to attack is `known=0.01` itself (12 to 16 without it, 28 to 32 with it).

*Below: the page as it grew, each part written before the next figure.*

## 0. As it stood before the first figure: most of it is built since 24 December, and among strangers it brought nothing

**26 December 2026, 13:45 UTC, before any new figure.** $0, lab file only, one free machine. The answer to the rest is expected by 17:00 UTC.

The order was: a river search that doesn't need the guess of the other player's hands. No hand of his may win more from our new play than from the file. **This is a reason against it, written before building, as the order asks. The part that is still open gets measured all the same.**

## 1. It exists

`safe=SHARE` in an `over:` name (`subgame/src/door.rs`, `Safe` in `search/src/solve.rs`), built on 24 December (`../search_next/river/better/`). It is the gadget of Burch, Johanson and Bowling, mixed with the guess:

- For every hand he could hold, the most it can win against the file from the start of the river is worked out (one best answer, with the bets really made in the tree).
- Beside the guessed hands, SHARE of all his hands are any hand. Each of those chooses at the start: take that value, or play on.
- So where our new play gives a hand more than the file does, that hand comes in and we pay for it. The larger SHARE, the stricter. A test holds it to the last half percent of the pot, for both players, with a guess that leaves out two thirds of his hands (`nobody_wins_more_through_the_door_than_from_the_old_strategy_whatever_the_guess`).

**Why not the pure gadget,** where the guessed hands choose too: then no hand can be pushed below the file's value, every safe play is worth the same to the solver, and the guess wins nothing. The guessed hands have to play on. That is the form that is built.

## 2. Among strangers it was measured, and it brought nothing

8,571 rivers, 22,500 hands a table, bb/100 against search with 20% "any hand" (`../search_next/river/better/RESULTS.md`):

| Lab file, among | The wrong guess costs | `safe=0.3` | `safe=0.6` | `safe=0.9`, nearly strict |
|---|---:|---:|---:|---:|
| Five of the outside bot | 4.89 ± 0.38 | +0.13 ± 0.08 | +0.06 ± 0.11 | **-0.06 ± 0.14** |
| Five of our own stranger | 3.56 ± 0.23 | +0.01 ± 0.08 | -0.09 ± 0.12 | -0.27 ± 0.15 |
| Copies | 0.70 ± 0.06 | +0.13 ± 0.06 | -0.17 ± 0.12 | -0.62 ± 0.13 |

So of the gap that the order wants to close, safety closes at most 0.3 of 4.89 at the outside bot's table. **It does not lie "somewhere between today's search and the real hands". It lies on today's search.**

## 3. Why: two reasons

1. **The gap is knowledge, not safety.** Search with the real hands wins more because it knows what he holds. A promise about the worst case tells us nothing about what he holds. He would have to be the player who punishes us, and a stranger's file isn't.
2. **The promise is weak, because our file is easy to attack.** An attacker who knows everything about our play wins on the river (410 rivers, `../strong_guess/README.md`):

| He plays against | bb/100 he wins outright |
|---|---:|
| Our plain file | 44.3 |
| Search with `known=0.01`, 20% "any hand" | 32.4 |
| **Today's search, 20% "any hand"** | **15.2** |

"Not more than from the file" allows 44.3 in all. Today's unsafe search already gives him a third of that.

## 4. What nobody has measured

- `safe` at the three weak tables.
- The attacker against `safe`.
- `safe` together with `known=0.01`. A name couldn't say both; that was one line. `known=` takes rare moves out of a finished solve, so it can break the promise. The attacker's row will show how much.

## 5. The exact test holds (14:15 UTC, before any figure of the test below)

A perfect opponent, hand for hand, against the new play and against the file: how much more does the luckiest of his 1,326 hands win? On 12 drawn rivers, with drawn guesses (one hand in up to nine guessed at all, by any weight), in pots:

| The search | The luckiest hand wins more than from the file |
|---|---:|
| The guess alone | up to 0.088 |
| `safe=0.9` | 0.0007 to 0.0050 |
| `safe=0.98` | 0.0003 to 0.0010 (the solve's own gap is 0.001) |

So the promise is kept as far as SHARE asks for it. Six of these rivers are a test now (`on_any_river_and_with_any_guess_the_safeguard_gives_no_hand_more`, in `search/src/over.rs`), beside the one of 24 December.

New in the names: `safe=` and `known=` can stand together. **The promise is then the solve's, before its rare moves are taken out.**

## 6. The test

The hands of `strong_guess`: 9,000 a table, seed 1,319,211, five tables, a lab file of 20 card groups in the seat. The rows for the file, for `known=0.01` with 20%, and for the real hands must come out digit for digit as there. The attacker on the same 410 rivers.

**Five forms:** `safe=0.05`, `safe=0.2`, `safe=0.9`, `safe=0.2&known=0.01`, `safe=0.9&known=0.01`. (SHARE takes the place of `blind=`, so 0.05 and 0.2 are the "5% instead of 20%" of the order.) Beside them today's search with 20%.

**The rule** (the order's, made exact). A form goes on to big-tree if

- at the outside bot's table it wins more than `known=0.01` with 20% by 2.5 errors, **and**
- it is behind it at none of the other four tables by 2 errors, **and**
- the attacker, with his real hands, doesn't win more from it by 2 errors.

Five forms are tried on one seed, so a form that passes must do it again on fresh cards (seed 1,319,853) before it goes on. **Order:** the attacker and the outside bot's table first. The other four tables run whatever comes out there, because the order's guess about the weak tables is worth an answer.

**What I expect:** no form passes.

- Outside bot: every form within 0.5 of today's search, and ahead of `known=0.01` by less than 2.5 errors.
- Weak tables: without `known`, 1 to 3 bb/100 behind it, like today's search. A weak player doesn't take what we offer him, so a promise about what he could take changes little.
- Attacker: `safe=0.9` gives him more than today's 15.2, because it may give what the file gives. With `known=0.01`, about as much as `known=0.01` alone.

**What would prove me wrong:** a form without `known` that is level with it at the weak tables. That would be worth more than the rest of this page.

**What it can't show:** pots of three, the turn, big-tree itself.


## 7. Results so far (14:45 UTC): the attacker and the outside bot's table

bb/100 more than `known=0.01` with 20% "any hand", 9,000 hands, 777 rivers. Attacker: what he wins outright with his real hands, 410 rivers.

| Form | Outside bot | Against today's search | The attacker wins | More than from `known=0.01` |
|---|---:|---:|---:|---:|
| Our plain file | -1.87 ± 0.55 | -2.34 ± 0.68 | 44.3 | +11.82 ± 1.50 |
| `known=0.01`, 20% | 0 | -0.47 ± 0.37 | 32.4 | 0 |
| Today's search, 20% | +0.47 ± 0.37 | 0 | 15.2 | -17.29 ± 1.17 |
| `safe=0.05` | +0.91 ± 0.40 | **+0.44 ± 0.12** | 15.5 | -16.92 ± 1.21 |
| `safe=0.2` | +0.75 ± 0.38 | **+0.29 ± 0.10** | 15.0 | -17.43 ± 1.19 |
| `safe=0.9` | +0.07 ± 0.35 | -0.40 ± 0.25 | 15.2 | -17.24 ± 1.15 |
| **`safe=0.2&known=0.01`** | **+0.25 ± 0.09** | -0.21 ± 0.38 | 32.3 | -0.16 ± 0.22 |
| `safe=0.9&known=0.01` | -0.11 ± 0.18 | -0.58 ± 0.42 | 30.8 | -1.66 ± 0.47 |
| Told his real hands | +2.43 ± 0.30 | +1.96 ± 0.51 | 29.9 | -2.57 ± 0.66 |

- **`safe=0.2&known=0.01` passes the first and the third condition** (+0.25 is 2.8 errors). The four other tables decide. I expected no form to get this far.
- **Two of my expectations are wrong already.** `safe=0.9` gives the attacker no more than today's search does. And without `known=`, the safeguard with 5% or 20% beats today's 20% "any hand" (3.6 and 2.9 errors), for the same attacker. It is small: 0.3 to 0.4 of the 2 that the real hands are worth.
- **Digit for digit?** The old call gives the old rows, every field (24 numbers, 67 rivers). With other forms beside them, 32 of the 410 attacked rivers and 84 of the 777 differ a little in the table's values, never in the attacker's: a line that comes up in less than 0.2% of play is played on by the file, and that share counts over all forms together. The earlier rows differ from each other in the same way.

**The three weak tables (15:45 UTC).** bb/100 more than `known=0.01` with 20%, 9,000 hands each; in brackets how many errors that is:

| Form | Learned | Formula | Amateur |
|---|---:|---:|---:|
| Today's search, 20% | -1.14 ± 0.35 (-3.3) | -1.49 ± 0.41 (-3.6) | -3.00 ± 0.67 (-4.5) |
| `safe=0.05` | -1.50 ± 0.37 (-4.1) | -1.89 ± 0.52 (-3.7) | -2.78 ± 0.75 (-3.7) |
| `safe=0.2` | -1.34 ± 0.36 (-3.8) | -1.46 ± 0.41 (-3.6) | -2.46 ± 0.69 (-3.6) |
| `safe=0.9` | -1.97 ± 0.35 (-5.6) | -1.42 ± 0.49 (-2.9) | -2.49 ± 0.66 (-3.8) |
| **`safe=0.2&known=0.01`** | -0.10 ± 0.05 (-1.9) | -0.06 ± 0.15 (-0.4) | **+0.63 ± 0.19 (+3.3)** |
| `safe=0.9&known=0.01` | -0.90 ± 0.15 (-5.9) | -0.17 ± 0.31 (-0.6) | +0.34 ± 0.36 (+0.9) |

- **The order's guess, that the safeguard holds the weak tables without `known`, is wrong.** Every form without `known=` loses 1.3 to 2.8 there, like today's search.
- **`safe=0.2&known=0.01` still passes,** at the learned table only just: 0.10 behind is 1.9 errors, and the line is at 2.

**Copies (15:55 UTC), the last table: `safe=0.2&known=0.01` +0.36 ± 0.06 (+5.7 errors).** The other forms: today's search -0.32 ± 0.41, `safe=0.05` +0.63 ± 0.42, `safe=0.2` +0.14 ± 0.40, `safe=0.9` -1.43 ± 0.31, `safe=0.9&known=0.01` -0.66 ± 0.18.

**So on the first seed `safe=0.2&known=0.01` passes the whole rule, the only form that does. I expected none to.** The repeat is running.

**But is it the promise that wins, or only that fewer "any hand" are mixed in?** That question isn't in the rule. A smaller share of "any hand" beside `known=0.01` was already played on the same cards (`../strong_guess/`). Paired, `safe=0.2&known=0.01` against it:

| | Against 0% | Against 5% | Against 10% |
|---|---:|---:|---:|
| Outside bot | -0.06 ± 0.05 | +0.04 ± 0.06 | +0.08 ± 0.08 |
| Copies | -0.18 ± 0.06 | -0.03 ± 0.04 | +0.21 ± 0.05 |
| Learned | -0.19 ± 0.05 | -0.18 ± 0.04 | +0.07 ± 0.05 |
| Formula | +0.07 ± 0.15 | -0.03 ± 0.10 | +0.05 ± 0.16 |
| Amateur | +0.07 ± 0.10 | +0.23 ± 0.11 | +0.39 ± 0.15 |
| **The attacker wins more from it** | **-1.47 ± 0.31** | **-0.99 ± 0.20** | **-0.51 ± 0.18** |

- **At the tables it is worth what 5% "any hand" is worth, no more.** The gain over 20% isn't new.
- **What the promise buys is on the attacker's side:** the winnings of the small share for the holes of the large one. He gets 1.0 ± 0.2 less than from 5%. But of 32.4 that is little: the holes come from `known=0.01` itself, and the promise can't close them.
- **A warning for big-tree:** there, under the council, 5% was 0.23 ± 0.04 behind 20% at the learned table (`../strong_guess/README.md`), and so 20% was kept. The learned table is also where this form does worst here.

## 8. The repeat, written before the four other tables are read (14:50 UTC)

- **Seed 1,319,853**, the same six runs, the same rule word for word. On it stand `known=0.01`, today's search, every form that passed on the first seed, and one new form: **`safe=0.05&known=0.01`**.
- Why the new one: without `known=`, 5% did a little better than 20% on the first seed. So it is picked after a look, and the first seed can't judge it. If it passes on the fresh seed, that counts as its first pass, not its second: it needs another seed of the block (1,319,854).
- If no form passes on the first seed, the repeat isn't run.
- **Added at 15:56 UTC, before any figure of the fresh seed was read:** 5% "any hand" beside `known=0.01` plays on the same fresh cards, only to compare. It isn't up for the rule. My guess: at the tables the two are level again, the learned table a little worse for the safeguard, and the attacker wins about 1 less from it.

## 9. The repeat on fresh cards (17:03 UTC)

Seed 1,319,853, 9,000 hands a table, the attacker on 383 rivers. bb/100 more than `known=0.01` with 20%, in brackets how many errors:

| | `safe=0.2&known=0.01` | `safe=0.05&known=0.01` (new) | 5% "any hand", `known=0.01` (to compare) | Today's search | Told his real hands |
|---|---:|---:|---:|---:|---:|
| Outside bot: over by 2.5 errors | **+0.17 ± 0.07 (2.497): misses** | +0.28 ± 0.09 (3.0) | +0.24 ± 0.08 (2.9) | +0.59 ± 0.40 | +2.72 ± 0.33 |
| Copies: not behind by 2 | +0.27 ± 0.05 (5.5) | +0.53 ± 0.08 (6.9) | +0.51 ± 0.08 (6.7) | -1.00 ± 0.21 | +0.65 ± 0.09 |
| Learned: the same | -0.05 ± 0.09 (-0.6) | +0.01 ± 0.10 (0.1) | +0.05 ± 0.07 (0.8) | -1.13 ± 0.22 | +0.28 ± 0.15 |
| Formula: the same | +0.15 ± 0.09 (1.7) | +0.17 ± 0.10 (1.6) | +0.11 ± 0.09 (1.2) | -0.38 ± 0.46 | +2.50 ± 0.56 |
| Amateur: the same | +0.17 ± 0.11 (1.6) | +0.07 ± 0.12 (0.6) | +0.10 ± 0.11 (0.9) | -3.98 ± 0.60 | +3.04 ± 0.47 |
| The attacker: no more by 2 | -0.04 ± 0.25 (-0.2) | +0.67 ± 0.34 (1.97) | +0.88 ± 0.25 (3.5): misses | -15.73 ± 1.35 | -1.07 ± 0.50 |
| He wins outright | 27.9 | 28.7 | 28.9 | 12.3 | 26.9 |

`known=0.01` with 20% itself gives him 28.0, the plain file 38.0. The program that reads the rule: `programs/rule.py`. My guess before (level at the tables, learned a little worse, the attacker about 1 less) held, except that copies are worse too.

## 10. The second pass of `safe=0.05&known=0.01` (18:03 UTC)

Seed 1,319,854, 9,000 hands a table, the attacker on 386 rivers. bb/100 more than `known=0.01` with 20%, in brackets how many errors. Last column: this form less 5% "any hand", paired, over both fresh seeds.

| | `safe=0.05&known=0.01` | 5% "any hand", `known=0.01` | Today's search | Told his real hands | The form less the 5%, both seeds |
|---|---:|---:|---:|---:|---:|
| Outside bot: over by 2.5 errors | **+0.13 ± 0.13 (0.9): fails** | +0.14 ± 0.13 (1.1) | +0.14 ± 0.24 | +2.44 ± 0.30 | +0.02 ± 0.02 |
| Copies: not behind by 2 | +0.58 ± 0.09 (6.4) | +0.52 ± 0.09 (6.1) | -0.77 ± 0.26 | +0.61 ± 0.10 | +0.04 ± 0.02 |
| Learned: the same | **-0.12 ± 0.05 (-2.4): fails** | -0.07 ± 0.05 (-1.6) | -1.34 ± 0.33 | +0.36 ± 0.18 | -0.05 ± 0.03 |
| Formula: the same | +0.02 ± 0.18 (0.1) | +0.06 ± 0.16 (0.4) | +0.14 ± 0.39 | +2.28 ± 0.41 | +0.01 ± 0.03 |
| Amateur: the same | +0.23 ± 0.13 (1.7) | +0.20 ± 0.12 (1.7) | -2.60 ± 0.65 | +4.72 ± 0.70 | -0.00 ± 0.04 |
| The attacker: no more by 2 | +0.39 ± 0.22 (1.8) | +0.42 ± 0.20 (2.1) | -14.11 ± 0.99 | -0.77 ± 0.56 | -0.12 ± 0.10 |

At 5% the promise is so soft that it changes nothing that can be measured: at every table the two are within 0.05 of each other. At 20% it does change something, 1 bb/100 for the attacker, and costs 0.14 among copies and at the learned table.
