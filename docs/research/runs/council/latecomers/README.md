# Latecomers: what is our best bot worth where people come and go?

**Status, 31 December 2026, 23:55 UTC: the plan and the rules, before the first counted hand; the kit for the machines is tried ([`play.sh`](play.sh), [`share.py`](share.py), [`read.py`](read.py), the start text [`START.md`](START.md)).** $0, free machines and one container. It adopts nothing. **The cheat is read (1 January 2027, 01:33 UTC; section 4):** with the word somebody who comes back under a new name after every strike keeps +4.3 ± 0.5 bb/100 of their hands (at most +7.3), from today's bot +1.9 ± 0.3, from the bot before +0.8 ± 0.2.

**Like you're five:** our robot is brave only against people whom it met at the very start of the evening. Whoever sits down later gets the old, careful robot. In all our exams the same six people sat there the whole evening, so nobody noticed. At a real table somebody gets up every few minutes. So: how much of our lead is left there? And can the robot learn to trust a newcomer after it has watched them for 30 hands, without a cheat walking out and in again with a new hat?

## What an outside reader found

At the told door of today's best bot (`next`, [FROZEN_NEXT.md](../../exam/told/FROZEN_NEXT.md)) only those have credit who sit there in the first hand of our session. Whoever comes later meets the older door alone (`door=0.02`), so nearly the bot of 30 December ([FROZEN_BRAVER.md](../../exam/braver/FROZEN_BRAVER.md)), and for their first 30 hands it doesn't plan ahead against them. The lead of `next`, +13.7 ± 0.8 bb/100 at the mixed tables, was measured with the same people for 300 hands.

## 1. The table: people come and go

`forks --arrivals 0.01` (`engine/crates/exam/src/arrivals.rs`), off unless named; without it every old row is the same to the digit (`tests/arrivals.rs`).

- After each hand each of the five others gets up with the chance 1 in 100, and somebody new of the same kind sits down in the same chair at once: another person, with a number that nobody had before. Nobody ever comes back.
- Who leaves when, and who comes, hangs on the seed and the table number alone, so it is the same for every bot in the chair.
- At the mixed tables the strong ones leave too, and the same strong file sits down as a stranger.
- **Reckoned:** in an evening of 300 hands 32 of 100 seats belong to somebody from the first hand, 44 to somebody who came later and has been seen for 30 hands, and 24 to somebody newer.

## 2. The price

`next` less the bot before (B), both whole, with their thinking, on the real file, with people who come and go and without, **on the same cards and with the same people at the start.**

| Tables | Who sits there | Evenings of 300 hands |
|---|---|---:|
| mixed, the exam's 24 | 2 or 3 of `formula`, `amateur` or `learned` beside `big-tree`, `small`, `second` or the outside bot | 192, 8 a table |
| five weak ones | `formula`, `amateur`, `learned`, the open folk (standing still) | 192, 48 a kind |

**The ruler.** The told exam's own ruler (`apart:`) can't answer this at these sizes: by its rows, read long ago, one evening is off by 14 to 30 bb/100 at the mixed tables and by 60 to 90 at five weak ones, so 64 evenings of a kind would leave ± 7 to 11. So all three questions go through the calmer one (`more:` with `--price-on`, 100 new deals wherever the two differ, our own council without its plan playing on): in practice one evening is off by 5 at a mixed table and by 13 at five weak ones. Its known fault: it is too strict with `next`, by about 2 bb/100 ([THE_EXAMS_RULER.md](../rest/THE_EXAMS_RULER.md)). It is the same fault with people who leave and without, so what it is asked for is **the cost**, and the claim is read as the exam's own figure less that cost.

**The rule for the claim** "+13.7 at mixed tables", for tables that change. What is left of it is worked out twice: the exam's +13.71 ± 0.81 less the cost, and +13.71 ± 0.81 times the share of the lead that is left (that takes the ruler's fault for one in proportion). Both hold the exam's error and that of these evenings.

