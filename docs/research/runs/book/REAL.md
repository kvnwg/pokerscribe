# The book before the flop with the real files

**Plan, 1 January 2027, 04:13 UTC, before anything here is made or played. $0.** Why: one move at a time, the move with the largest mean lead over our five files wins +3.18 ± 0.14 bb/100 at the three strangers' tables ([`../strong_map/BEFORE.md`](../strong_map/BEFORE.md)). Here that becomes a list beside our best bot's own file `five`, and the list is judged in whole hands and by what somebody wins who knows it. The lab asks the same with its own files ([README.md](README.md)); this page doesn't wait for it.

**Like you're five.** Our bot learned its first moves by heart, playing only against copies of itself. Four friends with other books know better what strangers do. We write their advice into a small extra page. Then we look at two things: does the page win at strangers' tables, and could a mean player who has read the page take money from us?

## What came out

**Read once, 1 January 2027, 17:45:19 UTC: one page can go on, the lean with half the trust.** Whole hands, a million at each stranger's table, two million for whoever learns to beat five of us, bb/100:

| Page | Outside bot | `second` | `small` | **W** | **X**, what he wins more from the page | |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| asked | +0.60 ± 0.06 | +4.98 ± 0.06 | +5.80 ± 0.06 | +3.79 ± 0.03 | +41.4 ± 1.4 in the try | no |
| asked-raised | +1.26 ± 0.04 | +3.54 ± 0.05 | +3.85 ± 0.05 | +2.88 ± 0.03 | the same | no |
| asked-quarter | +0.99 ± 0.02 | +2.66 ± 0.02 | +2.30 ± 0.02 | +1.98 ± 0.01 | +37.43 ± 0.38 | no |
| equal1 | +0.49 ± 0.05 | +3.80 ± 0.05 | +4.15 ± 0.05 | +2.81 ± 0.03 | +42.71 ± 0.37 | no |
| equal3 | +0.49 ± 0.05 | +3.58 ± 0.04 | +3.82 ± 0.05 | +2.63 ± 0.03 | +32.38 ± 0.34 | no |
| equal10 | +0.51 ± 0.04 | +2.88 ± 0.04 | +3.16 ± 0.04 | +2.19 ± 0.02 | +18.71 ± 0.27 | no |
| lean 0.9 | +0.79 ± 0.06 | +6.07 ± 0.06 | +6.66 ± 0.06 | +4.51 ± 0.04 | +13.17 ± 0.23 | no |
| lean 0.75 | +0.21 ± 0.05 | +3.15 ± 0.05 | +3.96 ± 0.05 | +2.44 ± 0.03 | +4.26 ± 0.17 | no |
| lean 0.75, second training | +0.23 ± 0.05 | +3.21 ± 0.05 | +4.00 ± 0.05 | +2.48 ± 0.03 | +4.10 ± 0.16 | no |
| **lean 0.5** | +0.24 ± 0.04 | +1.63 ± 0.04 | +2.19 ± 0.04 | **+1.35 ± 0.02** | **+1.82 ± 0.13** | **goes on** |

- **All pages win more than +1.0, and only X decides.** A page that asks is a gift for somebody who learns it, equal moves or not: he takes 19 to 43 from five of us. A page that leans holds him down, and the more trust, the more he gets: 1.8, 4.2, 13.2.
- **The luck of a training is small:** 0.75 from another seed gives W +0.04 ± 0.04 and X within an error of the same. Lean 0.5 is now trained a second time too, as the rule wants it (seed 1,323,606, machine 18).
- **Expected:** lean 0.75 would go on with an X under 1. Wrong: its X is 4.
- **At the outside bot's table nearly nothing is won** (+0.24). Most of it is won from `second` and `small`, and how much of that is big re-raises that they never learned to answer is counted next (`book-lean50-s`).
- **Then, by rule line 4, the whole bot with the page.** It isn't in the next exam: the page lies on one machine, and the owner's word on its locked copy is open.

## The pages that are made

Our file is `five`; the friends are `near`, `elder`, `other`, `coarse` and `five` itself, each with the same say. Nobody at whose table a page is judged is a friend.

