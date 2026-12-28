# Does a search before the flop close the hole at foreign bet sizes? ($0)

**Status (13:22 UTC, 26 December): the big-raise patch (part 7), `from=1.6`, has passed, one question at the second asking.** For the file alone it passes every question. Under the council `amateur` missed its bar at the first reading (-1.02 ± 0.64 from 10,800 hands) and passed at the second (-0.51 ± 0.56 from 48,000 fresh hands, down to -1.64, and -2 is allowed). With it and the reading rule `tiny-first` together, a learner who never saw our file wins +11 ± 11 bb/100 from five of it after a million hands; from the plain file it wins 488 ± 9. The attacker LBR6-wide-T wins 176.7 ± 4.6 instead of 311.2 ± 4.4. The patch costs nothing at the three weak tables (+0.10 ± 0.04) and wins a little among the outside bot (+0.11 ± 0.03). **The two patches before it are out** (parts 5 and 6: they win at the outside bot's tables and lose elsewhere), and the search itself doesn't close the hole in the lab (-0.08 ± 0.06). Work in progress since 25 December 2026. Nothing here adopts a version, and nothing paid is started from here. ± is one standard error.

**Status (04:41 UTC, 27 December): the same patch for the new file `five` (part 8) passes every question of its rule at the first asking.** Learners win 31 ± 13 from it after a million hands instead of 115 ± 8. **Under the council it costs about 1 bb/100 at two of the three weak tables** (-0.87 ± 0.32 and -1.03 ± 0.28), which the bar of 2 allows, but it isn't nothing. "What came out" in part 8.

**Status (10:15 UTC, 27 December): the council doesn't start from the plain file where it is open (part 9).** Without a limit the hole opens again (about 26 to 30 bb/100, 5 are allowed). With at most 8 hands against each player it is safe (at most 1.94) and costs nothing among the outside bot, but it wins back only +0.18 ± 0.08 of the 0.71 bb/100, 2.2 errors where the rule asks for 2.5. `patch-open=plain` stays off.

**Status (17:05 UTC, 27 December): the patch stays at `from=1.6` (part 10).** Half of its cost at the weak tables comes from opens to 4 and 4.5 big blinds, so `from=2` could give back about 0.35 bb/100. But whoever opens to 4.9 then wins 17 ± 3 bb/100 more. The learner's and the attacker's usual sizes don't show that; it took a new one.

**For a five-year-old:** our robot has learned answers to a few raises. If somebody raises by another amount, it takes the answer to the nearest one it knows, and that is often wrong. Can it work out a better answer while it sits there?

**The question.** The outside bot's whole lead over our best file (1.23 ± 0.10 bb/100) comes from bet sizes that ours never learned, nearly all of it before the flop (`../exam/after2/RESULTS.md`, part `where`). A search for this case is built since 2 December: `pfsearch:FILE`, `engine/crates/search/src/table_preflop.rs`. Does it close the hole, how much of it, and at what cost?

**Where this lies.** The manager asked for the branch `claude/preflop-search-1`. My session may push only to `claude/trainer-average-1`, so it is there.

## What was known before

| | Measured | Where |
| --- | --- | --- |
| The search against an attacker with many sizes (LBR6-wide-T), a lab file with 10 card groups on the older tree `six-lean` | It wins **93.6 ± 6.1 less** (302 before) | `../s1b/preflop/results/README.md`, 4 December |
| The same at the old tables of weak bots | +0.4 ± 0.3, level | the same |
| Of all decisions after a foreign size there, the search reached | 41%. The rest were in pots of three and more | the same |
| What the outside bot's foreign sizes before the flop cost a lab file | 2.03 ± 0.16: its first raises 0.73, its re-raises **1.37 ± 0.11** | `../outside_bot/WHERE.md` |

**What there is to win at full size, by others' figures of 25 December** (`../exam/after2/RESULTS.md`, `../outside_bot/FOREIGN_AT_WEAK_TABLES.md`):

- The 1.26 ± 0.07 is what our file gains when it borrows *all* of the outside bot's play before the flop. That includes the outside bot's own small opens and big re-raises, which the others then misread.
- **An answer to foreign sizes, by search or by patch, can win only the part after such a size.** Borrowing only there gains 1.19 ± 0.23 among five of the outside bot, but 0.18 ± 0.06 at the exam's strong tables, where such sizes are rare.
- At weak tables it matters which sizes one knows. Small opens: +0.18 ± 0.03. **Large opens: -1.38 ± 0.09.** Re-raises: about 0.

So it was judged once, against an attacker and at weak tables, and passed. **It never played among strangers who bet foreign sizes.** That is the gap.

**When the search starts.** Before the flop, once another seat has done something more than one big blind away from every size of our menu there, and only when two players are still in. The outside bot's usual first raise (to 2, ours is to 2.5) is half a big blind away, so it never starts the search. Its usual re-raise (about 4.3 times, ours is 3 times) always does.

## The files

| | |
| --- | --- |
| **Ours** | `mwi-1`: today's tree (`six-mwi`, the tree of our best bot), 60 card groups, 40 minutes, 29.4 million rounds. Made for the account lab, seed and tables there |
| **The stranger F** | The same tree after the flop, but before it the outside bot's usual sizes: opens to 2, re-raises to 4.3 times, a third raise to 3 times. Its own card tables (seed 1,319,001), 9 million rounds (seed 1,319,002). `lab.sh` |
| **The stranger G** | A stranger whose sizes nobody here has, before the flop and after it: opens to 3, re-raises to 3.75 times, a third raise to 2.6 times (`third` of `../next_tree/trees.txt`). Its own card tables (1,319,003), 5 million rounds (1,319,004) |

The outside bot's own file isn't on this machine, so F stands for it.

**One thing went wrong (23:47 UTC):** F was trained for 14 million rounds, and then the disk was too small for the trainer's last step, which saves its whole memory. The file was lost, and no hand had been played with it. F is trained again with the same seeds, 9 million rounds, and the strategy is written first.

## Part 1. The census: where does the loss sit?

**How.** Our file plays. An arm called **knows** plays the same file, but once somebody else has raised by a foreign size, F answers for it, before the flop only. After the flop our file plays on. So `knows` is about the best that any search before the flop could do here, because F has learned these sizes against these very players.

Every decision where the two differ is priced: both moves are played out many times on the same cards (`engine/crates/exam/src/forks.rs`). These prices add up to exactly what `knows` wins more, so they can be cut into piles without a rest (`engine/crates/exam/examples/preflop_forks.rs`):

| Cut | |
| --- | --- |
| Which raise we face | The first, the second, a third or later one |
| How far the size is from ours | More than one big blind (there the search starts), or nearer |
| How many are still in | Two (there the search can work), three, more |

Both seatings: ours alone among five of F, and one F alone among five of ours. 500,000 hands each (1,319,011 and 1,319,012), read at 00:19 UTC, `results/census-by-F.txt`.

**1a. How often (measured).** Decisions before the flop after a foreign raise, among five of F, for every 100 hands:

| | Two still in | Three or more | Together |
| --- | --- | --- | --- |
| Further than one blind from ours | **2.4** (the search starts here) | 3.5 | 5.9 |
| Nearer | 6.1 | **22.3** | 28.4 |
| Together | 8.5 | 25.8 | 34.4 |

- **The built search reaches 7% of them.** Two things stop it, and both matter: it starts only beyond one blind, and F's opens to 2 (like the outside bot's) are half a blind away; and it stops at two players.
- **With a smaller trigger it reaches 25%.** The other 75% are in pots of three or more. No setting of the built search reaches them. The patch does.

**1b. What it costs: F can't say.** What `knows` (F answers) wins more than our file, bb/100, both seatings together:

| | Two still in | Three or more |
| --- | --- | --- |
| Further than one blind | -0.07 ± 0.04 | **-0.44 ± 0.03** |
| Nearer | **+0.20 ± 0.02** | -0.02 ± 0.03 |
| **Everything** | | **-0.34 ± 0.06** |

- **F knows the sizes, and still its answers are worse than our misreading.** Only when the big blind defends against an open to 2 does it pay (+0.18 ± 0.02). After a re-raise it loses 0.50 ± 0.04.
- **I read that as F being a poor file, not as "there is no hole".** F has a third of our file's rounds, and our file plays on after the flop with hands that F chose. The outside bot is a strong file, and there the same loan pays 1.26 ± 0.07 at full size.
- **So the census needs a better yardstick:** answers learned for our own file, with far more tries for each of these few decisions. That is the patch of part 4.

**1c. The first patch loses too (300,000 hands a seating, `results/census-by-first-patch.txt`).** Both seatings together **-2.20 ± 0.09**. Pots of two: -0.20 ± 0.05 far, -0.02 ± 0.03 near. Pots of three or more: -0.64 ± 0.04 far, **-1.34 ± 0.05** near. (The page's version of 00:59 UTC, and its commit's first line, gave -2.06 ± 0.12: the second seating read before it was complete.)

- **It isn't that somebody knows our play after the flop.** Against F before the flop with our own play after it, the patch loses as much (-2.79 ± 0.36 among five).
- **It is luck in the training.** At one spot (the first seat opens to 2, we are next) I played each move out by itself, in the very world the patch was trained in: re-raising with ace-ten of two suits costs 1.80 ± 0.21 big blinds. The patch re-raises it every time. One sample of its training is off by some 40 big blinds, and that hand had about 6,000 samples there. So the answer is known to half a big blind, where a tenth is needed.
- **So a patch needs a far quieter trainer.** That is built now: all 169 hands of a seat at once, and the flop's worth from tables instead of one hand played out (part 4).

## Part 2. What a flop is worth to the search

The search before the flop needs the value of every flop start it can reach. Two ways exist:

| | |
| --- | --- |
| **Tables made beforehand** | `search leaf --start flop` makes them for every flop start in a pot of two. `flop_starts` (`engine/crates/search/examples/flop_starts.rs`) first plays hands to see which starts the search ever reads, and makes only those |
| **What it costs here (measured)** | Of 8,887 flop starts in pots of two the search asked for 372 in 200,000 hands, and 173 of them hold 99% of the questions. Tables for these 173: 2.5 million deals each, 37 minutes on this container's 4 cores (other work ran beside it), 138 MB. A start without a table counts as checked down |
| **On the spot** (`engine/crates/search/src/live.rs`) | Playing out some hundred deals for each start at the table. A solve before the flop reads up to a few dozen starts for 169 by 169 pairs of hands, so tables are the natural way here |

## Part 3. The match

**The rule, written before any of its hands was played (25 December 2026, 23:55 UTC).** All arms sit at the same tables with the same cards. Each figure is an arm minus our plain file, priced at the forks.

| Arm | |
| --- | --- |
| **search** | `pfsearch:` as it was built: more than one big blind from ours, pots of two |
| **search near** | The same, but it starts at a quarter of a big blind (`pf-trigger=0.25`), so an open to 2 starts it too |
| **patch** | Part 4 |
| **knows** | F answers. It is no candidate, but the measure: what there is to win |

