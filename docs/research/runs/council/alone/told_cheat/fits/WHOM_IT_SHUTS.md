# Whom does the tighter line shut out, and could they come in without the cheat?

**Status, 1 January 2027, 15:36 UTC: ANSWERED. None of the three remedies keeps the costume out and lets the folk in ([the last reading](#a-and-c-on-equal-terms-read-once-at-1535-utc)); the choice stays between the three lines with their prices ([README.md](README.md)).** Shut out are the loose ones of the folk, by what they do after the flop and by the cards they show ([below](#what-came-out-1-january-0921-utc)); a few of them make up nearly all of the cost at the door. **`gut` is read ([below](#gut-and-the-lock-read-once-at-1440-utc-1-january)): a tighter line costs little more there, but today's own line already takes 68 ± 7 bb/100 at five `gut`.** Before that the plan, as it stood on 31 December, 22:51 UTC: $0, the lab's files, this container, after the weak rounds of [README.md](README.md) (about midnight, or about 01:15 UTC if their errors ask for 16 rounds more). For the owner's choice between 10 + 0.2, 0.15 and 0.1.

**Like you're five:** the door asks "do you play like any weak player I know?" The robot knows four sorts. Some real people play like none of the four, so a stricter door sends them away, and we lose their money. Who are they? And if the robot gets to know a fifth sort, or allows each sort the slips that are natural to it, do they come in, and does the man in the costume stay out?

**Known before the plan** (both from the pages before): at the folk 10 + 0.1 shuts us out in 4.2% of the hands in which `next` is open, 27% of the players that are let in today are over it; in the exam's new form its cost there is +2.3 ± 1.3 bb/100, so it isn't shown that there is one.

## 1. Whom does it shut out?

The same evenings again: the open folk of 1,317,841, 849 and 859 (48 of the new form, 64 of `next`), the same cards, so the same hands to the last chip, and the price of every decision is there already. New is a silent reader in the chair ([`shut.rs`](shut.rs), from `tighter.rs`; it makes the moves that the rows say): after each hand it writes down for each player and each of our kinds how many bits his moves and his shown cards cost that kind above what it expected, and the spread that the kind itself expects. Then:

- **How surprised is the kind that fits best,** after 30, 100, 200 and 300 hands: the folk beside the `formula`, `amateur` and `learned` tables, and beside **our kinds' own people** (fresh practice players of each of the four makers, cards 1,322,411, 16 evenings each, our plain file in the chair). The last is the floor: so much surprise somebody brings who really is of the kind.
- **What surprises:** moves before the flop, moves after it, or cards shown.
- **Which people:** loose or tight, wild or tame (thirds by what they did that evening), "solid" or not by the folk's own label; how many of the 5 a table; and whether a few people make most of the cost.

## 2. Would a remedy let them in?

Three remedies, no others. Each only changes what the line counts; the council's moves stay as they are.

- **A, one more nameless kind:** the council's own single people (the letter P, 200 of them, learned from five other sites, built on 25 December and in no council since) count in the least of the sums, now of five. They are asked for nothing else.
- **B, a floor for each kind:** from each kind's sum goes, hand by hand, what the kind's own people cost it (the mean of section 1).
- **C, each kind's own spread:** the line allows `FREE` and z times the spread that the kind itself expected of this player, instead of so many bits a hand. Who acts more often may surprise more.

**On equal terms:** each remedy's line is set so that it is open to the costume in as many hands as 10 + 0.1 is, by the rows that are there (the 352 evenings beside `second`, 22%). A and C need two numbers more of him than the rows have, so 40 of those evenings play again with the silent reader, but only for a remedy that does well enough at the folk by a line set for the folk alone (as many of their hands let in as today's 10 + 0.2 lets in, and the weak kinds with them).

**What is counted (21:35 UTC, before the first figure).** A "hand" in the rule is a hand and a player in it: is he over the line when the hand begins, by the sums alone (whether the account would open the door as well is left out, the same for every line). A line's share "given back" is what it shuts less than 10 + 0.1, over what 10 + 0.1 shuts more than 10 + 0.2; whom a remedy shuts newly counts against it. The costume is under today's line in 56% of his hands so counted and under 10 + 0.1 in 28% (with the account the door was open in 47% and 22%): that is known from the sums of this afternoon, and each remedy is set to the 28%. The programs were tried on practice evenings only ([`shut.sh`](shut.sh), [`shut.py`](shut.py)); `shut.py same` checks that every evening played again is the priced one, by its sums, its decisions and what the two lines cost on it.

## 3. `gut` and the lock (the manager's word, 22:49 UTC)

`gut` is a kind of weak player written blind, by feeling, unlike our models on purpose. [`../upper/README.md`](https://github.com/kvnwg/pokerscribe/blob/main/docs/research/runs/council/alone/told_cheat/upper/README.md) on main counted that today's 10 + 0.2 shuts the told door in 41% of his hands and 10 + 0.1 in 50% (the folk 15% and 27%, the exam's three kinds 0 to 3%). What that costs in bb/100 was never played, and no exam would see it.

**The tables,** 64 evenings of 300 hands each, `next` in our chair (deals=1, margin=1):

| Table | People | Cards |
|---|---|---|
| five `gut` | 1,317,354, tables 9100 to 9163, never seated before | 1,322,412 |
| one `gut` among four strong strangers, `second` and `small` by turns | the first of 1,317,354, tables 9200 to 9263 | 1,322,413 |
| one of the open folk among the same strangers | the first of 1,317,841, 849, 859, tables 9200 to 9263 | 1,322,414 |

Five of the folk are there already (the 64 evenings of `next`). **One chair gives all lines:** it leads with a line that shuts nobody out (`fits=100:100&trust=100:100`, so everybody's sums are counted), and every move that isn't our file's is priced as before, 1,000 deals, our file playing on. A line takes the prices of the decisions that it shuts. So "no line", 10 + 0.2, 0.15 and 0.1 come from the same hands.

**The door's lock and the plan's lock move together** (the manager's reminder, 23:33 UTC; until then this chair had only the door's lock off). `trust=` is the plan's own lock, by the same count of the same players. At today's bot both stand at 10 + 0.2. With "no line" both are off.

**Corrected 00:04 UTC, 1 January, before any figure: I had written that a tighter door shuts before the plan's lock is asked, so that the door's lock is all there is to price. That is wrong.** The practice check with live councils failed on it and showed why: the council has a second door, the untold one (`rise=0.02`), which has no lock, and it is open at most of our decisions. Who is over the line there still gets the council, only without its plan. So a line takes two things, and the ruler now prices both: at a decision where the told door alone is open, all that our move is worth over the file's; where the untold one is open too, what the council with its plan is worth over the council without it (`bare=` in [`tighter.rs`](tighter.rs), on the same 1,000 deals). And there are **two versions of a tighter line**:

- **both locks** (`fits=` and `trust=` at 10 + 0.15 or 0.1): what the manager asked for, and what the rule below is read on;
- **the door's lock alone** (the plan's stays at 10 + 0.2): the cheaper one; that is what the costume's sums and live evenings in [README.md](README.md) really had, and what the figures there priced so far. Beside it, by the same rule.

**And who plays on in the prices (00:47 UTC, 1 January, before any figure at `gut`).** Until now our plain file played on after every priced move. That undervalues a planned move, and with a first reading of `next` it made "both locks" look like a gain ([README.md](README.md), "`next` priced again": void). So everything over 10 + 0.1 is priced anew from the rows with a council of the tighter line playing on (`gut.sh on`, 100 deals), here too, and only that is read.

How often the second thing happens (counted on the rows, no price looked at): in the exam's new form, of all our decisions at which the council is open, 10 + 0.1 takes the plan in 6%, 22% and 14% more than today's at `formula`, `amateur` and `learned`, and in 24% more at the folk; 10 + 0.15 in 2%, 8%, 4% and 10%. Practice evenings (1,317,355, cards 1,322,440, 200 hands each) with live councils at 10 + 0.2, 0.15 and 0.1, both locks moved together, sat behind the chair: at all 742 decisions of two evenings of five `gut` and one of `gut` among strangers they were open, and moved, as the ruler says.

**How many evenings** (23:33 UTC, before the first): after 64 of each only the errors are shown (`tighter.py gut GUT errors`). They must tell 3 from 5, that is 2 bb/100 at 2.5 errors: **0.8 or less** for what each tighter line costs more than today's, in both versions, at both `gut` tables. If one is larger, the number is fixed then, before any figure is seen: 64 times (error / 0.8) squared, up to the next 32, at most 256 evenings.

**The errors at 64 evenings, 13:54 UTC, 1 January, no figure seen:** what a tighter line costs more than today's, at five `gut` ± 0.53 (10 + 0.15, the door alone), 0.58 (10 + 0.1), 0.62 and 0.78 (both locks); at one `gut` among strangers ± 0.56, **1.12**, 0.56 and **1.12**. So five `gut` stay at 64 evenings, and the mixed table is played to **128** (64 times (1.12 / 0.8) squared is 125). Only the table whose error is over the mark gets more; the rule hadn't said that, and it is fixed here before the reading. The folk's mixed table isn't in the rule and stays at 64.

**New in the ruler** ([`tighter.rs`](tighter.rs)): what `gut` and a stranger can hold by their own ways, and how they play on. The stranger's file gives its chances for each hand. `gut` has no such table: for each hand that he could hold, eight heads of his picture the hand as he would (his mood of this evening is his real one), and each head counts by the chance that it had made the moves he made. The head that is drawn plays on with its pictures. The sizes of his raises say nothing in it (for the folk neither). It passed its test at practice tables before any counted evening (1,317,355, cards 1,322,440, 23:03 UTC, `tighter check`): in 3,600 hands of five `gut` all 42,953 moves came out the same again from a copy of the player, and at 3,806 looks at our decisions after the flop his true hand beat 0.010 ± 0.005 more of all hands than the ruler expected (0 to 1), and had the weight that it should have (-0.0001 ± 0.0001). `gut` himself plays as before the patch ([`gut.patch`](gut.patch)): the same figures at 60 tables, his 10 tests pass.

**`gut` is a judge:** nothing is chosen or set on him, and he is read once, when all 128 of his evenings are there.

**A flaw found on the way, 22:55 UTC: the folk have moods, and the ruler forgot them.** The folk's network also hears how the evening has gone for the player. The ruler asked it as if every hand were the first. Our moves at the table were right, and the three other kinds have no moods (their old rows come out again to the last digit). But every price at the folk so far is a little off, by how much nobody knows yet: here the 64 evenings of `next` and the first 16 rounds of the new form. All of them are priced again from their rows with the right moods ([`gut.sh`](gut.sh) `again`, an hour with the council without its plan, for all four kinds; nothing is thought through again) **before** the braver form is read. The same line stands in `rest/more_planning/more_price.rs` on main, from which this ruler comes.

**The rule** (the manager's, made exact here before the first figure), for each of the two tighter lines, on what it costs **more than today's 10 + 0.2**, at the worse of the two `gut` tables:

- under 3 bb/100 **and** its upper end (two errors) under 6: it may be offered to the owner as "costs little";
- over 5 by 2.5 errors: `gut` speaks against it;
- else: "`gut` doesn't say", with the figure.

What today's line costs at `gut` against no line stands beside it: that is a price we already pay, and nobody has seen it.

**The exam's new form** (deals=2, margin=0.7) can't be had from the same prices, because it goes another way through the hands. It would be a leader of its own at five `gut`, 64 evenings more, about an hour and a half. It is played last, if the night has room.

**The remedies of section 2 are held against `gut` too:** one that saves the folk and still shuts `gut` out isn't one. The same measure as at the folk: at least half of the hands of `gut` that 10 + 0.1 shuts and 10 + 0.2 doesn't come back, by the silent reader on the 64 evenings of five, read once with the check people.

## What came out (1 January, 09:21 UTC)

**Like you're five:** the door sends away the players who join in all the time. They play wilder after the flop than any player the robot knows, and when they show their cards it is often something nobody expected. The quiet ones get in at any line.

Every evening played again is the priced one: the same decisions, and every one on the same side of each line (256 evenings; the first check stopped at 20 decisions of somebody who stood on a line to the fourth digit, and is exact now). Prices: the new form, the council playing on.

**How far over is how many?** Share of hands x players over the line when the hand begins:

| | 10 + 0.2 | 10 + 0.15 | 10 + 0.1 |
|---|---:|---:|---:|
| the folk (48 evenings) | 13.2 ± 2.0% | 18.3 ± 2.2% | 25.8 ± 2.3% |
| `formula` | 0.1% | 0.9% | 2.5% |
| `amateur` | 2.0% | 5.2% | 11.3% |
| `learned` | 2.1% | 4.6% | 9.7% |
| our kinds' own people: G, T, D, R | 3.7, 0.8, 0.1, 1.5% | 6.5, 1.8, 0.7, 3.7% | 13.1, 5.2, 1.9, 8.5% |

10 + 0.1 would even send away real people of our kind G in one hand of eight.

**What surprises:** bits in 100 hands over what the kind that fits best expected: the folk's moves before the flop -0.8 ± 0.7, their moves after it **+3.6 ± 0.4**, the cards they show **+3.1 ± 0.4**. So not how they choose their hands, but what they do with them later.

**Which people** (240 of the folk; what the lines lose by them, bb/100 of an evening):

| | hands over 10 + 0.1 | 10 + 0.15, door alone | 10 + 0.1, door alone | 10 + 0.15, both locks | 10 + 0.1, both locks |
|---|---:|---:|---:|---:|---:|
| the tight third (in 21% of the hands) | 4.8% | +0.08 | -0.23 | +0.33 | -0.09 |
| the middle (32%) | 21.7% | +0.57 | +0.60 | +0.88 | +2.44 |
| **the loose third (50%)** | **49.8%** | **+1.21** | **+1.42** | **+3.18** | **+5.11** |

Wild or tame matters little. 45% of the people are never over 10 + 0.1; the tenth with the most have 35% of all such hands. Five of the 240 people make 1.6 of the 1.8 bb/100 that 10 + 0.1 costs by the door alone, so that figure hangs on a handful. (These are the first 48 evenings; over all 96 the lines cost the folk less: 0.9 and 1.2, [README.md](README.md).)

**The remedies,** on the same 48 evenings:

| | the folk shut out | given back | costs at the folk, door alone | `formula`, `amateur`, `learned` shut out |
|---|---:|---:|---:|---:|
| 10 + 0.2, today | 13.2% | | | 0.1, 2.0, 2.1% |
| 10 + 0.1 | 25.8% | | 1.8 ± 0.9 | 2.5, 11.3, 9.7% |
| **B,** floors, at 10 + 0.149 (the costume under it as often as under 10 + 0.1: 26%) | 23.2% | **21%** | 2.1 ± 0.9 | 1.0, 6.3, 6.2% |
| **A,** five kinds, at 10 + 0.11 (set on the folk) | 13.3% | 99% | 0.5 ± 0.4 | 2.1, 9.2, 7.9% |
| **C,** 10 + 2.0 spreads (set on the folk) | 13.4% | 98% | 0.6 ± 0.3 | 0.4, 3.5, 2.6% |

- **B is out:** it gives back a fifth, and half was asked for. (Corrected 14:47 UTC. I had written 10 + 0.159 and a third: the rows of the costume hold his sums as they run, also below 0, and I had held those against the line; the lock's own sums never fall below 0. By the lock's sums he is under today's line in 54% of his hands and under 10 + 0.1 in 26%, not 56% and 28%. Nothing else in the table hangs on it.) A kind's own people hardly cost it anything in the mean (-0.05 to 0.00 bits a hand), so there is nothing to take off. What grows is the scatter, and that is C's idea.
- **A and C are set on the folk here,** so "given back" says nothing yet; it says that there is a line at which they let the folk in and the weak kinds with them (condition 2 holds for both, for C with much room). **What decides is the costume.** Next: 40 of his evenings beside `second` with the silent reader in our chair, for the two numbers that his rows don't have. Then each of them gets the line under which he is as often as under 10 + 0.1 (26% of his hands), and only that line's figures at the folk count.

**The evenings are the right ones:** in the first 1,978 hands his sums were those of the old rows to 0.001 bits. **How that is read (09:24 UTC, before the first of those evenings):** the first 40 of the 352 evenings are played again, the same cards and the same council, now with the silent reader and its five kinds behind our chair ([`reads.patch`](reads.patch) for the costume's program). His sums have to be those of the old rows to 0.01 bits in every hand, or nothing is read. Then, on these 40, A gets the largest rate and C the most spreads at which he is under the line in no more of his hands than under 10 + 0.1 on the same 40, and `shut.py equal` says once what these two lines do at the folk and at the weak kinds. Condition 1 and 2 are read there. Whoever fails is out. Whoever passes still owes condition 3, the best costume for the new rule, and condition 4, `gut`.

## A and C on equal terms, read once at 15:35 UTC

40 evenings of the costume beside `second`, played again with the silent reader; his sums are those of the old rows to 0.001 bits in all 12,000 hands. On them he is under today's line in 58% of his hands and under 10 + 0.1 in 32.1%. Each remedy gets the line under which he is just as often.

| | the folk shut out | given back (at least 50% asked) | costs at the folk, door alone, bb/100 | `formula`, `amateur`, `learned` shut out (at most half a point over 10 + 0.1) |
|---|---:|---:|---:|---:|
| 10 + 0.1 | 25.8% | | 1.8 ± 0.9 | 2.5, 11.3, 9.7% |
| **A,** five kinds, 10 + 0.064 | 21.0 ± 1.9% | **38%**, 1.6 errors over a quarter | 0.9 ± 0.5 | **5.2, 17.2, 16.0%** |
| **C,** 10 + 1.12 spreads | 23.8 ± 2.1% | **16%** | 2.0 ± 0.9 | 2.4, 11.4, 9.2% |

- **Both are out,** A by both conditions, C by the first. With B all three are. By the rule the answer is no.
- **Why A fails:** a fifth kind lets him in as well. Under 10 + 0.1 he is then in 46% of his hands instead of 32%, as often as under 10 + 0.15 today. To keep him out the line has to go down to 0.064, and that one shuts out our own weak kinds.
- **Why C fails:** I had thought that a player acting a lot surprises by mere scatter, while the costume drifts. Both drift. At the end his sum is 65 bits, 3.5 times what the kind itself expects to scatter; and one in ten of the folk ends over 83 bits, further than he does on average.
- **So the folk who are shut out look to this lock just like the man in the costume:** they, too, aren't quite what any of our kinds would be. None of these three ways of counting surprise tells the two apart. Whether another one could, I don't know.
- As no remedy passed, the check people of 1,317,853 and `gut` weren't looked at for any of them. They stay fresh.

## `gut` and the lock, read once at 14:40 UTC, 1 January

**Like you're five:** `gut` plays like nobody the robot knows, and he loses a lot of money. The robot could win it. But the lock says "I don't know you, so I take no risk with you", and so most of that money stays on the table. Making the lock a little tighter hardly changes that: it is shut for him already.

64 evenings of five `gut`, 128 of one among four strong strangers, 64 of one of the folk among the same strangers; today's bot (`next`, deals=1, margin=1), the lab's file, bb/100 ± one standard error, the council playing on in the prices.

| | five `gut` | one `gut` among strangers | one of the folk among strangers |
|---|---:|---:|---:|
| without any lock we win over our plain file | +159.0 ± 13.1 | +19.2 ± 2.7 | +9.1 ± 1.4 |
| **today's line, 10 + 0.2, takes of that** | **68.0 ± 7.0** | **13.1 ± 2.2** | 1.7 ± 0.8 |
| ... the door's lock (`fits=`) | 12.3 ± 2.1 | 11.0 ± 1.9 | 1.8 ± 0.8 |
| ... the plan's lock (`trust=`) | **55.7 ± 6.4** | 2.2 ± 0.6 | -0.1 ± 0.1 |
| 10 + 0.15, the door alone, takes more than today's | +0.6 ± 0.5 | +1.0 ± 0.4 | +0.5 ± 0.4 |
| 10 + 0.15, both locks | +1.4 ± 0.6 | +1.1 ± 0.4 | +0.5 ± 0.4 |
| 10 + 0.1, the door alone | +0.8 ± 0.6 | +1.7 ± 0.6 | +1.4 ± 0.5 |
| 10 + 0.1, both locks | +2.6 ± 0.8 | +1.7 ± 0.6 | +1.4 ± 0.5 |

- **By the rule every one of the four "costs little":** at the worse of the two `gut` tables 0.6 to 2.6 more than today's, and the upper end is at most 4.1 (6 allowed). `gut` doesn't speak against the tighter line.
- **The large figure is the one that was never asked for: today's line itself.** At five `gut` it shuts us out in 14% of the hands in which we would be open and takes the plan in 73%; together 68 ± 7 bb/100, more than two fifths of all that there is to win. Among strangers it takes two thirds. It differs much from evening to evening (one in ten costs less than 7, one in ten more than 143 at five `gut`).
- **It fits what was known:** `exam/told/PLANNING.md` on main has the plan without a lock worth +62.5 ± 13.0 at five `gut` on the real file. The lock takes nearly all of that away again.
- **No exam sees this.** At the exam's three weak kinds the same line takes almost nothing, because the council's kinds were made to look like them. Somebody in the world who plays like none of our kinds is rather like `gut`.
- **What it can't say:** whether the lock is worth its price. That is what it keeps from the cheats, and it isn't measured here. `gut` is one way to play, written by feeling, and no proof of how many people are like him. The open folk, made from real hands, lose 13% of their hands to the line and not 41%. The lab's file, not the real one.
- The new form (deals=2, margin=0.7) at `gut` wasn't played; with more at stake in each move its price can hardly be smaller.

**For the owner,** beside the prices in [README.md](README.md): `gut` is no reason against 10 + 0.15. But if the lock is ever looked at again, the plan's lock is where the money is, and the question is whether it can let strangers in without the costume. Remedies A and C were to be read on that too, but they let the costume in (above), so they weren't.

## By the way: what the lock on both doors would cost (15:37 UTC, no rule, nobody asked for it here)

Main has a new word since noon, `lock=both` ([`../friends/README.md`](https://github.com/kvnwg/pokerscribe/blob/main/docs/research/runs/council/alone/told_cheat/friends/README.md), off): whoever none of our kinds explains finds the untold door shut as well. Its price is being measured on the real file with a rule of its own. These rows have it already for the lab's file: a hand over 10 + 0.2 is then our file's to the end, so our file plays on in the prices, as it should (`tighter.py both`). What it costs **more than the same council without the word,** bb/100:

| | today's bot | the exam's new form |
|---|---:|---:|
| `formula`, `amateur`, `learned` | +0.03 ± 0.02, +0.3 ± 0.5, +2.5 ± 0.8 | +0.2 ± 0.1, +0.4 ± 0.2, +1.5 ± 0.4 |
| **the three kinds** | +1.0 ± 0.3 | +0.7 ± 0.2 |
| **five of the open folk** | **+10.9 ± 2.6** | **+10.6 ± 1.8** |
| **five `gut`** | **+66.9 ± 9.3**, on top of the 68 that today's line takes | not played |
| one `gut`, one of the folk among strangers | +2.2 ± 1.0, 0.0 ± 0.1 | not played |

So it is cheap at the exam's three kinds and dear at everybody else: it takes a fifth of what the new form wins over our file at the folk, and with it only about a seventh of what could be won at five `gut` is left. I read these after the question came up, without a rule set before; the test on the real file decides, not this.

## The rule

**A remedy is worth building** if, on these equal terms,

1. it gives us back at least **half** of the hands at the folk that 10 + 0.1 shuts and 10 + 0.2 doesn't, with 2.5 errors over the evenings above a quarter, **and** at least half at people who were looked at for nothing here (1,317,853, 32 evenings on the cards 1,322,410, read once at the very end);
2. it doesn't shut us out at the three weak kinds in more hands than 10 + 0.1 does, by more than half a point of the hundred;
3. the cheat, who knows of it, keeps at most 0.5 bb/100 more than at 10 + 0.1 with **the best costume for the new rule**: by the backwards sum over the old 13 costumes for B and C; for A he has to be given a costume of the fifth kind first, and it has to be played (D's settings, 40 evenings);
4. it gives back at least half at `gut` as well (section 3).

If none passes, the answer is no and the choice stays between the three lines with their prices. If one passes it is a proposal, not a version: it would be a new word of the engine, off unless asked for, and would need its own cheats on the real file. What it is worth in bb/100 stands beside the rule, because the errors of the prices are too big to decide on.

**What speaks against A from the start:** the folk's people come from the same sort of network as the letter P's, only from other hands, so the folk is kind to it. A yes for A here is weaker than a yes for B or C, and the honest test would be people from another maker. The folk's sealed people are never played.

**Order and time:** building tonight beside the weak rounds. Then, after them, four evenings at a time: the silent reader for "whom" (about an hour), the three tables of section 3 (about three hours), the readings of A and B, `gut` and the check people last, then C and the cheat's side of whatever is left. "Whom" at about 02:30 UTC, `gut` and the lock at about 05:30, the rest as far as the morning goes. If the braver form's price at the folk turns out to be 1 or less for both lines, section 1 is still read, and section 2 only by the hands, with that said on top.