- **It stands** if both are over 6.9 by 2 errors.
- **It falls** if the upper 95% end of both is under 6.9.
- **Otherwise it isn't decided,** and the figure itself is the answer: that is what `next` is worth more at a table that changes.

## 3. The cure

A third bot in the same chair: `next` with one word more, **`later=30`** (`council::agent::Trial::later`, off unless named, in `NOT_IN_AN_EXAM`): somebody who came later gets at the told door, after 30 hands that we have seen of them, the credit that the others have from the start. The lock (`fits=10:0.2`), the cap (`shout=1`) and `trust=10:0.2` guard as ever, and they count from their first hand on. Planning ahead starts after 30 hands already.

It is played against `next` with people who come and go, on the same evenings. For both the council with the word plays on in the prices.

**The rule.** Read on the mixed tables and those of five weak ones, each counted for one half. Let the cost be what people who come and go take from the lead of `next`, and the gain what the word wins more than `next` there.

- **It goes on to the next exam** if the gain less half of the cost is over 0 by 2.5 errors, and at the mixed tables alone the gain is over 0 by 2.5 errors and at least half of the cost there (as a figure).
- **It doesn't go on** if the gain less half of the cost is under 0, or the gain at the mixed tables is.
- **Otherwise it isn't decided:** by this rule it doesn't go on, and the figures go to the manager.
- **Whatever comes out here, what a cheat may take from it (4) is the owner's to say,** before any exam.

## 4. Their cheat

Somebody strong who knows all of our bot, gets up after a strike and comes back under a new name. Reckoned first, from pages that are there ([`fits`](../alone/told_cheat/fits/README.md), [`third`](../alone/told_cheat/third/README.md)):

- A name starts with 10 bits at the lock and earns 0.2 a hand. In the cheapest costume (dressed as a double) they use 0.13 a hand, taking all they can about 0.94.
- **From `next`** a new name gets nothing at the told door. Whoever sits there from the first hand and stays keeps about +4.8 bb/100 (5 allowed, +7.6 at most).
- **But a latecomer gets in at today's bot already,** seen in practice (six evenings that don't count, 1,322,881): open to them in about 20% of their hands, at the bot before in about 10%, at the bot with the word in 20 to 35%. Two ways lead in. At the told door their purse starts empty, but every chip that the costume seems to give away fills it, and the costume costs them only 0.4 bb/100. And at the older door, in the bot before too, every new name has its own credit (60 blinds, 0.19 a hand) and a line that starts at the bottom again, without a lock. So the bot before is played as well.
- **From the cure:** 30 hands in costume, then about 16 hands of taking all until the bits are gone, then a new name. If the door were open all that time: 35 strikes in 100 hands, a strike worth 0.34 blinds, so **about +12 bb/100 of their hands, +18 at most.** Our door needs some hands more until it takes them for weak, so less in truth: two practice evenings say 23 to 26 strikes in 100 hands, +7 to +9. **That is over the 5 that were allowed so far.**
- **How it hangs on the number:** after 60 hands instead of 30 the same sum says 24 strikes in 100 hands (+8), after 100 hands 19 (+6). Real newcomers have been seen for 30 hands in 44 seats of 100, for 60 in 27 and for 100 in 14.
- The 10 bits that every new name gets for nothing are what they live on, not the 0.2 a hand.

**Then played, in the lab** ([`cheat/play.sh`](cheat/play.sh), [`cheat/read.py`](cheat/read.py)): our lab file, four of another lab file with other card groups beside them, the council with its plan and without its thinking, 24 evenings of 300 hands a way on the same cards (1,322,890). They sit down after our first hand, so they never have the first name's credit.

| Way | The bot before | Today's bot | With the word |
|---|---|---|---|
| comes once and stays, in costume all evening | played | played | played |
| 30 hands in costume, then takes all; a new name once the door has been shut for 4 hands after the 40th | played | played | played |

