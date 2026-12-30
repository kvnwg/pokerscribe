# Mixed tables, the roof: what could the council of the exam win beside strong players?

**Status, 30 December 2026, 08:32 UTC: read to the end, and the roof is low. No lock is built.** Asking nothing of a strong player still in brings no more chips that show: with two weak of five A +1.34 ± 1.36 bb/100 and B +0.68 ± 1.07, with three A +0.08 ± 1.33 and B -3.12 ± 1.64. Five with two errors off was the bar, and none of the four is near it. What holds the two forms down is the **price**, and not the strong player in the hand: with no price at all A would win +12.5 ± 2.2 more with two weak ones and +14.2 ± 2.7 with three, most of it in hands where only weak ones are left. That arm may never be fielded. The way to those chips is the word that nobody at the table is ours (`../alone/SITS_ALONE.md`). Lab files, $0. Seeds: the cards of step 1 (`README.md` here, 1,320,565 to 569). Nothing here adopts anything.

**Like you're five.** At a real table two or three players are weak and the others are strong. Our helper stays quiet as soon as a strong one is in the hand. If it were allowed to talk then too, for free, how many more chips would it bring? That is the roof: no safe helper can bring more than that. If the roof is low, we needn't build anything.

## What is played

Two forms, both in the exam since 02:30 UTC (`../alone/forms.txt`): **A** = `lent-rise-0.02`, **B** = `trim-rise-0.02`.

| Arm | What it is |
| --- | --- |
| A, B | The forms as they are. A's rows are those of `../alone/STRONG_TABLES.md` (m2 and m3), the same cards |
| **A, B, neither asked** (`&guests=0:0`) | The council may act whenever one weak one who has paid (a host) is still in. Of a strong player still in it asks nothing: not to be surely unlike us, and no account. It plays him as our own file. The host's own account and gate are asked as before |
| A, nobody asked for a price (`pays=0.000001&guests=0:0`) | The same, and the hosts pay nothing either. Only the gate for the hosts is left. It tells whether the purse is what holds the roof down, because the price at such a table counts the strong ones as possible copies of us: with three of them 16 times |

**None of the arms with a price of 0 may ever be fielded.**