| | How it is made |
| --- | --- |
| **asked** | the move with the largest mean lead, wherever it leads (`book ask`); never an all-in |
| **asked-raised** | the same, only where somebody has raised |
| **asked-quarter** | the same as asked-raised, only where the mean lead is a quarter of a blind or more |
| **lean 0.9, 0.75, 0.5** | practised: each of the others is one of the five files with this chance, and else somebody who learns to beat us and knows our chair (`book lean`) |

After the flop our file plays on as it is. The mend for very big raises stays in front of the page.

## What is measured

- **W**, whole hands: our file with the page, alone among five of the outside bot, of `second` and of `small`, who bet their own sizes, less our file without it on the same cards (`book table`, all 169 starting hands at once). The three tables count alike.
- **X**, the price: somebody who begins as our file learns to beat five of ours who play the page; the same against five of the plain file; X is what he wins more from the page (`book attack`, the same deals for all). Beside it, as a look, one of ours alone whose chair he knows.
- Both for all pages on the same cards, so that they can be held against each other.

## The rule

1. **A page can go on** if W is over 0 by 2.5 errors and at least +1.0, behind by 2 errors at no table, and X plus 2 errors is at most +2.5. That is half of what a new plain file may lose to the hole check (BR6, at most 5 more than from R+), because the rest of the bot needs some of it.
2. **Of those that can, the largest W goes on.** Within one error of it the one with the smaller X.
3. If none can because of X alone, the lean with the smallest X is trained again with less trust (0.25), once. If none has W of +1.0, the page is dropped, and +3.18 was the gain of single moves that don't add up.
4. **Then the whole bot.** The thinking bot plays the page itself and goes on reading everybody else by the plain file, because the strangers haven't got our page (`book=` in the searcher's name; read with the page, they would be taken for somebody else). Whole evenings beside the next version's form at the four strong tables: it goes into the exam's bot if it is ahead by 2.5 errors and nowhere behind by 2. At the three weak kinds, with the council in front, less 2 errors over -0.5.
5. fcpa6 is asked with the page as with everything new ([`../lean_on_several/ATTACKER.md`](../lean_on_several/ATTACKER.md)).

**The luck of one training:** the lean that goes on is trained a second time from another seed before the exam; if its W is more than 3 errors lower, the lower figure counts.

**What I expect:** asked about +2.5 with an X of 4 or more, so that it fails; the leans +1.5 to +2.5 with an X under 1; lean 0.75 goes on.

**What it can't say:** he who learns to beat us changes only his play before the flop and only bets our sizes, so X is the least that somebody can win. The strangers' tables are three, and we have looked at them before; the exam is fresh.

## Sizes, seeds and machines (05:32 UTC, after the try; the leans changed at 05:50 UTC, both before the first counted hand)

**The try** (machine 18, 04:08 to 04:57 UTC, practice seeds, nothing counts): about 38,600 rounds a second on 4 threads and 10.3 GB of the program's own memory, so one a machine. In whole hands among the five files themselves the page of 15 minutes of asking won +1.71 ± 0.23 bb/100, asked-raised +0.96 ± 0.18, a lean (0.5) of 25 minutes +0.67 ± 0.15. Somebody who learned for only 200,000 rounds won 41.4 ± 1.4 bb/100 more from five of that asked-raised than from five of the file. The lab's practice says the same with its own files: 35.0 ± 0.4 more from five who ask, 1.0 ± 0.1 from five who lean (0.5). **So the asking pages are made to know what they win, and nobody expects one of them to go on; what has to be found is how far a page may lean.** That is why lean 1 (nobody free, so as open as the asking) gives its place to lean 0.9, and only 0.75 is trained twice.

| What | How much | Seed | Machine |
| --- | --- | --- | --- |
| asked, asked-raised, asked-quarter | 20 minutes a friend, 25 to 60 million rounds each | 1,323,601 | 18 |
| lean 0.75 (`lean75`) | 4 hours, about 550 million rounds | 1,323,602 | 16 |
| lean 0.5 (`lean50`) | 4 hours | 1,323,603 | 17 |
| lean 0.9 (`lean90`) | 4 hours | 1,323,604 | 10 |
| lean 0.75 once more (`lean75b`) | 4 hours | 1,323,605 | 18, after the asking |
| **X** | 40 million rounds of learning against each play, always from the same deals, then 2,000,000 hands | 1,323,610 | where the page was made |
| **W** | 1,000,000 hands a table | 1,323,611 (the outside bot), 612 (`second`), 613 (`small`) | the same |
| a look: what each lean wins among the five files after one, two, three and four hours | 200,000 hands | 1,323,614 | the same |