**What they keep,** bb/100 of their hands: an open hand in which they take all counts as a whole strike, one in costume as 0.32 of it (measured, 352 evenings), a strike is worth 0.338 blinds where our council plans ahead against them (after 30 hands of the name and under the line of `trust=`) and 0.196 where it doesn't, the bot before always (0.522 and 0.380 at most: two errors more; all measured on the real file, [`fits`](../alone/told_cheat/fits/README.md)), and what the costume costs them comes off. Our gifts by the lab's own count stand beside it; they scatter too much over 24 evenings to decide anything. **No rule:** the three figures go to the owner. No limit of ours is moved.

### What they kept (read once, 1 January 2027, 01:33 UTC)

24 evenings a way, bb/100 of their hands. Behind "at most" a strike is worth two errors more.

| Way | The bot before | Today's bot | With the word | The word more than today's bot |
|---|---:|---:|---:|---:|
| comes once and stays, in costume | +0.0 ± 0.0 (at most +0.4) | +0.4 ± 0.1 (at most +0.9) | +1.2 ± 0.4 (at most +2.2 ± 0.6) | +0.8 ± 0.3 |
| **a new name after every strike** | +0.8 ± 0.2 (at most +1.9) | +1.9 ± 0.3 (at most +3.6 ± 0.5) | **+4.3 ± 0.5 (at most +7.3 ± 0.7)** | **+2.4 ± 0.4** |
| *the door is open to the second one in so many of 100 hands* | *11* | *17* | *24* | |

- **The word makes the cheat who changes their hat worth about twice as much:** from +1.9 to +4.3. That is as much as somebody who sits there from the first hand and stays already keeps from today's bot (+4.8, at most +7.6), and under the 5 allowed so far; the most that it may be lies over them.
- The reckoning above said +12. In truth the door opens more slowly, and they lose hands while it is still shut: they needed eight names an evening of 300 hands.
- Today's bot already gives a latecomer something, the bot before little.
- **What our lab's own count of the gifts says** scatters too much to decide, as foreseen: +3.1 ± 1.3 with the word, +2.1 ± 1.3 from today's bot, for the one who changes their hat.

**For the owner:** with the word a cheat who knows all of our bot and changes their name after every strike keeps about 4 bb/100 of their hands (7 at most), today about 2 (4 at most). What the word brings is read from the machines' evenings (1 to 3). Rows: [`rows.tar.xz`](cheat/rows.tar.xz).

## How long it takes

**About 134 core hours,** so 2 hours for seventeen machines: 51 at the mixed tables, 83 at five weak ones. Measured in the kit's practice on the lab file (23:16 UTC, four evenings at a time on four cores): 0.9 core seconds a hand and question, all three alike. On the real file the bots think longer and differ more often, by the rows of the told exam; with that added, an evening at all three questions takes 16 minutes of a core at a mixed table and 26 at five weak ones. With the 64 evenings a kind that were asked for it would be 162, over the 150 that are allowed, so **the weak tables are cut to 48 evenings a kind.**

If it is slower still, the weak tables end first: all mixed evenings are needed, and of the 48 rounds at five weak ones (a round: an evening of each kind) the first 48 or 32 are read, the most that are whole when the time is over. The clock decides that, never a figure.

## Trade-offs

- **A calmer ruler for a known fault.** The cost is asked in the ruler that is too strict by about 2 bb/100. If the fault shrinks with the lead, the cost comes out too small: that is why the claim is read in proportion too.
- **One rate, 1 in 100.** People stay for 100 hands on average, whoever they are. Losers may leave sooner. Unmeasured.
- **Newcomers sit down at once,** so the table is always full.
- **The word gives a newcomer all of the credit in one step,** after a number that nobody tried on counted hands: 30 is where planning starts already. Fewer hands would bring more back and open the door to more cheats.
- **The price of the cheat is in the lab's money and with the council alone.** Turned into the real file's by the worth of a strike that was measured there.

## Cards

1,322,881 the practice, never counted; 1,322,882 to 884 the mixed tables, by kind; 1,322,885 to 888 five weak ones; 1,322,890 the cheat. Weak players 1,316,651 (tuning), the folk's open people 1,317,853; newcomers are drawn from the same people under numbers that no table ever had. Nobody from the sealed people or the held-out tables.