**Tables:** two and three weak of five beside the third stranger (10 card groups, the one whose notes look like the real strangers'), the five weak kinds with the people and cards of step 1, 40 sessions of 300 hands a kind, so 200 for each number of weak ones. Each changed move is priced by 60 play-outs against the very players at the table. New in the rows: how much of a move's price comes from play-outs in which every strong player is gone when the flop comes (`bb_alone`).

**Mended first:** `guests=` refused every form with `pull=`, and both forms have it. The models are made anew there, and the guests have to be put in again. It is built with a test that fails without it (`engine/crates/council/tests/guests.rs`).

## How it is read, fixed now

Read once for two weak ones, when all 200 sessions are there, and once for three. The five kinds count the same. bb/100, priced, ± one standard error by session.

1. **The roof** of a form at a kind of table is "neither asked" less the same form as it is, on the same cards. **It is clearly above 5 if it is more than 5 with two errors taken off.** That is four figures (A and B, two and three weak ones). Each kind alone is shown, and with 20 of those a high one by luck is to be expected, so none of them decides.
2. **If none of the four is clearly above 5, I stop there** and say what the figures are. No sessions are added after a look.
3. **If one is, which hands bring it** (the moves of "neither asked" less those of the form, by what is known when we move):
   - only weak ones still in;
   - before the flop, the pot between us and weak ones, and every strong one still in has yet to act;
   - before the flop, a strong one has come in;
   - after the flop, a strong one is in.

   And beside it, for the moves before the flop, the part from play-outs in which all the strong ones are gone when the flop comes. **The small lock** (open when the strong ones are out or have yet to act) is worth building if the first two together bring more than 2 with two errors off. If they don't and the roof stands, the big lock would be needed, and the page says so.
4. **Only then** the safest such lock and what a cheat could make of it, on paper.

**Told beside it, and it decides nothing:** the same in chips; in how many hands each is open; the arm in which nobody pays.

**My guess, before the count:** the small part. In step 1, with today's council, moves with a strong one yet to act brought +0.7 ± 0.2 of the +3.2. Unless the bigger purse changes that a lot, the small lock will not be worth it.

## Two weak of five (read once, 03:35 UTC, all 200 sessions)

bb/100, priced, 60,000 hands an arm; the last column is all five kinds counted the same:

| | folk | formula | amateur | learned | gut | **all five** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The roof of A** (neither asked, less A) | +1.9 ± 2.7 | +1.9 ± 1.0 | -0.8 ± 2.0 | -1.4 ± 1.0 | +5.0 ± 5.8 | **+1.34 ± 1.36** |
| **The roof of B** | +0.7 ± 1.9 | +1.7 ± 1.0 | -0.2 ± 1.5 | -1.3 ± 1.0 | +2.5 ± 4.5 | **+0.68 ± 1.07** |
| A with nobody paying, less A | +17.5 ± 5.2 | +17.2 ± 4.6 | +3.7 ± 5.2 | +4.4 ± 2.5 | +19.7 ± 6.5 | **+12.50 ± 2.22** |

In chips: +2.74 ± 1.84, +1.97 ± 1.90 and +13.74 ± 3.31.

| | Over the plain file | Hands open | Beside a guest |
| --- | ---: | ---: | ---: |
| Today's | +3.62 ± 0.83 | 11.2% | |
| A | +4.08 ± 1.28 | 3.1% | |
| B | +3.80 ± 1.15 | 3.0% | |
| A, neither asked | +5.42 ± 1.66 | 15.3% | 13.4% |
| B, neither asked | +4.48 ± 1.48 | 15.7% | 13.7% |
| A, nobody pays | +16.58 ± 2.37 | 76.4% | 66.3% |

**By the rule: neither roof is clearly above 5** (two errors off: -1.4 and -1.5). They are lower than yesterday's roof of today's council (+3.2 ± 0.8, beside another stranger).

**Why so low? The purse, and not the strong one in the hand.** Beside three strangers who may be copies of us a hand costs up to 16 times 0.19, so 3 blinds, and the shared credit keeps back three quarters of the 60 blinds. So a weak one's account rarely covers it: A is open in 3.1% of the hands, today's council, at 4 times 0.06, in 11.2%. Letting the council talk beside a strong player opens 13% of the hands more, and next to nothing is won there (+0.2, +0.1 and -0.3 bb/100 by place).

**Where the arm without a price wins its +12.5** (added after the reading, it decides nothing):

| Only weak ones still in | Before the flop, strong ones only yet to act | Before the flop, a strong one came in | After the flop, a strong one in |
| ---: | ---: | ---: | ---: |
| **+10.4 ± 2.0** | +1.8 ± 0.6 | -0.8 ± 0.7 | +1.1 ± 0.8 |

So even with a free hand everywhere, five parts of six come from hands that need no new lock: the strong ones have folded, and only the price keeps us quiet.

**What this doesn't say:** that a lower price would be safe. The price is what protects us from a cheat who plays weak on purpose, and from paying the same gifts to several councils of ours. This arm shows how much lies behind it, not how much of it can be had.

## Three weak of five (read once, 08:32 UTC, all 200 sessions)

| | folk | formula | amateur | learned | gut | **all five** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The roof of A** (neither asked, less A) | -3.0 ± 3.5 | +0.7 ± 2.4 | -1.9 ± 2.4 | +1.2 ± 1.3 | +3.4 ± 4.4 | **+0.08 ± 1.33** |
| **The roof of B** | -6.4 ± 3.6 | -6.1 ± 2.3 | -3.5 ± 2.3 | -0.6 ± 0.9 | +1.0 ± 6.5 | **-3.12 ± 1.64** |
| A with nobody paying, less A | +19.4 ± 6.9 | +27.6 ± 7.1 | -3.8 ± 6.1 | +8.8 ± 3.8 | +18.9 ± 6.1 | **+14.18 ± 2.74** |

In chips: -0.71 ± 2.74, -0.86 ± 2.18 and +13.93 ± 4.19.

| | Over the plain file | Hands open | Beside a guest |
| --- | ---: | ---: | ---: |
| Today's | +8.16 ± 1.14 | 17.9% | |
| A | +9.40 ± 1.72 | 6.2% | |
| B | +11.14 ± 1.72 | 6.3% | |
| A, neither asked | +9.48 ± 1.62 | 29.5% | 25.0% |
| B, neither asked | +8.02 ± 1.87 | 29.4% | 24.8% |
| A, nobody pays | +23.59 ± 2.91 | 84.0% | 66.0% |

**By the rule: neither roof is clearly above 5** (two errors off: -2.6 and -6.4). With the two of the first half that is none of four, so by rule 2 I stop here: no small lock, no big one.

- **My guess was right about the small lock, and too kind.** Hands in which the strong ones have only yet to act bring -0.8 ± 0.4 for A and -1.1 ± 0.4 for B. Moves after the flop beside a strong one bring +0.9 ± 0.5 and +0.6 ± 0.5.
- **B loses by talking more,** just short of two errors, and most of it in hands with only weak ones in (-2.4 ± 1.4). A likely reason, not tested: moves beside a strong one use up the weak ones' accounts, and then nothing is left for the better hands.
- **The price is what counts, again:** with nobody paying A wins +14.2 ± 2.7 more, +11.1 ± 2.1 of it with only weak ones in. Told that it sits alone, A won +13.16 ± 2.20 over today's bot on the same cards (`../alone/SITS_ALONE.md`), and it needs no new lock.

**Rows:** `roof_rows.tar.xz` here, together with `../alone/strong_rows.tar.xz` (A and B as they are). Unpack both into one folder: `read_roof.py FOLDER m2` and `m3` give these figures to the last digit.