1,323,606 and 1,323,607 are kept (607 for the lean with 0.25), 620 to 629 for the whole evenings, 636 to 640 are practice. The second training of 0.75 starts at once and not only when 0.75 has won: it saves a night. It is the check of the rule's last line, never a second chance: the **first** is the page that is judged. If another lean than 0.75 goes on, it is trained a second time then.

Every machine plays the plain file too, in the attack and at the tables, on the same cards. Its rows have to be the same on all machines at the tables (nothing is learned there), and what somebody wins from five of the plain file has to agree within 3 errors; else nothing is read until somebody knows why.

**How the leans learn (06:19 UTC, before their first hand):** `--trust 10000 --late 1`, the program of claude/mixed-pots-1 at e002d5dc9. Somebody's mean at a place counts against 10,000 made-up rounds of the file, and later rounds weigh more in the average. Chosen there with lab files up to 24 million rounds: `--late 1` was better in all six pairs (+0.46, +0.51, +0.47 against +0.33, +0.42, +0.41 among the five mates, for a trust of 3,000, 10,000 and 30,000). Two guesses are in it: that 10,000 is still right at 500 million rounds (the trend speaks against more), and that later weights don't make a page more open to somebody who knows it. The second is what X measures.

The jobs are [`../queue/jobs/book.sh`](../queue/jobs/book.sh), the program is `book` of claude/mixed-pots-1. Read once, when all four machines are through: `real_read.py` beside this page.

**07:46 UTC, before any figure of this page was read: three pages more, and two that nobody attacks again.** [EQUALS.md](../lean_on_several/EQUALS.md) says why: in the rows of BEFORE.md, which are read, most of what asking wins is left if only moves count that our file makes itself now and then with the hand (+2.49 ± 0.11 of +3.18 from once in 100 on, +2.38 from 3, +1.98 from 10). To the file those moves are worth about the same, so they ought to cost less against somebody who knows the page. `equal1`, `equal3` and `equal10` are made from the same sums as asked (`--among`, no new hand), on machine 18, and stand under the same rule: W and X on the same cards. **Asked and asked-raised aren't attacked with 40 million rounds:** in the try somebody who had learned for only 200,000 won 41.4 ± 1.4 more from five of asked-raised, which is a part of asked. They can't come under +2.5, and the hour goes to the new pages. Their W is still played. What I expect: equal3 with a W of +1.5 and an X of 3 to 8, so that it fails by X too and a lean goes on; then what a lean and the choice among equals bring together is the next question.

**07:15 UTC, before any figure of this page was read:** machine 17 was in the middle of a three-hour job when its line for the lean with half the chance came, so that page will be two hours later than the others. If it isn't there when the other three machines are through, they are read without it (`without=lean50`), and the whole evenings don't wait. When it comes it is read by the same rule, once, and takes the place of the page that went on only if it would have gone on in its stead.

**08:41 UTC, before any figure of this page was read: what wins there, and the choice among the pages.** claude/next-tree-1 has split the rows of BEFORE.md and its own by the size of the move ([HELPS.md](../strong_map/library/HELPS.md#where-the-lead-before-the-flop-comes-from)): of the +2.78 ± 0.13 that asking wins when facing a raise, **+1.88 ± 0.10 are big re-raises** (a third bet of more than 3.3 times the raise before it, a fourth of more than 2.3 times), and the strangers of our three tables never learned an answer to those sizes. Against files that know them nothing of it is left (+0.03 ± 0.10, +0.13 ± 0.10). The rest, +0.91 ± 0.08, and the whole of what is left once only our file's own moves count from 3 in 100 on, +1.00 ± 0.07, isn't about sizes. A good player knows an answer to any size, so W flatters a page that re-raises big. Two things follow:

- **Each page's lead, one move at a time at the three tables, is split into big re-raises and the rest** (`sizes` in [the job](../queue/jobs/book.sh), new cards: 1,323,616 to 618), and both shares stand beside its W.
- **Rule line 2 is changed:** of the pages that can go on, the one with the largest W **without the share of the big re-raises** goes on; within one error the one with the smaller X. Line 1 stays as it is.

What is said about the strength of a page against real strong players is its W without that share, never the whole.