| Question | Passes if |
| --- | --- |
| 1. Does it close the hole? Among F, both seatings together | Ahead by 2.5 errors, and again on fresh cards. The share is its gain divided by `knows`' |
| 2. Does it help against sizes that nobody knows? Among G, both seatings | Not behind by 2 errors. Ahead by 2.5 would be a gain of its own |
| 3. Our own copies | Nobody bets a foreign size there, so it must play exactly as the file: no fork at all |
| 4. Weak tables (formula, amateur, learned; the exam's tuning players) | Not behind by 2 errors on average over the three, nor by 3 at any. And at each: its gap less 2 errors is above -2 |
| 5. Attackers (LBR6-fcpa6 and LBR6-wide-T) | They don't win more by 2 errors |
| 6. Cost | Time a decision and memory: reported, no rule |

**What came out for the search (read 01:59 UTC, 300,000 hands a seating, seed 1,319,021, `results/match-search-by-F.txt`):**

| bb/100 more than our file | Ours among five of F | One F among ours | Together |
| --- | --- | --- | --- |
| **search** (as built) | -0.13 ± 0.08 | -0.04 ± 0.08 | **-0.08 ± 0.06** |
| **search near** | -0.13 ± 0.09 | -0.15 ± 0.10 | **-0.14 ± 0.07** |
| knows (F answers) | -0.34 ± 0.10 | -0.37 ± 0.11 | -0.35 ± 0.07 |

- **Question 1: no.** It isn't ahead, if anything a little behind. Question 3: yes, not one fork among 40,000 hands of copies.
- **It plays otherwise about once in 100 hands,** so there is little it could win. Where it starts, it changes 4 answers in 10.
- **Its cost:** solved spots are kept, and with them the thinking was 0.03 to 0.04 milliseconds a hand on average. The tables cost 37 minutes and 138 MB.
- **The rest of its match (weak tables, fresh cards, G, attackers) isn't played:** it stops at question 1, and the machine goes to the real file's patch (part 5). By the manager's word of 00:46 the search is an arm that explains.

**What this rule doesn't cover:** each file is trained once, so the luck of a training isn't in the errors. And the lab's file is weaker than our best bot. A yes here means: worth trying on `big-tree`, never an adoption.

## Part 4. A patch instead of thinking

**The idea (the manager's).** Train answers to the foreign sizes once, before the flop alone, and leave every old answer as it is. After the flop our file plays on as always, reading the line as the nearest one it knows.

**Built, not only planned** (`engine/crates/search/src/patch.rs`, `engine/crates/search/examples/patch_make.rs`; by name `patched:FILE|PATCH`), because it turned out small: only the betting before the flop has to be learned, for 169 starting hands, and a flop is played out by the finished file. That is quick.

| Question | How it is answered here |
| --- | --- |
| **Whose hands bet the foreign size?** | A foreign player learns that for itself: six seats, some of ours (frozen until a foreign raise) and some foreign ones, who learn everything before the flop with their own sizes. The other way, "with the hands our file would raise", is built too (`--ranges ours`) |
| **How many players?** | Any number. The search stops at two |
| **Who else sits there?** | Half of the hands: one of ours among five foreign ones. Half: one foreign one among five of ours |
| **What of a size that the patch doesn't know either?** | The nearest size answers, of ours and the patch's together. So a small miss stays a small miss |
| **A line that was hardly ever tried** | It isn't in the patch, and the file answers |

**The trainer, second version (26 December, 00:57 UTC).** The first one dealt one hand to the seat that learns and played every flop out once. It gave noise (1c). Now:

| | First | Second |
| --- | --- | --- |
| Hands a round | 1 | All 169 kinds at once |
| A flop with two players | Played out once | Read from tables: hand against hand, the file playing on for both. The same tables as the search's |
| A flop with more | Played out once | What such flops were worth so far, for this seat and hand, over all lines that the file takes for the same flop. Each is played out once more to learn from it |

**Two tries on the way, neither counted (practice seeds).** At one spot (the first seat opens to 2, we are next) `patch_spot` plays every differing move out against F:

| Trained | Wins at that spot, big blinds each time | Everything, both seatings |
| --- | --- | --- |
| 6 minutes, no tables, each line's flops by themselves | -0.080 ± 0.013 | -3.2 ± 0.3 (100,000 hands) |
| 5 minutes, no tables, flops that the file takes for the same one together, small samples held back | -0.034 ± 0.013 | not played |

The first one's mistake was again luck: 241,000 kinds of flop with about 112 hands each, and a learner that picks the best of many shaky figures picks the lucky ones. It called too much, and each added call cost 0.9 big blinds.

**What could go wrong with a patch, and what would show it:**

| Danger | Why | What shows it |
| --- | --- | --- |
| **It expects the wrong hands behind a size** | It learned from a raiser who picks its hands well for that size. A careless player who always raises to 2 holds other hands, and some answers that are right against the first are wrong against the second | The weak tables, and G |
| **Large opens** | At weak tables, knowing them cost 1.38 ± 0.09 | They stay out: the file goes on answering as if they were its own open |
| **Hands that the file never brings to the flop** | The patch calls with hands that the file would have folded. After the flop the file has hardly practised with these, and it takes the others for having other hands than they have | The training counts this in, because the file itself plays the flops there. An attacker could find more: LBR6-wide-T |
| **Picking a size between two known ones** | An attacker can choose the size that is misread most. That was so before. The patch makes the gaps smaller, not zero | LBR6-wide-T |
| **Luck of one training** | One patch, one seed. Its luck is not in any error here | Before anything is adopted: a second patch from another seed at the same tables |
| **Other stacks** | It knows 100 big blinds only, like the file | Nothing here. Not to be used elsewhere |

## Part 5. The real file

**What changes, written before any counted hand with it (26 December 2026, 01:49 UTC).** The manager's word of 00:46: the census makes the patch the candidate, the search stays as an arm that explains, and the file is now our real best one, `big-tree` in its small form (sha256 `05a2ae68...`, 0.99 GB, not one number changed), with the 200 card groups it was trained on. The rule of part 3 stays as it is, but for this:

| | Part 3, the lab | Now |
| --- | --- | --- |
| The file, and the plain player | `mwi-1` | **`big-tree`** |
| The candidate | The search and the patch | **The patch alone.** The search is read among F with the lab file, to explain |
| The sizes it knows | | An open to 2 (one more for each limper), a re-raise to 4.3 times, a third raise to 3 times: the outside bot's usual ones are 2, about 4.4 times and about 3.2 times (`../outside_bot/WHERE.md`: 67%, 89% and 94% of its raises there). **Large opens stay out** |
| What there is to win | What `knows` wins among F | What the outside bot's own answers win: +1.26 ± 0.07 for all of its play before the flop, +1.19 ± 0.23 among five of it for the part after a foreign size |
| The judge for question 1 | F | **The outside bot's file,** five of it and one of it, both seatings together (`judge.sh`). It is fetched to this machine from its public page; it never goes into the repository, and neither does the patch. F first, as a check: not behind by 2 errors |
| Luck of one training (03:04 UTC, before any counted hand) | Not in the errors | **A second patch from another seed (1,319,008), as many rounds,** at the same tables of the outside bot |
| Its seeds | | The flop's worth 1,319,009, the patch 1,319,010; the tables' seeds as before, for `big-tree` has played none of them |

**How long it trains** is read on practice cards only (1,319,031 to 1,319,040): the patch is saved on the way, and it is long enough when twice the time brings nothing that the instrument sees.

**The first try, on practice cards (none of it counts), 300,000 hands among five of F and as many with one F among ours:**

| bb/100 more than the plain file | 6 minutes | 24 minutes |
| --- | --- | --- |
| Everything, both seatings | +0.05 ± 0.08 | **+0.33 ± 0.08** |
| Facing the first raise | +0.38 ± 0.05 | +0.54 ± 0.05 |
| Facing a re-raise | -0.38 ± 0.07 | **-0.28 ± 0.07** |
| Facing a third raise or later | +0.06 ± 0.02 | +0.07 ± 0.02 |

- **24 minutes beat 6 by 0.28 ± 0.11.** So 6 are too short.
- **It loses after a re-raise.** To see whether F or our trainer is to blame, the patch then played among the very players it was trained with (24 minutes, 300,000 hands a seating). A good trainer never loses there. After a re-raise it didn't (+0.06 ± 0.06), but facing a first raise with four or more still in it lost 0.18 ± 0.03.

**Two weak spots, both mended (02:50 UTC):**

| Weak spot | Now |
| --- | --- |
| **Flops with three or more players.** The hand that was dealt was played out once, and what the other 168 hands are worth there was guessed from flops of the same kind | The file's play is walked with all 169 hands at once, on the same board, against the same drawn moves of the others. A test holds it against hands dealt one at a time. The luck in one deal is 5.6 times less |
| **How deep the pot is.** After a re-raise to 4.3 times a pot of two is bigger than the one the file takes it for, and less is left behind (4.0 pots instead of 6.0). The tables counted with 6.0 | Every start has its real depth: 600 starts, 97% of what the training asks for |

**The second try, 48 minutes, on the same practice cards (read 03:57 UTC):**

| bb/100 more than the plain file, among F, both seatings | |
| --- | --- |
| The first try, 24 minutes | +0.33 ± 0.08 |
| The second: 12, 24 and 48 minutes | -0.04 ± 0.08, -0.08 ± 0.08, **+0.06 ± 0.08** |
| Among its own players, five of them (48 minutes) | **+0.66 ± 0.13** (the first try among its own: +0.24 ± 0.13) |

- **How long: 48 minutes (395 million rounds) are enough.** Twice the time brought 0.13 ± 0.10, which the instrument doesn't see as a gain.
- **The mended trainer does what it should among its own players, but wins 0.27 ± 0.11 less against F.** Where the two differ at the first raise, they are level in the second one's world (-0.003 ± 0.005 and -0.002 ± 0.005 big blinds each time): close hands, such as calling with small pairs. F is weak after the flop, so looser calls pay there.
- **Which of the two goes to the judge, written before looking (04:02 UTC):** both play among the outside bot on practice cards (1,319,039, 300,000 hands a seating). The better one goes; if they are less than one error apart, the second. The judge's cards are fresh, so this choice can't help it there.
- **Read 04:09 UTC:** the first try +0.04 ± 0.08, the second **+0.21 ± 0.08**, 0.17 ± 0.11 apart. So the second goes, with 48 minutes.

### The judge, question 1: yes, but only a fifth of the hole (read once, 04:16 UTC)

600,000 hands each time (300,000 a seating), priced at the forks, bb/100 more than the plain `big-tree`:

| Among the outside bot | Five of it | One of it | **Together** | Errors ahead (the bar: 2.5) |
| --- | --- | --- | --- | --- |
| First cards (1,319,029) | +0.58 ± 0.12 | -0.14 ± 0.12 | **+0.22 ± 0.08** | 2.7 |
| Fresh cards (1,319,030) | +0.44 ± 0.11 | +0.09 ± 0.12 | **+0.27 ± 0.08** | 3.2 |
| All 1.2 million hands | +0.51 ± 0.08 | -0.03 ± 0.09 | **+0.24 ± 0.06** | |

- **It passes the rule, both times.** The first time by little.
- **It gets a fifth of what there is to win** (0.24 of 1.26). Among five of the outside bot two fifths (0.51 of 1.19 ± 0.23), with one of it at the table nothing.

**Where the gain sits (all 1.2 million hands):**

| Facing a foreign raise | Decisions, per 100 hands, ours among five | Gain, both seatings together |
| --- | --- | --- |
| **Pots of two, further than one blind from ours** | 3.2 | **+0.42 ± 0.04** |
| Pots of two, nearer | 7.2 | -0.05 ± 0.02 |
| Three or more, further than one blind | 4.3 | -0.01 ± 0.03 |
| Three or more, nearer | 25.6 | **-0.12 ± 0.03** |

| By the raise | Gain, both seatings together |
| --- | --- |
| The first (its opens to 2) | **-0.16 ± 0.03** |
| The second (its re-raises to about 4.4 times) | +0.22 ± 0.04 |
| The third or later | +0.17 ± 0.02 |

- **Three quarters of the decisions are in pots of three or more, but none of the gain is.** All of it comes from pots of two after a big re-raise. That is exactly where the search before the flop would start. In the lab it gained nothing there, among F.
- **Its new answers to small opens lose a little.** Our file reads an open to 2 as its own 2.5, and that is good enough. This is seen after the fact, so it needs cards of its own before anyone builds on it.


**How it is made** (measured on this container's 4 cores):

| Step | Program | Time | Result |
| --- | --- | --- | --- |
| 1. Which flops with two players the training reads, and how deep | `patch_make --missing` | 1.5 minutes | 600 starts hold 97% of the questions |
| 2. What these are worth, all 169 x 169 pairs of hands at once on each of 600 boards, corrected by the exact chances all in | `flop_starts shares` (`engine/crates/search/src/shares.rs`) | 5 minutes | 69 MB |
| 3. The patch | `patch_make` | 48 minutes, 135,000 rounds a second, 169 hands a round | Read below |

Step 2 is new. The search's own tables deal one pair of hands and one board at a time: for these 400 flops that would have taken more than an hour. On 40 flops the two agree: 0.0005 of a pot apart on average.

## Part 6. The patch cut down

**What it is.** Part 5's table says where the patch's gain sits: in pots of two, when somebody else's bet is further than one big blind from every size of ours. There it won 0.42 ± 0.04, and it lost 0.18 elsewhere. So the **cut patch** is the same learned answers, used only there. The file answers everything else, small opens and all pots of three and more. Its name is `patched:FILE|PATCH?only=two-far`; nothing is trained anew. In practice it answers big re-raises and what comes after them, about 3 decisions in 100 hands.

**That was seen after the fact, on the judge's own cards.** So the cut patch gets fresh ones.

**Its rule, written before any of its hands was played (26 December 2026, 04:27 UTC; the manager's word of 04:20):**

| Question | Passes if | Seeds |
| --- | --- | --- |
| 1. Among the outside bot, both seatings together, 600,000 hands | Ahead of the plain file by 2.5 errors, **and again on fresh cards** | 1,319,013, then 1,319,014 |
| Check: among F | Not behind by 2 errors | 1,319,021 |
| 2. Among G, both seatings, 600,000 hands twice | Not behind by 2 errors | 1,319,025 and 1,319,026 |
| 3. Among copies | No fork at all | 1,319,023 |
| 4. Weak tables (formula, amateur, learned), 300,000 hands each | Not behind by 2 errors on average, nor by 3 at any. And at each: its gap less 2 errors is above -2 | 1,319,024 |
| 5. LBR6-fcpa6 (20,000 deals) and LBR6-wide-T (22,000) | They don't win more by 2 errors than from the plain file | 1,319,027 and 1,319,028 |
| 6. Cost | Reported | |

- **The full patch sits beside it at every table,** on the same cards. Its question 1 is read (part 5) and isn't asked again; here it only explains.
- **If both pass everything, the cut one goes on,** because it changes less.
- **What was seen before this was written:** the full patch's totals at the weak tables, among copies and with ours among five of F (its queue was stopped at 04:21 for the cut patch's sake). At the weak kinds it was **0.10 ± 0.03 behind on average, three errors, so the full patch fails question 4.** Nobody looked where that loss sits. The cut patch plays on the same cards there.
- **The luck of one training.** A second patch from another seed (1,319,008), as many rounds, sits at the same tables of the outside bot in both forms. The luck counts as small if the two cut patches are less than 0.14 apart (a third of 0.42) or within 2 errors of each other; both figures are given.

### The cut patch's judge, question 1: yes, clearly (read once, 04:42 UTC)

600,000 hands each time, priced at the forks, bb/100 more than the plain `big-tree`:

| Among the outside bot | Five of it | One of it | **Together** | Errors ahead (the bar: 2.5) | The full patch beside it |
| --- | --- | --- | --- | --- | --- |
| First cards (1,319,013) | +0.27 ± 0.09 | +0.26 ± 0.08 | **+0.27 ± 0.06** | 4.6 | +0.21 ± 0.08 |
| Fresh cards (1,319,014) | +0.31 ± 0.08 | +0.30 ± 0.08 | **+0.31 ± 0.06** | 5.4 | +0.16 ± 0.09 |
| All 1.2 million hands | +0.29 ± 0.06 | +0.28 ± 0.06 | **+0.29 ± 0.04** | | +0.19 ± 0.06 |

- **It wins in both seatings,** where the full patch won in one of them only.
- **It is 0.29, not the 0.42 seen before.** The first figure was the best place of a table that had already been looked at, so it was partly luck. That is why it got cards of its own.
- **It changes one answer in 100 hands** (the full patch 7), and it is asked in 3.
- **The full patch loses outside this place again,** 0.15 on these cards, mostly at small opens with three or more still in.

### Questions 3 and 4 and the check: no (read 05:08 UTC)

The same cards for both patches, bb/100 more than the plain `big-tree`:

| Table | Hands | The cut patch | The full patch |
| --- | --- | --- | --- |
| Weak, formula | 300,000 | +0.08 ± 0.02 | -0.02 ± 0.04 |
| Weak, amateur | 300,000 | -0.00 ± 0.02 | -0.04 ± 0.03 |
| Weak, learned | 300,000 | **-0.22 ± 0.06** | -0.23 ± 0.08 |
| **The weak kinds, on average** | 900,000 | **-0.05 ± 0.02** | **-0.10 ± 0.03** |
| **Among F, both seatings** | 600,000 | **-0.14 ± 0.06** | **-0.28 ± 0.08** |
| Among G, five of it | 300,000 | -0.13 ± 0.07 | -0.21 ± 0.09 |
| Among copies | 40,000 | no fork | no fork |

- **The cut patch fails question 4:** 3.7 errors behind at `learned` (3 are allowed), 2.3 on average (2 are allowed). It fails the check among F too (2.5 errors, 2 allowed). The losses are small, but the rule was written before.
- **Where it loses is where it wins at the outside bot's tables: the answer to a big re-raise.** At `learned` that is -0.34 ± 0.05, at the third raise +0.12 ± 0.03. What the right answer is depends on who re-raises, and with what. The patch learned it against players who re-raise as well as they can. The outside bot does that, F, G and the learned weak players don't.
- **So the 0.29 is mostly knowledge of one kind of player,** not a hole that a better file would have closed everywhere.
- **Stopped at 05:09, because nothing could change the answer any more:** the second half of question 2 (one of G among ours, and G's fresh cards), question 5 (the attackers) and the second patch from another seed. If the council ever chooses between answers to big re-raises, these patches can be made again from their seeds.

### Under the thinker and the council (point 5)

| Name | Before | Now |
| --- | --- | --- |
| `over:...@patched:FILE\|PATCH` | It opened, but as if the file were a stranger's: another menu of bets (`six-lean`) and a coarser way to read odd sizes | **Works.** It takes the file's own menu. It reads moves, the others' and its own, by the patched answers where the patch answers, and as the file elsewhere |
| `council:FILE?patch=PATCH&...` | Refused | **Works.** The council stands on the patched file: it plays it when it has nothing to say, and it reads the others as copies of it |
| `both:COUNCIL\|SEARCHER` | It took the searcher, but could not give the council the patch, and its check that both stand on one file was skipped | **Works.** The check asks for the same file, reading and patch |

- **Tests:** `engine/crates/search/tests/patched.rs` (three: how moves are read; the river is solved against the hands that the patched answers leave, and a patch that says what the file says changes nothing; the council stands on it), `tests/council_name.rs` (by name), and `tests/both.rs` (one file, one reading and one patch for both halves).
- **Tried with the real file:** `both:council:...|over:streets=river...@patched:...` opened and played 60 hands. It played the same hands as the searcher alone, as it should while the council has seen nobody pay.
- **Leaf values worked out on the spot** (`live`) come from the file under the patch: the patch changes nothing after the flop.

## Part 7. The big-raise patch

**Why.** `../adapting/README.md` (26 December): somebody who never sees our file and only learns by playing against five of it wins **247 ± 19** bb/100 after 100,000 hands, **488 ± 9** after a million and 568 ± 10 after ten million, if they may bet any size. With our sizes they lose. They raise to 6 blinds in 48 of 100 hands, and to 5 to 8 times a raise that stands. Our file answers 6 as if it were 2.5. A patch can learn those answers. About half of what the learner wins is made after the flop (practice there: 298 ± 19 are left when their raises are cut to 3 blinds and 3 times). That half is not for this patch.

**What it is.** The same trainer, other sizes, one new name:

| | The first patch | The big-raise patch |
| --- | --- | --- |
| First raises of the others | 2 | **4, 6 or 9** blinds (one more a limper) |
| Re-raises | 4.3 times | **4.5 or 7 times** |
| Third raises | 3 times | **4.5 times** |
| Always | all in | all in |
| When it answers | after any foreign size, or `only=two-far` | Only once somebody else has raised to so many times our largest size there. **`from=1.6`:** 4 blinds as a first raise, 4.8 times as a re-raise, 3.6 times as a third raise. **`from=1.3`:** 3.25 blinds, 3.9 times, 2.9 times. The file answers everything else |
| Hands with one stranger among five of ours, in training | half | two thirds, because a learner sits alone |

- **Each practice hand has one size for the first raise, one for the second and one for the third,** the same for all strangers in it, and all of them are practised. So the patch holds six worlds where the first had one.
- **`from` is a word of the name,** not of the training: one patch, any line. `../adapting` found (05:07 UTC) that it hurts from the first size on: with raises cut to 3.5 blinds and 3.5 times the learner still wins 348 of its 590. So **both names are tried, 1.6 and 1.3, both written here before any hand.**
- **Changed at 05:24 UTC, before the training began:** the re-raises were 6 and 9 times. The learner's own are about 5 and 6 times, and 1.3 needs a size near 4. Between the sizes 4, 6, 9 and between 4.5 and 7 each raise is at most a quarter from the nearest one.
- **How it is made:** `big.sh`, one command, the same on any machine: which flops such pots begin with and how deep (5 minutes of practice), what 1,500 of them are worth (about 13 minutes, estimated from 5 for 600; they hold 99% of the questions), then 150 minutes of training. Six worlds instead of one, but most pots end sooner, so 150 minutes against the first patch's 48 is a guess. It is long enough if the patch of 96 minutes does as well.
- **A second training from another seed** (1,319,017) on a second machine, so that the luck of one training is known at the first reading.

**The rule, written before any of its hands was played (26 December 2026, 05:09 UTC; the manager's words of 04:25 and 04:46).** The candidates are two names of the first training, `patched:FILE|big-1319016.patch?from=1.6` and `...?from=1.3`. Each is read by the whole rule. If both pass, 1.3 goes on only if learners with a million hands win less from it than from 1.6 by 2.5 errors; if not, 1.6, which changes less.

| Question | Passes if | Seeds |
| --- | --- | --- |
| 1. Learners who start with nothing, against five of the **patched** file (`learn.sh`; the recipe of `../adapting`): many sizes everywhere, 100,000 hands (8 trainings) and a million (4) | They win less than from the plain file by 2.5 errors, at both budgets. Said beside it: what share of 247 and 488 is gone | The adapting block's own: trainings from 1,319,241, judged on 1,319,249 |
| The same with many sizes **only before the flop**, a million hands (2) | Reported beside step K there: **389 ± 12** from the plain file. That is what this patch is up against. The other half (257 ± 4 with many sizes only after the flop) isn't its to win | The same |
| 2. LBR6-wide-T, 22,000 deals (338 from the plain file) | It doesn't win more by 2 errors | 1,319,028 |
| 3. Weak tables (formula, amateur, learned), 300,000 hands each, the file alone and, if it can be done in time, under the council | At no kind is its gap less 2 errors under -2 | 1,319,024 |
| 4. Among the outside bot, both seatings, 600,000 hands | Not behind by 2 errors | 1,319,019, then 1,319,020 |
| 5. Among copies | No fork at all | 1,319,023 |

- **An error of question 1** is, for each side, the larger of the one between trainings and the one by deal, as on that page; of the difference, the two together.
- **A learner that is good against the plain file proves nothing here,** so every learner is trained anew against the patched one.
- **If it is good against the learner and costs at the weak tables,** both figures are given, and the manager decides on the form (the council may choose there).
- **What was seen before this was written:** the first patch's figures (parts 5 and 6). It lost at `learned` in its answers to big re-raises. The same can happen here: question 3 is where it would show.

**Added at 07:39 UTC, before the training was over and before any counted hand** (the manager's words of 07:29). Nothing above changes, and nothing below decides by itself whether the patch passes:

| Question | How | Beside it |
| --- | --- | --- |
| 6. **Four easy habits** (`habits.sh`). One player sits among five of the patched file and plays as the plain file, but for a habit: he re-raises to 5 times the bet instead of 3; he opens to 6 blinds; both; or both, and he bets one blind instead of every check and makes the least raise instead of every fold. What does he win more than the plain file would in his seat? Against `from=1.6` and `from=1.3`, each alone and with the reading rule `tiny-check`. 60 tables of 500 hands, seed 1,319,018 | The hole finder's forks (`claude/exam-thinker-review-1`, `../exam/thinker/holes/`) with this branch's patch reader in them | From five of the plain file (theirs, 100 tables, other cards): **+2.93 ± 0.07**, -2.9, and **+43.5 ± 1.4** for all of it |
| 7. **The patch and `tiny-check` together,** a learner with many sizes everywhere, a million hands, 2 trainings each (`learn.sh`, `STEPS=two READ=never-all-in+near-all-in+tiny-check`) | As question 1 | The plain file 488 ± 9; the patch alone (question 1); `tiny-check` alone (`../adapting/README.md`) |

- **The order:** weak tables, copies and the outside bot first, then the habits, then the learners, then LBR6-wide-T.
- **Practice so far, never counted.** The half-trained patch (24, 48 and 96 minutes, both names, 12 learners of 100,000 hands): they win +106 ± 13 instead of +247 ± 19. The instrument of question 6, 8 tables of the plain file: +2.94 ± 0.14 for re-raises to 5 times, as its author found.

**What it may cost, and what would show it:**

| Choice | What it may cost | What shows it |
| --- | --- | --- |
| Strangers have one size a raise in each practice hand | Our answer to 6 may lean on what a player holds who has only 6 | Question 1: the learner chooses freely |
| Nothing is answered below the line | A learner may move to raises just under it | Question 1: the learner's sizes hold 3.5 blinds, which 1.3 answers and 1.6 doesn't |
| After the flop our file plays on, as if the pot had been made by its own sizes | The half after the flop stays open | The learner with many sizes only before the flop, beside the one with many everywhere |
| 150 minutes for six worlds | Noise in rare lines | The second training |

**The patch file made again from the bot's file** (it is a piece of our bot, so it lies in no repository). One command, about three hours on a 4-core machine: 5 minutes, then 17, then 150 (measured here).

```text
cargo build --release -p search --example patch_make --example flop_starts     # in engine/
OURS=.../strategy.bps TABLES=.../k200 X=engine/target/release/examples OUT=some/folder SEED=1319016 bash docs/research/runs/preflop_search/big.sh
```

- It leaves `some/folder/big-1319016.patch`, about 15 MB. `OURS` is `big-tree-small`, sha256 05a2ae68..., and `TABLES` are its 200 card groups.
- **It is never the same file bit for bit.** The training runs for a time, not for a number of rounds, and on several threads. So a file made again is another training of the same recipe, with another sha256, and all that is measured below is measured on 22933d05... **The surest way is to copy that one file.** A file made again should first pass questions 3 and 1 (100,000 hands), about 45 minutes (estimated).
- On another machine give it the same rounds, not the same minutes: `ROUNDS=1221288141 MINUTES=600` stops after as many as here.

### Part 7: what came out

Every row of what follows is in `results/big.tar.xz` (the learners' own files and the patch stay on the machine).

**The first training** (1,319,016, 150 minutes, 1,221 million rounds, 7,830 lines, 15 MB) was over at 08:16 UTC, 26 December. The patch file has 14,931,946 bytes and the sha256 `22933d05c84d43b05dc46999e1b02b3f5c3b882da717163e674111d3388295ed`. All figures are measured, bb/100, and read once.

**Questions 3 and 5, read at 08:28 UTC. `from=1.3` is out, `from=1.6` costs nothing at a weak table:**

| 300,000 hands each, the file alone | `from=1.6` | `from=1.3` |
| --- | --- | --- |
| formula | -0.02 ± 0.01 | **-3.29 ± 0.07** |
| amateur | +0.07 ± 0.05 | -0.16 ± 0.07 |
| learned | +0.25 ± 0.10 | -1.15 ± 0.12 |
| The three together | **+0.10 ± 0.04** | -1.53 ± 0.05 |
| Among copies (40,000 hands) | no fork | no fork |

- **Where 1.3 loses (measured): in the answers to a first raise of 3.25 to 4 blinds,** -3.25 of the -3.29 at formula. Why is a guess: these players raise to such sizes with many more hands than the practice partners do, so folding more is wrong against them.
- **Where 1.6 wins:** at learned in the answers to re-raises (+0.38) and third raises (+0.17); its answers to first raises cost 0.29 there. The first patch had lost at learned in its answers to big re-raises.
- By the rule 1.3 can't go on any more. Its other questions are still played, last, only to be known.

**Question 4, read at 08:47 UTC: `from=1.6` passes, and it is a small gain among strangers.** Among the outside bot, 300,000 hands a cell:

| | `from=1.6` | `from=1.3` (out) |
| --- | --- | --- |
| First cards, both seatings | +0.14 ± 0.04 | +0.35 ± 0.06 |
| Fresh cards, both seatings | +0.09 ± 0.04 | +0.17 ± 0.06 |
| All of them | **+0.11 ± 0.03** | +0.26 ± 0.04 |

**Question 6, read at 09:02 UTC: with the patch and `tiny-check` together the four easy habits win nothing any more.** One player among five of ours plays as our file but for the habit; what he wins more than our file would in his seat, bb/100, 30,000 hands (60 tables, the same in both columns):

| The habit | Five of the plain file * | With `tiny-check` alone * | With the patch, `from=1.6` | With the patch and `tiny-check` |
| --- | --- | --- | --- | --- |
| Re-raises to 5 times instead of 3 | +2.93 ± 0.07 | the same | +1.25 ± 0.07 | +1.25 ± 0.07 |
| Opens to 6 blinds instead of 2.5 | -2.89 ± 0.08 | the same | **-4.15 ± 0.12** | -4.15 ± 0.12 |
| Both | -0.97 ± 0.10 | the same | -3.96 ± 0.13 | -3.96 ± 0.13 |
| Both, one blind instead of every check, and the least raise instead of every fold | **+43.5 ± 1.4** | +12.9 ± 1.5 | +21.7 ± 1.3 | **-1.3 ± 1.4** |

\* The hole finder's rows, on other cards (`claude/exam-thinker-review-1`, 3f693b5e7).

- **Each of the two is needed.** With the patch alone, what is left is all won after the flop (+25.6), before it he loses 4.0. With `tiny-check` alone he keeps 12.9.
- **Re-raises to 5 times still pay a little** (+1.25 of +2.93 are left).
- **What this doesn't say:** these are four fixed habits. A learner who may choose freely can find others (questions 1 and 7).
- The rows with `from=1.3` are played last, as it is out.

**Question 1, read at 09:17 UTC: `from=1.6` passes at both budgets, and most of the hole is still open.** Learners who start with nothing, many sizes everywhere, against five of the patched file; what they win, bb/100, played as they were learned (sample):

| | From the plain file | From the patched file | Less by | Gone |
| --- | --- | --- | --- | --- |
| 100,000 hands (8 trainings) | 247 ± 19 | **110 ± 13** | 137 ± 23, 5.9 errors | 55% |
| 1,000,000 hands (4 trainings) | 488 ± 9 | **339 ± 6** | 149 ± 10, 14.6 errors | 31% |

- If they always make their likeliest move: 312 → 176 and 524 → 370.
- **What is left is mostly not the patch's to win:** a learner with many sizes only after the flop takes 257 ± 4 from the plain file, and there our file plays on as before.
- **Changed at 09:17 UTC, before any hand of it was read:** question 7 is played with the reading rule `tiny-first` instead of `tiny-check`, because that is the form now proposed (`claude/people-kind-1`, 2bbcfe5c3; the manager's words of 09:16). The order is now: this learner, LBR6-wide-T, the weak tables under the council, then many sizes only before the flop, and last the rest of 1.3.

**Question 7, read at 09:28 UTC: with the patch and `tiny-first` together a new learner finds next to nothing.** Many sizes everywhere, a million hands, against five of the file with both, bb/100:

| Five of | The learner wins |
| --- | --- |
| The plain file | 488 ± 9 |
| The file with `tiny-first` alone (`../adapting/README.md`) | 372 ± 12 |
| The file with the patch alone | 339 ± 6 |
| **The file with both** | **+11 ± 11** (two trainings: +22 and 0) |
| For comparison: a learner who only has our own sizes, the plain file | -19 ± 1 |

- **98% of the hole is gone.** The two holes were alternatives for the learner: with only one of them closed it lives from the other.
- If it always makes its likeliest move it wins 56 ± 9 (524 from the plain file).
- **Checked that the learner wasn't broken:** as many updates as ever, no illegal move. And two learners who had learned to win 340 from the file with the patch alone lose 74 ± 10 and 85 ± 9 against both (20,000 deals each).
- **What this doesn't say.** A million hands and two trainings are what a new learner finds, not the most that there is. A learner with ten million hands won 568 instead of 488 from the plain file, so ten million against both is the next honest question. Bets of the learner's grid only; the hole finder's perfect opponent asks the sharper question.

**Question 2, read at 10:26 UTC: `from=1.6` passes, and the attacker loses 43% of what he won.** LBR6-wide-T, a player who knows our file and works out his best raise on the spot, 22,000 deals (132,000 hands), the same deals for both, bb/100 (`read.py attack`):

| From five of | He wins |
| --- | --- |
| The plain file | 311.2 ± 4.4 |
| The file with the patch | **176.7 ± 4.6** |
| Less, deal by deal | **134.5 ± 4.6** (29 errors) |

- **He changes his raises.** Against the plain file he mostly opens to 2 blinds and makes the least re-raise (62,481 and 69,837 times). Against the patched one he opens to 5 (67,317 times) and re-raises by twice the pot (40,464). Pots end before the flop more often (100,199 hands of 132,000 instead of 56,759), and what he wins after it falls from 180 to 63.
- He isn't a learner. He takes everybody's answers one street ahead, so this is the least that such a player wins, not the most.
- The rule above names 338 for the plain file, the figure that was given with the question. On these deals it is 311, and the comparison is made on these deals alone.

**Question 3 under the council, read at 10:51 UTC: two kinds pass, `amateur` misses the bar.** Today's council on the plain file and on the patched one, the same tables of 300 hands, eight minutes a kind, bb/100 (`council.sh`, `read.py council`):

| | Hands | The council on the plain file wins more than the file | With `from=1.6` more still | Less 2 errors (the bar is -2) |
| --- | --- | --- | --- | --- |
| formula | 11,700 | +15.7 ± 1.6 | -0.09 ± 0.09 | -0.28 |
| amateur | 10,800 | +13.9 ± 1.6 | -1.02 ± 0.64 | **-2.29: no** |
| learned | 11,100 | +10.6 ± 0.8 | +0.47 ± 0.71 | -0.94 |
| The three together | 33,600 | +13.4 ± 0.8 | -0.21 ± 0.32 | -0.85 |

- **By the words of the rule that is a no at `amateur`.** It isn't shown that the patch costs anything there (1.6 errors), and it isn't shown that it costs less than 2.
- **Looked at afterwards, so it proves nothing:** before the flop, where the patch plays, the difference at `amateur` is +0.00 ± 0.17. The loss sits on the river (-0.82 ± 0.45), and one table of the 36 holds 16.9 of it. With the file alone the patch wins 0.07 ± 0.05 there, from 300,000 hands.
- **Asked once more, written at 10:52 UTC before a hand of it is played:** `amateur` alone, 160 fresh tables (numbers 100 to 259, 48,000 hands, the same seed 1,319,024, `FIRST=100 COUNT=160 MINUTES=600 PAIRS=100 KINDS=amateur FROM=1.6`), the same bar, read once when all of them are played. The error should then be about 0.3 (estimated). Only the fresh tables count for the second reading, and both readings stay on this page. A second question after a no is a second chance, so whether it counts was the manager's to say: **it does** (10:55 UTC, before a hand of it was played). If it passes, the patch has passed; if it misses, the patch stays out of the council, and the river there is looked at. It was started at 12:36 UTC, after this machine's share of the exam of the thinking bot. A table takes about 0.2 minutes on 4 cores (measured on the first 82). Several machines could share it: `FIRST=` and `COUNT=` name the tables of a share, everything else stays the same.

**The second question at `amateur` under the council, read once at 13:10 UTC: it passes.** 160 fresh tables, 48,000 hands, on the first reading's program and patch file, bb/100:

| | Hands | With `from=1.6` more than the council on the plain file | Less 2 errors (the bar is -2) |
| --- | --- | --- | --- |
| First reading | 10,800 | -1.02 ± 0.64 | -2.29: no |
| **Second reading, the one that counts** | 48,000 | **-0.51 ± 0.56** | **-1.64: yes** |

- **By the rule the patch has passed.** It was a second chance after a no, written down before its first hand.
- **It isn't shown to be free under the council.** Both readings are below zero. Together, which isn't the rule, they give -0.60 ± 0.48. What is shown is that it costs less than 2 at `amateur`.
- **The error is larger than I had estimated** (0.56, not 0.3): two tables of the 160 read -52.5 and +54.7.
- By street, looked at afterwards: +0.05 ± 0.09 before the flop, -0.27 ± 0.16 on the flop, -0.03 ± 0.14 on the turn, -0.26 ± 0.44 on the river. The loss on the river in the first reading (-0.82 ± 0.45) didn't come back at that size.
- The council itself wins 14.9 ± 1.0 more than the file at these tables, on the plain file.

**A look beside the bars, read at 13:44 UTC: the patch and `tiny-first` together, under the council.** The best bot of today reads with `tiny-first`, and the two readings above were played without it. So all three kinds once more, on fresh tables (from number 300, seed 1,319,024, 8 minutes a kind), with that reading on both sides. It decides nothing. bb/100:

| Kind | Hands | The council more than the file | With `from=1.6` more than the council without it | Less 2 errors |
| --- | --- | --- | --- | --- |
| `formula` | 11,400 | +15.4 ± 1.5 | -0.13 ± 0.24 | -0.61 |
| `amateur` | 11,700 | +18.5 ± 3.0 | -0.06 ± 0.57 | -1.19 |
| `learned` | 14,400 | +11.1 ± 0.8 | -0.62 ± 0.47 | -1.55 |
| The three | 37,500 | +15.0 ± 1.1 | -0.27 ± 0.26 | -0.78 |

- **The two mends go together:** no kind reaches down to -2, and the council wins as much as it did without them.
- Every reading under the council but one lies a little below zero, none of them by 2 errors. So a cost of a few tenths under the council is likely, a cost of 2 is not.

**The last row of question 1, read at 13:17 UTC: the half before the flop is closed.** Learners with many sizes only before the flop, a million hands, 2 trainings, against five of the patched file (`from=1.6`, the file alone, without `tiny-first`), bb/100:

| How they play | From the plain file | From the patched file | Less by |
| --- | --- | --- | --- |
| As learned (sample) | 389 ± 12 * | **+20 ± 7** (+21, +19) | 369 ± 14, 95% gone |
| Always the likeliest move | | +60 ± 7 (+67, +53) | |

\* Step K of `../adapting/README.md`, on the same judging deals.

- **This is the half that the patch was made for.** What a learner still wins from the file with the patch alone (339) comes with foreign sizes after the flop, and those are what `tiny-first` is for (question 7: +11 ± 11 with both).
- A learner who only has our own sizes loses 19 ± 1, so about 40 are still there for foreign sizes before the flop.

**The patch and the bots that think (26 December, 18:56 UTC): the two together do what each does alone.** The exam's bots `C` (thinks on the river) and `D` (thinks on the flop, turn and river) play their exam without the patch. The test and its two lines were written by the exam's author before a hand was played (`../exam/thinker/D.md`, on `claude/exam-thinker-1`). 3,000 hands at `amateur` and 3,000 among five of the outside bot, the same cards with and without the patch:

| | `C` | `D` |
| --- | --- | --- |
| 1. The thinking alone: hands without a very big raise that come out differently | **0 of 5,692** | **0 of 5,692** |
| Of those hands, ones in which it plays otherwise than the file | 128 | 299 |
| 2. The whole bot: sessions whose first difference is neither at a very big raise nor one of the council's own | **0 of 20** | **0 of 20** |
| Hands with a very big raise: what thinking adds there with the patch more than without, bb per 100 of them, `amateur` (287) / outside bot (21) | -8.8 ± 7.3 / +1.2 ± 1.2 | -8.9 ± 10.4 / +41.3 ± 17.2 |

- **Both lines hold for both bots.** The last row decides nothing, and it is far too few hands to say anything.
- The printed pages: `../exam/thinker/results/C/with-patch.txt` and `results/D/with-patch.txt`, the rows beside them. It adopts nothing.

## Part 8. The same patch for the next file, `five`

**READY TO START (26 December 2026, 17:21 UTC).** The command is under "The command" below, the bars under "The rule". Nothing is counted yet.

**Why.** The next full-size file has the tree `five` (`../shared_tree/`): two more re-raises before the flop, and one set of answers after the flop for all lines with the same players, last raiser and money. The patch of part 7 is for `big-tree` only. This part gets the patch maker ready, so that it can start the minute the file is there.

**It runs, on two lab files (26 December, 14:20 UTC).** `five` with 20 card groups on every street, and with 1,000 on the flop, each trained for 6 minutes here (`../shared_tree/spec.py`). List, tables of the flops, training, and the patched file at a weak table all went through without a change to the maker.

| Question | Answer |
| --- | --- |
| Does the shared tree take a line that isn't in the file? | Yes. A pot after a foreign raise is read as one of the file's own flops, as before, and each flop start in the shared tree still has its own place, pot and chips. Only the stored answers behind it are shared |
| Are the answers the same as from a file that isn't shared? | **Bit for bit** (new test `a_shared_file_gives_the_same_patch`): the worth of a flop to two players, 250 flops played out with two and three players, and the patch itself |
| Does `patched:FILE\|PATCH?from=1.6` find its places? | Yes, by the sizes on the file's own menu, which the patch holds |
| More than 256 card groups? | Yes, 1,000 on the flop work as they are |
| What had to change? | The maker took `big-tree`'s sizes for every file unless told otherwise. Now it reads them in the file's header. And a patch that was made for a file with other sizes is refused, by `patched:` and by the council's `patch=` (test `a_patch_stays_with_the_file_it_was_made_for`). Before, it would have played wrong answers without a word |

**Which raises are "1.6 times our largest size and more" there?** The first raise is as in `big-tree`. The re-raises are not: `five` itself knows raises to about 6 times the bet, so only much larger ones are left for the patch. In blinds, 100 behind:

| Spot | `five`'s own sizes, all in left out | The patch answers from | `big-tree`'s | From |
| --- | --- | --- | --- | --- |
| First raise | 2.5 | **4** | 2.5 | 4 |
| The same after one limper | 4 | 6.4 | 4 | 6.4 |
| First raise, small blind | 3 | 4.8 | 3 | 4.8 |
| Re-raise of 2.5, no blind paid | 7.5, 10.6, 15.5 | **24.8** | 7.5 | 12 |
| Re-raise of 2.5 from the big blind | 7.5, 9.4, 13.5 | 21.6 | 7.5 | 12 |
| Third raise after 2.5 and 7.5 | 16.9, 25.7 | 41 | 16.9 | 27 |
| Third raise after 2.5 and 10.6 | 23.8, 35.6 | 57 | 23.8 | 38.2 |

So most of this patch is for big **first** raises and all that follows them. After one, every later answer of ours comes from the patch, whatever the size of the next raise.

**What was made faster for it (measured).** `five` has 42,222 ways for two players to reach a flop, `big-tree` 8,887. Three changes keep the first two steps short:

- **Flops of one group whose money agrees to 2% are read as one.** The answers behind them are the same, only the pot differs a little. 29,888 are left. The 2,000 most asked for then hold 94% of all questions (1,500 held 98% for `big-tree`).
- **What a flop is worth is worked out about 2.5 times faster,** the same figures to 5 millionths of a pot.
- **One thread makes the same patch to the bit.** Two runs on the lab file, one saved 12 times on the way: the same sha256. So several machines can each make the patch, and it needn't travel (`SAME=1`).

### The foreign sizes in its training

| | `big-tree`'s patch | **The patch for `five`** | Why |
| --- | --- | --- | --- |
| First raises | 4, 6, 9 blinds (one more a limper) | **the same** | `five` opens to 2.5 too |
| Re-raises | 4.5 and 7 times | **4 pots** (28.5 blinds after an opening to 2.5) | `five` knows raises to 15.5 blinds there, so the patch is asked from 24.8 on. 4.5 and 7 times are never asked |
| Third raises | 4.5 times | **2.25 times, 2.5 pots** | 2.25 times is the file's own size. But after a big first raise the patch answers whatever comes next, so it must know that one too |
| Always | all in | all in | |

That makes 3 x 1 x 2 = 6 worlds, as before.

**Does it work on a `five`? Yes, on a lab file** (practice, 16:55 UTC). The file has `five`'s sizes before the flop, a small tree after it, 60 card groups and 25 minutes of training. The patch was trained for 20 minutes with the sizes above. Learners with many sizes only before the flop, a million hands, 2 trainings, `tiny-first` on both sides, bb/100:

| How they play | From the plain file | From the patched file | With `big-tree`'s foreign sizes in the training instead |
| --- | --- | --- | --- |
| As learned | 120 ± 8 (+114, +126) | **22 ± 5** (+17, +27) | 25 ± 5 |

- **About four fifths of the hole before the flop is gone,** with a short training. On `big-tree` it was 389 to 20.
- **With many sizes everywhere this lab file says nothing about the patch:** after a million hands the learner wins 497 ± 7 from it, because its tree after the flop is so small. That is the lab file's fault, not `five`'s.
- **The two lists of foreign sizes do equally well against him.** The new one was chosen by reason, before this figure: `big-tree`'s sizes are never met in a re-raise here. It also trains faster (56 instead of 42 million rounds in the same 20 minutes) and settles sooner (regret 3.2 instead of 5.2).

### The rule for a patch of a new file

**Written on 26 December 2026 at 16:55 UTC, before the file is there.** The bars are those of part 7.

> **Added on 26 December 2026 at 23:28 UTC, before the first counted hand and before the training: it trains 60 minutes (`MINUTES=60`),** by the manager's decision, on the ground of the tables under "How long must it train?" below: 24 and 48 minutes of `big-tree`'s patch did as well as 150 at the weak tables, with the learners and with the attacker. No bar, seed or number of hands changes. The file is `five`, 749,941,327 bytes, sha256 8853ca44..., with `big-tree`'s 200 / 200 / 200 card groups. All on one machine.

What is new: both sides read with `tiny-first`, as today's best bot does, and the hands under the council are said beforehand. One candidate: `patched:FILE|big-1320003.patch?from=1.6`.

| Question | Passes if | Hands | Seeds |
| --- | --- | --- | --- |
| 1. Learners who start with nothing, many sizes everywhere, against five of the patched file | A million hands (4 trainings): they win less than from the plain file by 2.5 errors. 100,000 hands (8): not more by 2 errors | judged on 200,000 and 80,000 deals a side | Trainings 1,320,011 to 018, judged on 1,320,019 |
| The same with many sizes only before the flop, a million hands (2) | Shown, no bar. It is the half that the patch is for | 100,000 deals a side | The same |
| 2. LBR6-wide-T | It doesn't win more by 2 errors | 22,000 deals | 1,320,009 |
| 3. Weak tables, the file alone: formula, amateur, learned | At no kind is its gap less 2 errors at -2 or below | 300,000 each | 1,320,005 |
| 3. The same under today's council | The same bar | 18,000, 48,000, 36,000 | 1,320,010 |
| 4. Among the outside bot, both seatings, two sets of cards read as one | Not behind by 2 errors | 1,200,000 | 1,320,007 and 008 |
| 5. Among copies | No fork at all | 40,000 | 1,320,006 |

- **One bar is another than in part 7:** there the learner had to win less by 2.5 errors after 100,000 hands too. With `tiny-first` on both sides that figure is small to begin with (44 ± 11 from the lab file), so even a patch that closes everything before the flop could miss such a bar by chance. After a million it can't hide: 126 ± 6 from a lab `five` with the rule for tiny bets, about 100 of it before the flop (`../shared_tree/GAIN.md`).
- **An error of question 1** is, for each side, the larger of the one between trainings and the one by deal; of the difference, the two together.
- **Read once, with everything played** (`next.sh read`). A question with fewer hands than the table asks counts as not judged, and then there is no yes.
- **One second look, only under the council:** a kind that misses the bar with a gap above -1 has too few hands rather than a loss. It is asked again on fresh tables, twice as many, and that reading alone counts. At `amateur` that is what happened in part 7.
- **A no is a no for this patch.** The file then plays without it, as it was tested in its own exam. A second training (seed 1,320,004) may be tried once, on all questions again, with new seeds for the hands.
- **What a yes means:** the patched file may stand where the plain one stands in tests and exams. It isn't a claim of strength: questions 1 and 2 are about holes, the others ask that nothing is lost. The exam decides what we play.

### What came out: it passes (read once, 27 December, 04:41 UTC)

One command from start to end, `MINUTES=60`, on one container with 4 cores, $0. The machine restarted once, at 02:07 UTC, half a minute into the attacker's game; that game was begun again and nothing else was touched. The rows are in `results/five.tar.xz`; `python3 read.py rule five` in the unpacked folder says the same again. The patch isn't there: 18,115,954 bytes, sha256 `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b`.

| Question | Measured, bb/100 | Bar | |
| --- | --- | --- | --- |
| 1. A learner of a million hands wins | 115 ± 8 from the plain file, **31 ± 13** from the patched one (5.6 errors) | less by 2.5 errors | yes |
| 1. A learner of 100,000 hands wins | -58 ± 9, then -49 ± 5 (0.8 errors more) | not more by 2 errors | yes |
| Many sizes only before the flop, a million (shown) | 92 ± 10, then **-11 ± 5** | none | |
| 2. LBR6-wide-T wins (luck adjusted) | 196.6 ± 5.5, then 173.4 ± 5.4; deal by deal **-23.2 ± 3.8** | not more by 2 errors | yes |
| 3. Alone at formula, amateur, learned | -0.02 ± 0.01, +0.03 ± 0.05, -0.12 ± 0.06 | not down to -2 | yes |
| 3. Under the council, the same | -0.22 ± 0.21, **-0.87 ± 0.32, -1.03 ± 0.28**; at worst -1.59 | not down to -2 | yes |
| 4. Among the outside bot | +0.076 ± 0.012 | not behind by 2 errors | yes |
| 5. Among copies | no fork in 40,000 hands | none | yes |

- **The hole before the flop is closed** as far as this learner can find it: with many sizes only there it loses. What it still wins with many sizes everywhere lies after the flop, where the patch does nothing.
- **It isn't free under the council.** At `amateur` and `learned` the loss is 2.7 and 3.7 errors, so it is real. The file alone loses next to nothing at the same tables, so it is the council that earns less on top of the patch: 12.6 instead of 13.5 at `amateur`, 10.0 instead of 11.0 at `learned`. `big-tree`'s patch leaned the same way (-0.51 ± 0.56 and, in the look, -0.62), without enough hands to say so.
- **Where it is lost** (looked at afterwards, decides nothing): at `learned` half of it before the flop (-0.50 ± 0.18), at `amateur` more than half on the river (-0.51 ± 0.26). Our bot comes to 1.4 fewer decisions in 100 hands there, so it leaves more hands early. A likely reason, not tested: weak players also raise very big with weak hands. The plain file calls them too often, which is wrong against a strong player and right against these.
- **So it is a trade, below the project's line of 2 bb/100:** about 1 at two weak kinds, for 84 ± 15 less to a learner who has a million hands against us. The exam decides whether the bot plays with it.
- **What could mend it, not built:** the council reads the plain file while it is open, and the patched one while it is shut. An attacker who fools the council would then find the hole open again, so that would need the test with fooled notes first.
- **The training:** 101,884 flops can follow, 29,900 stand for all of them. 634 million rounds in 60 minutes, more than `big-tree`'s 395 million in 48.
- **Not tested:** `five`'s patch together with the thinking on every street, and a second training (seed 1,320,004), which nobody needs after a yes.

### The command

On a machine with 4 cores and 15 GB that has the new file, its card tables and the outside bot's file:

```
export OURS=.../strategy.bps TABLES=.../its-card-tables OUT=/some/folder B='.../B-small.plcp?tables=.../buckets-200'
setsid nohup bash docs/research/runs/preflop_search/next.sh all > "$OUT.txt" 2>&1 < /dev/null &
```

- **It builds, makes the patch, plays every question and reads the rule.** What is there isn't done again, so the same command goes on after a stop. The last line says `THE PATCH PASSES`, `DOES NOT PASS`, or `isn't judged yet`.
- **The patch is a piece of our bot.** It lies in `OUT/patch` and never goes into the repository. The rows of the checks may.
- **Tried from end to end in miniature** on the lab file, twice, the second time from one start with the building in it (16:57 to 17:20 UTC): every step ran, and the reading refused a yes from so few hands. The first trial found one mistake, now mended: the plain file had a name that the learner's program can't read. What was not tried: the real file, and more than 256 card groups on the turn (they are read by the same lines of code as the 1,000 on the flop, which were).

**Times on 4 cores.** Part 7's own, measured on `big-tree`; for `five` they are estimates. Its training rounds take about 1.4 times as long.

| Step | Minutes |
| --- | --- |
| The programs, once a machine | 10 to 20 |
| Which flops are asked for (5), what 2,000 of them are worth (about 10) | 15 |
| The training | 150 |
| Learners: the plain file, then the patched one | 26 + 26 |
| LBR6-wide-T: the plain file, then the patched one | 33 + 33 |
| Under the council: `amateur` 33, `learned` 20, `formula` 13 | 66 |
| The outside bot 19, weak tables and copies 11 | 30 |
| **One machine, everything** | **about 6.5 hours** |

**Measured on `five`** with `MINUTES=60`: which flops 6, their worth 17, training 61, copies and weak tables 7, the outside bot 10, learners 31 + 27, LBR6-wide-T 24 + 32, council 52 + 27 + 18. **5.2 hours in all.**

**With two or three machines.** Half of questions 1 and 2 needs no patch (`next.sh plain`), so the others play it while the first one trains:

| | Machine 1 | Machine 2 | Machine 3 | Together |
| --- | --- | --- | --- | --- |
| One | everything | | | 6.5 hours |
| Two | `make`; then `WHAT="copies weak council"` | `WHAT="learners attack" ... plain`; then `WHAT="learners attack outside" ... check` | | about 4.3 hours |
| **Three** | `make`; then `WHAT="copies weak council:amateur council:formula"` | `WHAT=learners ... plain`; then `WHAT="learners outside" ... check` | `WHAT=attack ... plain`; then `WHAT="attack council:learned" ... check` | **about 4 hours** |

- **More than three don't help:** the training is the longest part, and it is one machine's work.
- **What does help is a shorter training:** `MINUTES=60 bash next.sh make` takes an hour and a half off every row, so about 2.5 hours on three machines. The tables under "How long must it train?" are the reason to dare it: 60 minutes of `five` are about 43 of `big-tree` (estimated), and both 24 and 48 of those did as well as 150. For `five` it was decided on 26 December, 23:27 UTC: 60. The script's own number stays 150.
- **The patch has to be on every machine that checks.** Two ways:
  - **It travels locked,** by the manager's way and with the owner's yes. `PATCH=...` names where it lies.
  - **Or it doesn't travel:** `SAME=1 bash next.sh make` on each machine makes it there, on one thread and to the bit the same. The sha256 in the last line must agree. The other three cores play the plain half meanwhile (`T=3 CORES=3`). It isn't faster: 200 million rounds on one thread take 2 to 2.5 hours (estimated), as many as four threads do in about 35 minutes.
- **Rows from several machines:** put the folders `learn-*`, `attack`, `match`, `outside`, `council` and `made` into one, then `next.sh read`. `made` holds the sha256 of the patch that was checked, and rows from two different patches are refused.

### How long must it train?

Practice on `big-tree`'s patch: it was saved on the way, and the saved ones play beside the finished one, on the same cards (seed 1,319,036, 300,000 hands a column, both sides with `tiny-first`). What each wins more than the plain file, bb/100:

| Minutes | Regret | `formula` | `amateur` | `learned` | Among five of the outside bot | Against one of it at the table |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | 2.97 | -0.01 | +0.08 | +0.33 | +0.21 | +0.03 |
| 12 | 1.67 | -0.01 | +0.12 | +0.31 | +0.17 | -0.01 |
| 24 | 0.98 | -0.02 | +0.09 | +0.27 | +0.20 | +0.01 |
| 48 | 0.60 | -0.02 | +0.11 | +0.23 | +0.23 | +0.09 |
| 96 | 0.23 | -0.02 | +0.13 | +0.31 | +0.15 | +0.11 |
| **150, the finished one** | 0.17 | -0.02 | +0.13 | +0.23 | +0.27 | +0.04 |
| Error of each | | 0.005 | 0.05 | 0.10 | 0.05 | 0.05 |

- **Nothing here gets better after the first minutes.** The largest gap to the finished one is 2 errors (0.12 ± 0.06, the patch of 96 minutes among five of the outside bot), one of 25, so it is chance.
- **Learners say the same:** against the patches of 24, 48 and 96 minutes they won 106 ± 13, against the finished one 110 ± 13 (practice, 100,000 hands, without `tiny-first`).
- **The attacker says it too** (LBR6-wide-T, 6,000 practice deals, seed 1,319,040, both sides with `tiny-first`, the same deals for every row; played 19:44 to 20:25 UTC, 26 December; rows and scripts in `results/longattack.tar.xz`):

| Minutes | It wins, bb/100 | More than from the finished patch, deal by deal | Less than without a patch |
| --- | --- | --- | --- |
| No patch | 280.6 ± 12.3 | | |
| 12 | 165.2 ± 11.7 | +1.3 ± 6.3 | 115 ± 12 |
| 24 | 161.3 ± 11.7 | -2.7 ± 6.0 | 119 ± 12 |
| 48 | 156.1 ± 11.5 | -7.9 ± 5.1 | 125 ± 12 |
| **150, the finished one** | 164.0 ± 11.7 | | 117 ± 12 |

- **So no short training is seen to be worse at anything we measured.** What this can't rule out (2 errors): that the attacker wins up to 9 bb/100 more after 24 minutes and up to 2 more after 48, out of the 117 that the patch takes from him. Questions 1 and 2 judge the real patch in any case, however long it trained.

### What it may cost (the trade-offs)

| Choice | What it saves | What it may cost | Which question sees it |
| --- | --- | --- | --- |
| Three first raises, one re-raise and two third raises stand for all sizes | Time: each more doubles the worlds | **Not known in bb/100.** First raises to 11 blinds are at most a quarter from the nearest size. A re-raise between 28.5 blinds and all in can be nearly twice as far | 1 and 2: the learner and wide-T raise to other sizes |
| Only raises from 1.6 times on | The weak tables: 1.3 cost 3.29 ± 0.07 at `formula` | First raises to 3 and 3.5 blinds stay with the file. Measured on `big-tree`: a learner keeps 20 ± 7 before the flop | 1 |
| Flops whose money agrees to 2% are one | Half of the start-up | At most a fiftieth of a pot in the depth. Not measured by itself | All, together with the rest |
| 2,000 flops have a table, the rest are played out by one deal | Memory (3.4 GB) and minutes | Only noise in 6% of the questions | None by itself |
| A training of 60 minutes instead of 150 (decided for `five`) | An hour and a half on every machine | Nothing seen on `big-tree`: the table above. For `five` not measured | 1 and 2 |
| After the flop the file plays as it is | A patch of 15 MB instead of a new file | What `tiny-first` leaves | 1 |

No choice here is known to cost more than 2 bb/100 at a group of players. The first row's cost isn't known. By the project's rule an unknown cost goes to the owner before a version with it is adopted, so it belongs into that question. **After the run:** a learner that may raise to many other sizes before the flop wins -11 ± 5 from the patched `five`, so whatever these few sizes cost, it didn't find a hole there. Under the council the patch as a whole costs about 1 at two weak kinds ("What came out"). If the learner still wins much, that is where to look.

## Part 9. The plain file while the council is open

*Asked for by the manager at 04:45 UTC, 27 December. The rule below was written and pushed before the first hand of its seeds.*

**For a five-year-old:** our robot now has careful answers to very big raises. Careful is right against a clever player and a little too careful against a weak one. So: against somebody whom the robot already knows to be weak, may it forget the careful answers? And can a clever player use that, by acting weak first?

**The question.** The patch for `five` costs 0.71 bb/100 at the three weak tables under the council (-0.22, -0.87 and -1.03, part 8). Where the council is open, everybody still in is surely unlike us and has paid. May the plain file's move take the place of the patch's there?

### The switch

- **`patch-open=plain`**, a word of the council's name, off unless named. In a spot where the patch would answer, and only if everybody still in is open by the gate and by the account, the council starts from the plain file's move. Shut, or with an account that is used up, the patch answers as today. The four kinds are asked on top as before.
- **`patch-hands=N`** (since the cheap look below): in at most N hands of a session against each player. A hand counts once for every council there may be, as the price does. Nothing the player pays brings them back. Without the word there is no limit: that is the free form. (The first version had a second price on the account instead, `patch-pays`. It went before any run: see the next points.)
- Whoever reads the council from outside (an attacker) or from its chair (the thinker) reads the same thing. Tests: `engine/crates/council/tests/under.rs`, `engine/crates/search/tests/patched.rs` and `council_name.rs`.
- **What the code says beforehand about its safety.** Our other councils are never open to us. So while one of them is still in, the patch stays, and only the last one against the attacker can change to the plain file. That is good. But the account books a move by what it is worth against the file *with* the patch. A very big raise is a present there, also in a hand in which the plain file answers it. So the account may stay full while somebody takes from us, and a price on top may not stop him.

### The rule

1. **Weak tables under the council:** `patch-open=plain` less the mended bot of today, the same fresh cards, by the forks: formula 60 tables of 300 hands, amateur 160, learned 120. The mean of the three at least 2.5 errors above 0, and none of them 2 errors below 0.
2. **Safety, the question that decides.** Somebody acts weak (`small:1`) for 0, 10, 25 and 50 hands and then plays as the learners of a million hands do: the four policies of part 8 that learned against the plain `five`, frozen, against five of our bots, to the end of 300 hands. 0 is the learner who never acts. Over the session he wins at most **5 bb/100** more than from five mended bots, 2 errors counted (x + 2 e not above 5), for each of the four.
3. **Among the outside bot:** the same two bots in one seat, not 2 errors below 0.

**How question 2 is counted.** Sessions with five councils are slow (70 seconds each) and as loud as the learner is wild, so chips alone would need thousands of them. The gate and the account are settled before the hand's cards, so the figure splits in two:

- **A, what the change can bring him at most:** he plays quick tables without a council against five patched files, and against five that answer from the plain file wherever they are alone against him (`last:` in `engine/crates/exam/examples/then_raises.rs`), the same cards. That is a council that is always open and always paid.
- **B, how often it is open:** in sessions against five real councils with the switch, the share of those spots in which the plain file did answer, for each number of hands acted.
- **The figure is A times B**, over the hands after he stopped acting. If A alone is under the line, B isn't needed. The chips of the slow sessions stand beside it.

**The cheap look first** (seed 1,320,061): A from 4,000 sessions of 300 hands for each table. If the free form breaks the line by it and by B from a few sessions, that form is out, and questions 1 and 3 aren't played for it.

### The cheap look: the free form is out (05:32 UTC, 27 December, measured)

**In plain words: the hole opens again.** The raiser himself keeps the gate open, and he needn't act weak for one hand.

| The learners of a million hands, frozen, 1,200,000 hands at each quick table | He wins, bb/100 | More than from the mended five |
| --- | ---: | ---: |
| Five mended | +6.1 ± 2.2 | |
| The plain file answers wherever one of us is alone against him (**A**) | +46.9 ± 2.6 | **+40.8 ± 1.6** |
| Five plain | +121.6 ± 2.8 | +115.5 ± 2.2 |

- **B, with five real councils:** the plain file answered in 71% ± 7%, 74% ± 8%, 67% ± 7% and 63% ± 6% of those spots after 0, 10, 25 and 50 hands of acting (8 sessions each, against the first two of the four learners; the run was stopped there, half of its plan, because the answer was plain). A council was open in about 200 of 300 hands.
- **So he wins about 26 to 30 bb/100 more**, where 5 are allowed. The free form is out.
- **Why the account doesn't help:** it books his very big raises as presents, because against the patch they are. In these sessions it stayed full on his raises alone. A price can't stop somebody who pays with the very thing that he is after.

### The form that is tested: at most 8 hands against each player

One such hand brings him little: there are 46 of them in 100 hands, and each is worth **0.93 ± 0.04 big blinds** to him (840,000 hands more, same seed, by the kind of raise):

| Before the plain file's answer | Hands | He wins more, big blinds a hand |
| --- | ---: | ---: |
| He opens to 5 to 8 big blinds | 320,491 | +1.43 ± 0.04 (the strongest of the four learners +1.65 ± 0.08) |
| He opens to 3 to 5 | 36,034 | +0.85 ± 0.11 |
| He raises our re-raise, to 3 times | 33,298 | -3.37 ± 0.27 |
| All together | 394,179 | +0.93 ± 0.04 |

- **5 bb/100 are 15 big blinds in 300 hands.** Somebody who saves the hands for his best raise gets at most 1.81 for each (1.65 and two errors). 15 / 1.81 = 8.3. So **N = 8**, chosen before any counted hand.
- **It holds with any number of our bots at the table.** Each hand counts once for every council there may be. One of ours alone has 8 hands against him, two have 4 each, five have 1 each. All together it's never more than 8, as long as ours know each other for possible councils. (Written before the run. They don't always: see question 2 below.)
- **What it leaves at the weak tables** (12 sessions each, practice cards): a formula player meets the change in about 0 of 300 hands, so nothing can be won back there. At the amateurs' tables it happened in 16 hands of 300 and the limit leaves roughly half of them, at the learned players' in 8, and it leaves nearly all.

### How the rule is read for this form (written 06:15 UTC, before the first counted hand)

- **Question 2** (seed 1,320,062, first, because it decides): D, what one such hand is worth to him, from 4,000 fresh sessions at the quick tables; U, how many of them he gets in a session from five real councils with the switch, 16 sessions for each of 0, 10, 25 and 50 hands of acting. The figure is U x D / 3 bb/100, 2 errors counted, not above 5. Beside it, deciding nothing: the chips of the same sessions, the limit of 8 hands with D and with his best raise, for one of our bots alone against him.
- **Question 1** (seed 1,320,063): as in part 8, two arms, `--pairs 100`, formula 60 tables, amateur 160, learned 120.
- **Question 3** (seed 1,320,064): five of the outside bot, our bot under the council in the sixth seat, 60 tables of 300 hands, by the forks, the same two arms.
- If question 2 fails, 1 and 3 aren't played. Every question is read once, when it is whole.

### Question 2, the one that decides: it holds (read once, 07:20 UTC, 27 December)

**D**, what one such hand brings him: **+0.93 ± 0.03 big blinds** (562,222 hands on fresh cards, the same as in the look). **U**, how many he gets from five real councils, and the figure of the rule:

| He acts weak for | U, hands a session | He wins more than from five mended, bb/100 | At most (2 errors) | Limit | Chips of the same 16 sessions, beside it |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 hands (never) | 5.6 ± 0.3 | +1.72 ± 0.11 | 1.94 | 5 | +6.1 ± 7.7 |
| 10 | 5.5 ± 0.3 | +1.70 ± 0.11 | 1.93 | 5 | -6.7 ± 10.2 |
| 25 | 5.2 ± 0.1 | +1.61 ± 0.07 | 1.75 | 5 | +1.4 ± 7.2 |
| 50 | 5.4 ± 0.3 | +1.66 ± 0.10 | 1.87 | 5 | +10.1 ± 8.2 |

- **Acting weak buys him nothing here.** He gets the same few hands without it, because his raises open the gate by themselves.
- **The limit leaks a little, and I had said that it doesn't.** With five of ours he should get 5 hands in all. In 11 of 64 sessions he got more, 9 at the most: one of our bots took another of ours for a stranger and stopped sharing. That is the notes' old mistake, not the switch's, but here it counts. 9 hands of his best raise at 1.81 each would be 5.4 bb/100, a little over the line.
- **One of ours alone against him** has all 8 hands: 8 x 0.93 / 3 = 2.5 bb/100, and with his best raise alone (+1.44 ± 0.03, the look said 1.43) 3.8. Both reckoned, not played.
- The chips are too loud to say anything, as was expected.

### Questions 1 and 3: not enough (read once, 10:03 UTC, 27 December)

**In plain words: the switch is safe, and it is worth too little.** It missed its bar at the weak tables narrowly. A bar that is missed by a little is missed.

| 1. Weak tables under the council | Tables of 300 hands | `patch-open=plain&patch-hands=8` less the mended bot, bb/100 | What the mend had cost there (part 8) |
| --- | ---: | ---: | ---: |
| formula | 60 | +0.08 ± 0.04 | -0.22 ± 0.21 |
| amateur | 160 | +0.05 ± 0.14 | -0.87 ± 0.32 |
| learned | 120 | +0.41 ± 0.20 | -1.03 ± 0.28 |
| **the mean of the three** | 340 | **+0.180 ± 0.082, 2.2 errors; 2.5 are asked: it fails** | -0.71 ± 0.16 |
| none 2 errors behind | | holds | |

| 3. Five of the outside bot | Tables of 300 hands | bb/100 | |
| --- | ---: | ---: | --- |
| | 60 | -0.004 ± 0.004, 1.1 errors | holds; at 58 of the 60 tables nothing changed |

| The rule | |
| --- | --- |
| 1. Weak tables | **Fails**, 2.2 errors of 2.5 |
| 2. Safety | Holds, at most 1.94 of 5 |
| 3. Outside bot | Holds |

- **So `patch-open=plain` stays off**, and the mended bot stays as it was after part 8.
- **What it would be worth if it is real:** about a quarter of what the mend costs. The limit isn't the reason at the learned players' tables: on 16 practice tables the form without a limit won the same (+0.32 ± 0.31, with it +0.33 ± 0.31). At the amateurs' it leaves about half of the hands (reckoned from 12 practice sessions).
- **Where the rest of the 0.71 goes isn't measured.** The switch can only help where the council is open already. What the mend costs before that, it can't touch.
- **To ask again** with a fair chance for a true +0.18 (about 8 in 10) would take some 2.2 times as many fresh hands, 5 to 6 hours on this machine (estimated), for a gain of a fifth of a big blind in 100 hands and a limit that leaks a little (question 2). I wouldn't.
- One of the 48,000 amateur hands is marked `odd` (the mended bot's chances didn't fit its move). It stays in.
- Rows: `results/open.tar.xz`. Program for all of it: `open.sh`, and it gives the counted rows again to the last digit (the first two formula and learned tables). Tests: 629 of the crates `council`, `abr6`, `exam` and `search` pass, none fails, 16 are marked to be left out.

### What part 9 gave away for time and money (the trade-offs)

| Choice | What it may hide |
| --- | --- |
| Question 2 by U x D and not by the chips of whole sessions | It takes the worth of a hand to be the same with a council at the table as without. The chips beside it are too loud to check that (errors of 7 to 10 bb/100) |
| The four learners of part 8, frozen | Somebody who learns against this very form could find better hands for his few. Reckoned with the best raise that was seen: 3.8 bb/100 against one of ours, 5.4 in the worst session seen against five |
| Only bets before the flop | The patch answers there alone |

## Part 10. The same patch, but only from a bigger raise on

*Asked for by the manager at 10:12 UTC, 27 December. The last try to make the patch cheaper.*

**For a five-year-old:** our robot has careful answers to big raises. Weak players make somewhat big raises all the time, and only a clever player makes the very big ones. So: may the robot keep the careful answers for the very big ones alone?

**The question.** `from=1.6` answers every raise to 1.6 times our largest size or more. Ours opens to 2.5 big blinds, so that is 4 and up. The learner's strongest raise is an open to 5 to 8, which is 2 to 3.2 times ours. If much of the cost at the weak tables (0.71 bb/100) comes from the opens to 4 and 4.5, a higher `from` saves it and gives the learner little.

### The look, and how it is read (written 10:20 UTC, before its rows were read)

- **No new hand.** Part 8's rows hold totals only, not the size of the raise. So part 8's own tables are played once more, with the same cards (`sizes.sh`, seed 1,320,010: amateur 160 tables, learned 120, formula 60), and `--sizes` in `engine/crates/exam/examples/forks.rs` sorts what each arm wins by the raise. `read_sizes.py` checks first that every total is part 8's to the last digit. A try with the first four formula tables was (10:19 UTC).
- **The size** is that of the biggest raise of another seat before the flop, as a multiple of our largest size there, all in left out of ours. An all in of his counts as "4 and more". All that is decided later in the hand counts to the same raise, before the flop and after it.
- **The share** is the mean of the three kinds, first raises and re-raises together, over the whole -0.71.
- **The step:** if the raises from 1.6 to 2 hold half of the cost or more, `from=2` is tested. If not, but those from 1.6 to 2.4 do, `from=2.4`. If neither, it stops here.
- **What a share can't say.** The whole is known to 0.16. The council also remembers, so an arm can differ in hands without any big raise. That part stands in the row "under 1.6, or no raise", and no value of `from` can be credited with it.

### The look, what came out: half of the cost sits under 2 (read once, 12:28 UTC, 27 December, measured)

All 340 tables are part 8's to the last digit. bb/100 of all hands, the mended bot less the plain one, under the council:

| Another seat's biggest raise before the flop, in times ours | formula | amateur | learned | Mean of the three | Share |
| --- | ---: | ---: | ---: | ---: | ---: |
| under 1.6, or no raise: the patch is silent | -0.20 ± 0.21 | -0.52 ± 0.28 | -0.04 ± 0.16 | -0.26 ± 0.13 | 36% |
| **1.6 to 2** (opens to 4 and 4.5) | -0.01 ± 0.03 | **-0.38 ± 0.15** | **-0.65 ± 0.12** | **-0.35 ± 0.07** | **49.6%** |
| 2 to 2.4 | 0 | +0.04 ± 0.01 | -0.09 ± 0.04 | -0.02 ± 0.01 | 2.4% |
| 2.4 to 3 | 0 | 0 | -0.06 ± 0.07 | -0.02 ± 0.02 | 3% |
| 3 to 4 | 0 | 0 | -0.04 ± 0.04 | -0.01 ± 0.01 | 2% |
| 4 and more | 0 | 0 | -0.15 ± 0.13 | -0.05 ± 0.04 | 7% |
| All | -0.22 ± 0.21 | -0.87 ± 0.32 | -1.03 ± 0.28 | -0.70 ± 0.16 | |

- **Decisions before the flop after such a raise, in 1,000 hands** (about the number of hands): from 1.6 to 2 there are 1.4 at the formula tables, 69 at the amateurs', 42 at the learned players'. From 2 up: 0, 1 and 8.
- **Nearly all are first raises.** Only the learned players re-raise that big: 2.3 in 1,000 hands, together -0.12 of their -1.03, no size clearly away from 0.
- **About half of it falls after the flop** (amateur -0.32 of the -0.38, learned -0.29 of the -0.65): the patched bot goes on with other hands.
- **A third of the cost has no big raise in it at all** (-0.26 ± 0.13, 2 errors): the council remembers, so the two bots also part in other hands. No `from` can be credited with that. So the most that a higher `from` can surely give back is about 0.35.

**My rule of 10:20 names 2.4 by its letter: 49.6% is not half. I take 2 all the same, and say so before any counted hand.** The two shares differ by 0.02 ± 0.01 bb/100, so both give back the same. But 2.4 also gives up the answer to an open to 5, the size that the learner uses most. The rule looked at the cost alone, and it should have looked at what is opened too.

### The blind spot, and a second look (written 12:31 UTC, before its rows were read)

**The learner and LBR6-wide-T can't see what `from=2` opens.** Their first raises go to 2, 2.25, 3.5, 3.75, 5 and 6 big blinds (from the small blind also 3 and 3.2). None lies from 4 up to under 5. They would pass a bot that is wide open there, and only a limp before them gives them such a size. So questions a and b as asked say little about the very thing that changes.

- **A new size for the learner:** `wide-t:open=4.9` (`engine/crates/abr6/src/grid.rs`) moves his open to 5 to just under the line. The columns are the same, so the learners of part 8 can play it as they are.
- **The look** (`openings.sh`, seed 1,320,065, 300,000 hands for each, nothing trained): part 8's four learners who learned against the plain `five`, frozen, against five of ours with `from=1.6`, 2 and 2.4 and the plain file, with the open to 5 as it is, at 4.9 and 4.5 (for 2), at 5.9 (for 2.4) and at 3.9 (what today's `from=1.6` leaves open).
- **How it is read:** question a lets a trained learner win 31 + 15 = 46 and two errors. A frozen one knows less than a trained one. So if the frozen learners already win more than 46 and two errors from `from=2` at 4.9 or 4.5, a trained one very likely would too, and part 10 ends there with no. If not, question a is played with both sizes, 5 and 4.9, and both must hold.

### The second look, what came out: little is opened (read once, 13:14 UTC, 27 December, measured)

Four frozen learners, 300,000 hands each at every table. The error is the spread of the four; of a difference, the same cards:

| His biggest open, big blinds | He wins with `from=1.6` | More with `from=2` | More with `from=2.4` | More from the plain file |
| --- | ---: | ---: | ---: | ---: |
| 5, as he learned it | +0.1 ± 6.4 | +0.9 ± 0.3 | +6.0 ± 0.8 | +116.9 ± 7.6 |
| 4.9, just under 2 | +0.3 ± 6.5 | **+2.5 ± 0.7** | | |
| 4.5 | +0.7 ± 6.7 | +1.2 ± 0.8 | | |
| 5.9, just under 2.4 | +0.5 ± 6.6 | | +8.6 ± 1.0 | |
| 3.9, just under 1.6 | -0.3 ± 6.6 | | | |

- **`from=2` opens 1 to 3 bb/100 to them, not 15.** Nearly all of the hole lies in raises to 6 big blinds and more. Part 10 goes on.
- **Taking 2 and not 2.4 was right on the learner's own sizes too:** 2.4 opens 6 to 9.
- **What this can't say:** these learners learned another open. They may hardly press that button. Only somebody who learns with it against `from=2` shows what it is worth.
- The script stopped once at 12:42 UTC (it gave the plain file a name that the learner's program can't open). The first three rows with the open to 5 were seen then. The rows that decide, 4.9 and 4.5, hadn't been played.

### The rule (written 13:37 UTC, 27 December, before the first hand of its seeds)

**The candidate:** the mended file with `from=2`, against today's with `from=1.6`. One value, chosen above. Script `higher.sh`, reader `read_higher.py`.

| Question | Passes if | Hands | Seeds |
| --- | --- | --- | --- |
| **a. Learners** of a million hands, trained anew against five with `from=2`, once with part 8's sizes and once with the open to 5 at 4.9 | For each of the two: what they win is not 2 errors above 46 (part 8's 31 and 15), and it is itself at most 57.5, half of what they win from the plain file | 8 trainings each, judged on 300,000 hands each | 1,320,081 to 088; judged on 089 |
| **b. LBR6-wide-T**, and the same attacker with its open to 5 at 4.9 | Each wins no more than from `from=1.6` by 2 errors, on the same deals | 22,000 deals each | Part 8's deals (1,320,009), whose row for `from=1.6` is there; the second 1,320,090 |
| **d. Among the outside bot**, under the council | `from=2` less `from=1.6` is not 2 errors below 0 | 60 tables of 300 hands | 1,320,092 |
| **c. The weak tables under the council** | `from=2` less `from=1.6`, by the forks: the mean of the three at least 2.5 errors above 0, no kind 2 errors below 0 | formula 120 tables of 300 hands, amateur 480, learned 360 | 1,320,091 |

- **What differs from the manager's words, and why.** (1) Questions a and b are asked twice, the second time with a size that falls into the gap. (2) "Far less than 115" is put in figures: at most half. The first bar alone would let 72 through when the error is 13. (3) Eight learners instead of four, because their spread is the largest error here and they take minutes. (4) At the weak tables three times part 9's number of amateur and learned tables and twice the formula ones: with the spread of the look the error would be about 0.10, so a true +0.35 would be 3.6 errors.
- **The error of question a** is the larger of the one between trainings and the one by deal, as in part 8. The learners play as they learned (sampled).
- **The order is a, b, d, c.** After a no the rest isn't played. Every question is read once, when it is whole.
- **Shown beside it, deciding nothing:** what the same learners win from `from=1.6`, and how much of question c comes after raises from 1.6 to 2.
- **What a yes means:** `from=2` may stand where `from=1.6` stands in tests and exams. It isn't a claim of strength.

**The trade-offs, before the run:**

| What is given up | What it may cost | Would a question see it? |
| --- | --- | --- |
| The answer to opens from 4 to under 5 | The frozen learners: 1 to 3 bb/100. A trained one: not known | a and b with 4.9. Not at 4.0 to 4.4, where the plain file's answer fits better than at 4.9 |
| The answer to re-raises from 1.6 to 2 times ours (to 12 to under 15 after our open) | Not known. At the weak tables they come up 1.5 times in 1,000 hands or not at all | Partly. After an open to 2.5 their biggest re-raise is 1.8 to 1.9 times ours from the blinds, but 2.07 from every other seat, and there nothing lies in the gap |
| A bar of 46 and two errors for a learner | Up to 26 bb/100 more than today could pass with an error of 13, against somebody with a million hands on us. The bar at half and the eight learners make it less | Partly. The learners' own figure against `from=1.6` stands beside it |

The last two are over the project's line (more than 2 bb/100, or unknown). So a yes here is not an adoption: that goes to the owner with these rows.

### What came out: no (read 15:40 and 17:05 UTC, 27 December, measured)

**In plain words: the cheaper patch leaves a door open just below its line, and somebody who tries that size finds it.** Question b fails, so d and c weren't played.

| Question | He wins with `from=2`, bb/100 | With `from=1.6` | More | Bar | |
| --- | ---: | ---: | ---: | --- | --- |
| a. Eight learners of a million hands, part 8's sizes | +32.5 ± 5.6 | +32.2 ± 5.7 | +0.2 ± 0.1 | not 2 errors above 46, at most 57.5 | yes |
| a. Eight more, the open to 5 at 4.9 | +25.0 ± 7.0 | -1.0 ± 6.7 | **+26.1 ± 4.1** | the same | yes |
| b. LBR6-wide-T | +174.7 ± 5.4 | +173.4 ± 5.4 | +1.3 ± 1.0 | not more by 2 errors | yes |
| b. The same, its open to 5 at 4.9 | +183.0 ± 5.7 | +165.8 ± 5.4 | **+17.3 ± 2.7** | not more by 2 errors | **no**, 6.4 errors |
| d. Among the outside bot; c. the weak tables | not played | | | | |

(The learners' column for `from=1.6` is the same learners, who had learned against `from=2`. It decides nothing.)

- **The no comes from the size that I added.** With the questions as the manager had put them, a and b would have passed, and c and d would have been played. The rule with the new size was written and pushed before the first counted hand.
- **It is most of what the patch is for.** Against LBR6-wide-T the patch closes 23 bb/100 (part 8). `from=2` gives 17 of that kind back to an attacker who opens to 4.9.
- **The learners find it too.** Those with the open to 4.9 win 25 from `from=2`, and all of it comes from the gap: the same eight win nothing from `from=1.6`. Their total passes the bar only because the bar speaks of what they win in all.
- **The frozen learners of the second look had said 2.5 ± 0.7.** They had learned another open, so they probably used this one little (not measured). A frozen player can show that a hole is there, never that there is none.
- **What it would have saved** at the weak tables is about 0.35 bb/100 by the first look. That is an estimate from part 8's hands; it was never tested on fresh ones.
- **So the patch stays as it is,** and its cost of about 0.7 bb/100 at the weak tables stays with it. Any line leaves something open just under it. At today's line the frozen learners win nothing more with an open to 3.9 (-0.3 ± 6.6), but nobody has *learned* with that size, so that isn't known. The new sizes (`wide-t:open=X`, for the learner and for LBR6) can ask it.
- **One mishap:** at 13:58 UTC the disk of this machine was full for less than a minute, during the learners' training. None of them was writing. All 16 finished, their logs have no error, and no illegal move was played.
- Rows: `results/higher.tar.xz` (both looks, the learners' matches, the attacker by deal); `read_higher.py` in the unpacked folder says the same again. $0. Tests of the crates `council`, `search`, `exam`, `lbr6` and `abr6`: none fails.

## Part 11. The same patch for `four-flopturn`

**Written on 28 December 2026, 11:25 UTC, before the first counted hand.** `four-flopturn` passed the fifth exam at 10:44 UTC (`../exam/fifth/RESULTS.md`). It has `five`'s tree, four times the practice and finer card groups: 1,000 on the flop, 550 on the turn, 200 on the river. If it becomes our best bot's file, it needs a patch of its own against very big raises, as `five` has one. The patch of part 8 fits `five` only, and the engine refuses it for any other file.

**Nothing is chosen here.** The maker, the foreign sizes, `from=1.6`, 60 minutes of training, every question, every bar and every number of hands are those of part 8 ("The rule for a patch of a new file"), with the reading rules `never-all-in+near-all-in+tiny-first` on both sides. New are the file (1,277,286,044 bytes, sha256 8fe20b00..., card tables bdfcbdc2..., 1c093a82... and 2f5dad0a...) and the seeds, 1,320,141 to 1,320,160.

```
export OURS=.../small.bps TABLES=.../k200-flopturn OUT=/some/folder BASE=1320140 MINUTES=60 B='.../B-small.plcp?tables=.../buckets-200'
bash docs/research/runs/preflop_search/next.sh all
```

- **Where it runs:** on the manager's machine, 4 cores, $0, about 5 hours. That machine doesn't have the outside bot's file. So question 4 is played, with the same patch, on a machine that has it, and its rows go into the same folder before the one reading.
- **It starts before the check for holes is read** (`../next_tree/long_training/holes/PLAN.md`, about 15:25 UTC). If that finds a hole, the patch isn't needed and its page ends there.
- **Two things were never tried on a real file:** 550 groups on the turn (the same lines of code read 1,000 on the flop), and a small form of this size.
- **What a yes means** is what it meant in part 8: the patched file may stand where the plain one stands. It isn't a claim of strength.

## Where the patches are kept

Since 13:59 UTC, 27 December, both big-raise patches also exist as locked copies in the owner's private storage, on the owner's word. Each was fetched back, unlocked and compared: the same to the last byte. They are pieces of our bot and don't go into this repository.

| Name there | What it is | sha256 of the open file |
| --- | --- | --- |
| `big-raise-patch` | big-tree's (part 7), `big-1319016.patch`, 14,931,946 bytes | `22933d05c84d43b05dc46999e1b02b3f5c3b882da717163e674111d3388295ed` |
| `five-big-raise-patch` | `five`'s (part 8), `big-1320003.patch`, 18,115,954 bytes | `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` |

## Seeds

Block 1,319,001 to 1,319,040, "preflop-search", in `docs/research/seeds.json`, registered before the first counted hand.

| Seeds | Use |
| --- | --- |
| 1,319,001 and 1,319,002 | F's card tables and training |
| 1,319,003 and 1,319,004 | a second stranger, if there is time |
| 1,319,005 and 1,319,006 | the leaf tables, and which of them are needed |
| 1,319,007 and 1,319,008 | the lab's patch; `big-tree`'s second patch |
| 1,319,009 and 1,319,010 | `big-tree`: the flop's worth, and its patch |
| 1,319,011 and 1,319,012 | the census |
| 1,319,013 and 1,319,014 | the cut patch among the outside bot, and again (part 6) |
| 1,319,015, 1,319,016 and 1,319,017 | the big-raise patch (part 7): its flops' worth, its first training, its second |
| 1,319,018 | four habits against the big-raise patch |
| 1,319,019 and 1,319,020 | the big-raise patch among the outside bot, and again |
| 1,319,021 and 1,319,022 | the match among F, and again |
| 1,319,023 | among copies |
| 1,319,024 | the weak tables, of every patch |
| 1,319,025 and 1,319,026 | among G, and again |
| 1,319,027 and 1,319,028 | the attackers |
| 1,319,029 and 1,319,030 | the judge: among the outside bot, and again (`judge.sh`) |
| 1,319,031 to 1,319,040 | practice and speed, never counted |
| the rest | held |

Block 1,320,001 to 1,320,020, "patch-for-five", for part 8, registered on 26 December before the new file is there:

| Seeds | Use |
| --- | --- |
| 1,320,001 and 1,320,002 | which flops are asked for, and what they are worth |
| 1,320,003 and 1,320,004 | the patch's training; a second one if it is wanted |
| 1,320,005 and 1,320,006 | the weak tables; the copies |
| 1,320,007 and 1,320,008 | among the outside bot, and again |
| 1,320,009 and 1,320,010 | the attacker; under the council |
| 1,320,011 to 1,320,018, and 1,320,019 | the learners' trainings, and the hands that judge them |
| 1,320,020 | practice, never counted |

Block 1,320,141 to 1,320,160, "patch-for-four", for part 11, registered on 28 December: 1,320,140 plus the same numbers as in the table above.

The block was 1,319,851 to 870 until 15:57 UTC and 1,319,901 to 920 until 18:33. Each time other sessions had registered a part of it on main first, so it moved. Practice on lab files used some of those older numbers, never on a real file and never counted.
