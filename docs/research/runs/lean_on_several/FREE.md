# Without the brake: how far may we trust our books, also against somebody who thinks?

**Plan and rule, 1 January 2027, 02:30 UTC, before the first counted hand.** $0, free machines. It adopts nothing; what goes on from here sits in the whole evenings ([`evenings/`](evenings/README.md)).

**Like you're five.** Our bot had a rule: never play a move that your book almost never makes. Tonight we learned that the rule does harm now, because the bot has something better: it half believes that the others play like our books ([BRAKE.md](BRAKE.md)). Without the rule it is much harder to beat, and it may believe its books more and win more. But how much more? Somebody who stops and thinks doesn't play like a book. And weak players don't either. So we ask three things: how much trust is best against strong ones, does it still win from a strong one who thinks, and does it lose to weak ones?

## What is played

The river alone, pots of two, whole rivers worked out over all hands, our best bot's real file with its mend, leaning on that file and the four advisers, as in BRAKE.md ([brake.sh](brake.sh)).

| | Around our bot | Ways | Hands |
| --- | --- | --- | --- |
| **1. How much trust** (`SET=free`) | five of the outside bot, of `second`, of `small`: the very rivers of BRAKE.md | no brake at 0.65 and 0.85; 0.75 with the brake inside the solve ([INSIDE.md](INSIDE.md)). Beside them from BRAKE.md's rows: tonight's form a, no brake at 0.5 and 0.75 | 60,000 |
| **2. A strong one who thinks** (`SET=thinker`) | five of `second`, who works out every river before he moves ([THINKING_STRANGER.md](THINKING_STRANGER.md)) | a; no brake at 0.5, 0.65, 0.75 | 40,000 |
| **3. Weak ones** (`SET=weak`) | five of each of the exam's three weak kinds, 80 tables a kind, drawn by 1,316,690 (the range for trying things out) | a; no brake at 0.5 and 0.75; 0.75 with the brake inside | 60,000 |

Seeds: 1 as in BRAKE.md; 2: 1,322,924; 3: 1,323,441 to 443. Practice 36 above.

## The rule (read once, when every block is there: [free_read.py](free_read.py))

W is what we win from who really sits there, E what the enemy who knows everything wins from us, both less the same hands another way; e is one standard error.

1. **Trust climbs from 0.5 over 0.65 and 0.75 to 0.85, and stops at the first step that fails.** A step holds if
   - at the three strong tables together it wins more than the step below, by 2.5 errors, and is 2 errors behind at none;
   - E + 2e is at most 0 less today's thinking: we are no easier to beat than today's best bot, even for somebody who knows everything;
   - at the stranger who thinks (asked up to 0.75) it isn't 2 errors behind the step below, and it is 2 errors ahead of today's thinking.
2. **The brake inside, at 0.75:** it is better than none only if W is over 0 by 2.5 errors.
3. **The weak kinds**, each less tonight's form a, all three together: harmless if W - 2e is over -0.5. The council isn't there in this test, though at a real table it plays most of these hands; so a form that isn't shown harmless isn't dead. It has to play whole evenings at the weak tables with the council in front before an exam, at most 0.5 behind.
4. THINKING_STRANGER.md's own question is answered by way a: yes if it is 2 errors ahead of today's thinking, now on 40,000 hands. If no, every page that gives leaning's gain says "against bots that don't think".

**What I expect (the manager):** 0.65 over 0.5 about +1.2, 0.85 over 0.75 about +0.6 with E near 0, so that the climb ends at 0.75 or there. At the one who thinks +0.5 over today at half the trust and hardly more with more trust: real strong players foretell best with two thirds of books ([LEANING.md](../real_strong/LEANING.md)). At the weak kinds no brake 0.5 to 1.5 behind: without leaning the brake was worth 1 to 3 there ([strong_guess](../strong_guess/README.md)).

**What it can't say:** nothing about the flop and the turn, about three or more in, or about whole evenings. The best of several is flattered a little; the whole evenings are fresh.

## What it takes the place of

Nobody had played a counted hand of these when BRAKE.md was read, so they change or rest, and nothing is lost:

- [MORE_LEAN.md](MORE_LEAN.md) (more trust with the brake inside): this page asks it without the brake. Its 0.75 is here; 0.65 and 0.9 with the brake inside aren't played.
- [INSIDE.md](INSIDE.md) (the brake inside at half the trust): rests. By its own rule the way that wins more goes on, and at half the trust none can win as much as d. If the brake inside turns out better at 0.75, it comes back.
- [THINKING_STRANGER.md](THINKING_STRANGER.md): twice the hands, and the ways of this page.
- [ENDS.md](ENDS.md) (the turn): its forms with the brake inside are played without a brake; one with it stays for comparison.

## Who plays what

32 blocks of 5,000 hands on the free machines, 40 to 80 minutes each, lines `trust-`, `thinker-` and `weak-` in [the queue](../queue/jobs.txt).
