# Does a search before the flop close the hole at foreign bet sizes? ($0)

**Status (04:55 UTC, 26 December): the patch for the real best file, cut down to pots of two after a big re-raise, passes at the outside bot's tables twice: +0.27 ± 0.06 and +0.31 ± 0.06 bb/100, in both seatings. That is a quarter of what there is to win (1.26). The full patch passed there too, but loses 0.10 ± 0.03 at the weak tables, so it is out. G, F and the attackers are being played (part 6). The search itself doesn't close the hole in the lab (-0.08 ± 0.06).** Work in progress since 25 December 2026. Nothing here adopts a version, and nothing paid is started from here. ± is one standard error.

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

### Under the thinker and the council (point 5)

| Name | Before | Now |
| --- | --- | --- |
| `over:...@patched:FILE\|PATCH` | It opened, but as if the file were a stranger's: another menu of bets (`six-lean`) and a coarser way to read odd sizes | **Works.** It takes the file's own menu. It reads moves, the others' and its own, by the patched answers where the patch answers, and as the file elsewhere |
| `council:FILE?patch=PATCH&...` | Refused | **Works.** The council stands on the patched file: it plays it when it has nothing to say, and it reads the others as copies of it |
| `both:COUNCIL\|SEARCHER` (branch `claude/one-bot-1`) | It took the searcher, but could not give the council the patch, and its check that both stand on one file was skipped | **Works in a trial merge of the two branches** with the small change in `for_one_bot.diff` (the check now asks for the same file, reading and patch). That branch isn't mine, so nothing is changed there |

- **Tests:** `engine/crates/search/tests/patched.rs` (three: how moves are read; the river is solved against the hands that the patched answers leave, and a patch that says what the file says changes nothing; the council stands on it), `tests/council_name.rs` (by name), and in `for_one_bot.diff` one more for `both:`. In the trial merge its own four tests pass too.
- **Tried with the real file:** `both:council:...|over:streets=river...@patched:...` opened and played 60 hands. It played the same hands as the searcher alone, as it should while the council has seen nobody pay.
- **When the branches are merged:** both add a field to `search::agents::Opened` (`patched`, `leaves`); keep both, and let `patched_file` hand on the file's `leaves`. The flop search reads them, and the patch changes nothing after the flop.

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
| 1,319,021 and 1,319,022 | the match among F, and again |
| 1,319,023 | among copies |
| 1,319,024 | the weak tables |
| 1,319,025 and 1,319,026 | among G, and again |
| 1,319,027 and 1,319,028 | the attackers |
| 1,319,029 and 1,319,030 | the judge: among the outside bot, and again (`judge.sh`) |
| 1,319,031 to 1,319,040 | practice and speed, never counted |
| the rest | held |
