# Told that it sits alone: what the council wins when it knows that nobody else at the table is one of ours

**13:48 UTC: among strong strangers a clever cheat takes too much from the told form: 7.4 bb/100 an evening, up to 11.2, where our best bot (B untold) gives him 0.8. The limit was 5 more. A smaller purse doesn't save it ([`told_cheat/`](told_cheat/README.md)).**

**Status, 30 December 2026, 10:22 UTC: `trim-third-rise-0.02-told` holds at the real file's mixed tables too, and wins there clearly.** Real files, 1,056 sessions of 300 hands at the mixed tables and 1,360 at the strong ones, read once each, bb/100. The three answers:

1. **Does it hold and win there? Yes.** With two and three weak ones of five together **+10.88 ± 0.84 over today's best bot** (its council on the same file; nobody thinks the hand through here, see below) and **+11.81 ± 0.83 over B untold**. Over today's bot told as well it is +9.00 ± 0.86. With the more careful error, by evening, they are ± 0.98, ± 0.94 and ± 1.01.
2. **Where? At all five kinds, with two and with three weak ones.** Two weak: +8.44 ± 1.07 over today's, three: +13.32 ± 1.30. Two and three together: folk +7.4 ± 1.8, formula +11.3 ± 1.7, `amateur` +7.6 ± 1.7, `learned` +8.8 ± 1.6, gut +19.4 ± 2.5. **Without `gut` it is still +8.76 ± 0.84.** The weakest place is folk with two weak ones, +4.1 ± 2.2, which by itself doesn't show clearly.
3. **Does it go into the next whole bot's exam? By the rule of part 5, yes,** with one of ours at the table, because it holds at the mixed and at the strong tables. **Three things are in the way of just seating it,** and the manager decides them: the plan of the told exam (`../../exam/told/PLAN.md`) seats only what passed the braver exam, and this form with its third answer didn't sit there; the files that it carries are strangers of that exam, so at each table the stranger's own file has to be left out, as it was here; and nobody has worked out what a cheat takes from it.

**What these figures don't say:** no bot here thinks the hand through on the flop, turn and river, as our best bot does. Among files alone a lead was no forecast of the whole bot's before (29 December), so only the exam can say it for the whole bot. Free machines, $0. Seeds from `mixed-pots` in `../../../seeds.json`. **Nothing here adopts anything.** The way here: the lab (parts 1 to 3), a cheat on paper (part 4), the real strong tables (part 6), the real mixed ones (part 7).

**Like you're five.** Our helper saves its tricks up when it fears that some of the others at the table are its own brothers, because then a thief could rob all of them at once. At a real table there are no brothers, and we know that, because we sat the robot down. So we tell it: you are alone. Then it needn't save. We look at how much more it wins, and at what a thief gets if we told it wrong.

## The word

`shared=off` (`Options::shared` in `engine/crates/council/src/agent.rs`, an old word) makes a council count itself only. A hand then costs 0.19 from the first one on, where three strangers made it 16 times that, and the credit of 60 blinds is whole. The gate stays: everybody still in must be surely unlike our file, and the rise stays too. **Nobody at the table can fake the word, because it doesn't come from the notes: whoever seats the bot says it.** It is only as good as that.

| Name | Words (`forms.txt`) |
| --- | --- |
| Today's | `pays=0.06&credit=7.5` |
| A | `lent-rise-0.02` |
| B | `trim-rise-0.02` |
| **Today's, A and B, told** | the same and `&shared=off` |

## What is played (`strong.sh`, sets `told`, `toldb`, `early`, `again`; 300 hands a session, 60 play-outs a changed move)

| | Table | Cards | Sessions |
| --- | --- | --- | --- |
| 1 | Two weak of five beside the third stranger; then three weak of five | those of the roof (`../mixed/ROOF.md`), 1,320,565 to 569 | 40 a kind, 200 each |
| 2 | Five of the third stranger, whose notes look like the real strangers' | those of `STRONG_TABLES.md` (a3), 1,320,576 | 240 |
| 3 | Five weak ones of one kind, only the first 100 hands | 1,320,565 to 569 with nobody strong, never played before | 40 a kind |
| 2b | If 2 fails: the same strangers, told, with `rise=0.03` and `0.04` | 1,320,578, fresh | 240 |

What the forms do without the word lies there already for 1 and 2 (sets `rises` and `roof`), and what is missing is played beside it on the same cards.

## How it is read, fixed now

bb/100, priced, ± one standard error by session; the five kinds count the same; each table once, when all its sessions are there.

1. **Mixed tables.** A told form **holds** there if it is ahead of today's bot as it is by more than two errors, with two weak ones and with three, each by itself, and isn't behind today's told by two errors. Shown beside it: told less untold for each form, by kind, and where the difference lies (only weak ones still in, or a strong one too). The manager's guess: A gets most of the +10.4 that lies in hands with only weak ones left.
2. **Strong tables.** The price was a shield there as well. A told form **holds** if it isn't below the same form untold by more than two errors, and its lower 97.5% bound over the plain file stays above -0.75, the exam's line. If it fails the first of the two, 2b is played with the steeper rises, and read by the same two lines. If it fails only the second, the page says that 240 sessions don't show it.
3. **Weak tables.** Told less untold over hands 1 to 100, for each form. It decides nothing; a loss of more than two errors would be a surprise and stops the way to the real file.
4. **A cheat, on paper** (`safer/read.py`, `break_it/names.py`, the strikes that lie there): one of ours alone and told, somebody who comes back under a new name every 17 hands, and at the best number of hands for him; and two of ours who were both told that they are alone. These figures decide nothing here. They go to the owner.

**The real file comes next only if a form holds in 1 and in 2.**

**Order:** two weak, strong, three weak, first hands. The second half of the roof (three weak of five) waits until these are through.

## Part 1: two weak of five (read once, 04:04 UTC, all 200 sessions)

bb/100, priced, 60,000 hands an arm, beside three of the third stranger; the last column is all five kinds counted the same:

| | folk | formula | amateur | learned | gut | **all five** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **A told, less today's bot** | +7.3 ± 4.9 | +12.9 ± 3.9 | -2.6 ± 3.9 | +5.8 ± 3.3 | +29.0 ± 6.3 | **+10.48 ± 2.06** |
| **B told, less today's bot** | +10.9 ± 4.6 | +11.5 ± 3.1 | -4.8 ± 3.4 | +0.7 ± 3.5 | +31.0 ± 7.1 | **+9.85 ± 2.04** |
| A told, less A | +11.1 ± 4.3 | +16.2 ± 3.4 | -2.7 ± 4.1 | +7.5 ± 3.0 | +18.1 ± 5.1 | +10.03 ± 1.81 |
| B told, less B | +13.7 ± 4.4 | +13.4 ± 2.8 | -3.1 ± 3.4 | +2.8 ± 3.1 | +21.6 ± 6.0 | +9.68 ± 1.84 |
| Today's told, less today's | +4.2 ± 1.4 | +3.1 ± 1.5 | +2.3 ± 1.6 | -0.4 ± 1.1 | +4.1 ± 1.8 | +2.64 ± 0.67 |
| A told, less today's told | +3.1 ± 5.3 | +9.9 ± 4.2 | -4.9 ± 4.3 | +6.2 ± 3.3 | +24.9 ± 6.3 | +7.85 ± 2.14 |
| B told, less today's told | +6.7 ± 5.1 | +8.5 ± 3.3 | **-7.1 ± 3.5** | +1.1 ± 3.4 | +26.9 ± 7.2 | +7.22 ± 2.12 |

In chips, less today's bot: A told +8.8 ± 2.9, B told +11.9 ± 2.9, today's told +2.1 ± 1.2.

**By rule 1 A and B both hold here;** three weak ones still have to say the same.

- **The manager's guess was right.** A gets +9.8 ± 1.8 more in hands with only weak ones left, nearly all of the +10.4 that lay there. With a strong one still in there is nothing either way (+0.2 ± 0.4, B -0.4 ± 0.4).
- **It is won all evening,** and most after hand 100: A told less A +3.4 ± 2.8, +7.1 ± 3.0 and +12.0 ± 2.5 in hands 1 to 30, 31 to 100 and 101 to 300. The council is open in 15.7% of the hands and not in 3.1%.
- **`amateur` is the weak spot.** Both forms are behind there, B by two errors less today's told. One of ten figures that far off can be luck, but the real file has to look at this kind by itself.
- **A and B are level** (+0.6 ± 1.7), so here B's smaller gift to a cheat costs nothing that shows.

### Three weak of five (read once, 07:07 UTC, all 200 sessions)

bb/100, priced, 60,000 hands an arm, beside two of the third stranger:

| | folk | formula | amateur | learned | gut | **all five** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **A told, less today's bot** | +14.4 ± 4.6 | +17.7 ± 5.1 | -1.7 ± 4.9 | +6.5 ± 2.6 | +29.0 ± 6.7 | **+13.16 ± 2.20** |
| **B told, less today's bot** | +11.8 ± 5.4 | +13.7 ± 5.5 | +0.4 ± 4.2 | +4.0 ± 2.4 | +24.0 ± 7.5 | **+10.79 ± 2.35** |
| A told, less A | +10.8 ± 4.4 | +17.6 ± 5.3 | +3.6 ± 4.7 | +9.9 ± 2.5 | +17.8 ± 5.5 | +11.92 ± 2.06 |
| B told, less B | +7.1 ± 4.3 | +10.4 ± 4.9 | +3.8 ± 3.3 | +6.9 ± 2.4 | +10.9 ± 5.6 | +7.82 ± 1.89 |
| Today's told, less today's | +1.4 ± 1.2 | +4.9 ± 1.1 | +1.5 ± 1.3 | +1.4 ± 1.2 | +5.0 ± 1.5 | +2.80 ± 0.56 |
| A told, less today's told | +13.1 ± 4.7 | +12.8 ± 5.1 | -3.2 ± 5.0 | +5.1 ± 2.7 | +24.0 ± 6.5 | +10.35 ± 2.21 |
| B told, less today's told | +10.5 ± 5.7 | +8.9 ± 5.6 | -1.0 ± 4.3 | +2.6 ± 2.4 | +19.0 ± 7.2 | +7.99 ± 2.35 |

In chips, less today's bot: A told +17.7 ± 3.7, B told +19.0 ± 3.7, today's told +4.9 ± 1.3. (Untold, A was +1.2 ± 1.8 and B +3.0 ± 1.8 ahead of today's bot, priced.)

**So by rule 1 A and B hold with two and with three weak ones, each by itself.** What part 1 said stays: all of it is won in hands with only weak ones left (A told less A +12.1 ± 2.0 there, -0.1 ± 0.4 with a strong one still in), and most after hand 100. At `amateur` neither form is ahead of today's bot here either, and neither is shown to be behind.

## Part 2: five strong strangers (read once, 04:51 UTC, all 240 sessions)

bb/100, priced, 72,000 hands an arm; the third stranger, whose notes look like the real ones':

| | Over the plain file | Less itself untold | Less today's bot | Hands in which it is open |
| --- | ---: | ---: | ---: | ---: |
| Today's | +0.08 ± 0.39 | | | 3.1% |
| A | -0.09 ± 0.29 | | -0.17 ± 0.45 | 0.5% |
| B | +0.27 ± 0.21 | | +0.20 ± 0.41 | 0.5% |
| Today's, told | +0.47 ± 0.47 | +0.39 ± 0.41 | +0.39 ± 0.41 | 6.2% |
| **A, told** | **-1.71 ± 0.69** | **-1.62 ± 0.68** | -1.79 ± 0.76 | 4.2% |
| **B, told** | **-0.51 ± 0.60** | **-0.79 ± 0.59** | -0.59 ± 0.66 | 4.1% |

**By rule 2 neither holds.** A loses clearly more than untold, and its lower bound over the plain file is -3.06. B isn't clearly below itself untold, but its lower bound is -1.69 where -0.75 is asked. In chips A told is 2.3 ± 1.2 behind the plain file and B told 0.5 ± 1.0.

- **The manager's fear was right:** the price was the shield. Untold, both forms are open in one hand of 200 there, and told in one of 24.
- **A loses late:** -2.3 ± 0.9 in hands 101 to 300, where the notes have had time to be sure of somebody who is only strong. A steeper rise closes just those hands, but at the mixed tables most is won there as well (+12.0 ± 2.5 for A), so it will cost something.
- **B loses less than A** (A told less B told -1.2 ± 0.5). What B leaves out are the extra bluffs, and it is stricter with sizes.
- **How much of this matters at a table of one's own choosing,** which decides nothing here: with +10 at tables with two weak ones and -1.6 at strong ones, the word pays for A where more than one table in seven has two weak ones; for B, with -0.8, more than one in thirteen.

**Who opens the gate late there** (looked at afterwards, 04:57 UTC, for the work on a third answer in the notes, "strong, but not one of ours"; it chooses nothing here). In hands 101 to 300 the changed moves are nearly all against **one strong player who is alone in the hand with us** (96% of them), and the notes aren't just over the line but far above it: half of the moves come at log odds of 10.5 and more, where the line stands at 5 to 9. Two thirds of A's late loss (-1.0 ± 0.5 of -1.5) lie in moves more than 4 above the line, in 123 of the 240 sessions. So it isn't luck at the edge: the notes grow surer of him with every hand, because he really isn't us, and faster than the line rises.

What is lost there is lost by **pushing him**: bets after the flop where nobody had bet (A -1.3 ± 0.5, B -0.7 ± 0.3) and raises before the flop where the file calls or folds (A -0.6 ± 0.2, B -0.5 ± 0.2). Everything else, calls and folds and answers to his bets, wins a little (A +0.3 ± 0.4, B +0.8 ± 0.4). Of A's late moves a line that rises by 0.03 would keep -1.5 ± 0.6 of the loss, by 0.04 -0.8 ± 0.5, by 0.06 nothing (0.0 ± 0.3). My guess for 2b is therefore that 0.03 doesn't mend A. The rows don't say which chair he sits in nor which hand of his moved the notes; `STRONG_TABLES.md` has what is known of the jumps, and `room --track F --every 1` writes it hand by hand.

**What follows, by the plan:** 2b is played now, before the three weak ones: A and B, untold and told, and told with `rise=0.03` and `0.04`, on the fresh cards 1,320,578, 240 sessions, read once by the same two lines. If a steeper form holds there, it plays the mixed tables of part 1 before anything goes to the real file, because a steeper rise wins less there.

## Part 2b: steeper rises among the strong strangers (read once, 06:09 UTC, all 240 sessions, fresh cards)

bb/100, priced, 72,000 hands an arm:

| | Over the plain file | Lower 97.5% bound | Less itself untold (rise 0.02) | Open in |
| --- | ---: | ---: | ---: | ---: |
| A, untold | -0.31 ± 0.27 | | | 0.5% |
| B, untold | -0.32 ± 0.29 | | | 0.5% |
| A, told | -1.64 ± 0.81 | -3.22 | -1.33 ± 0.73 | 4.2% |
| A, told, `rise=0.03` | -0.38 ± 0.69 | -1.73 | -0.08 ± 0.64 | 2.9% |
| A, told, `rise=0.04` | -1.32 ± 0.61 | -2.51 | -1.01 ± 0.60 | 2.0% |
| B, told | -0.76 ± 0.77 | -2.27 | -0.44 ± 0.68 | 4.2% |
| **B, told, `rise=0.03`** | **-0.20 ± 0.64** | **-1.45** | **+0.12 ± 0.61** | 2.9% |
| **B, told, `rise=0.04`** | **-0.49 ± 0.51** | **-1.50** | **-0.17 ± 0.52** | 2.0% |

**By rule 2 none holds.** No steeper form is clearly below itself untold, but the -0.75 isn't shown for any: that would have taken a mean of +0.25 to +0.85 at these errors. The rule says to say just that, and it does: **240 sessions don't show it.**

- **A's loss is there again on other cards:** over both sets (looked at afterwards) -1.5 ± 0.5 less untold, -1.7 ± 0.5 over the plain file. B's is -0.6 ± 0.5 and -0.6 ± 0.5: neither shown nor ruled out.
- **The two steeper rises are out of order for A** (0.03 better than 0.04). That can only be luck, and it shows how little one figure of these says. My guess that 0.03 doesn't mend A isn't borne out by its figure and isn't refuted either.
- **The steeper rise does what it is for, after hand 100:** told, A goes from -1.6 ± 1.0 there to +0.1 ± 0.8 with 0.03, B from -0.4 ± 0.9 to +0.4 ± 0.8. What is left lies in the first hundred hands, where a rise has hardly risen.

### Part 2c: what a steeper rise leaves of the winnings (written down 06:10 UTC; its first hands began at 06:09, none was looked at)

The two steeper B forms at the mixed tables of part 1, on its cards, 40 sessions a kind: two weak ones first, then three. B and not A, chosen before this table was looked at: B lost less at both strong sets, and it gives a cheat a tenth. It decides nothing by itself, because no form holds in part 2. It says what is at stake: whether a B that is safer at strong tables is still ahead of today's bot by more than two errors (rule 1). Three weak ones for the forms of part 1 follow as planned.

**What came out with two weak of five (read once, 06:33 UTC, all 200 sessions).** bb/100, priced, 60,000 hands an arm:

| | folk | formula | amateur | learned | gut | **all five** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B told, less today's bot (part 1) | +10.9 ± 4.6 | +11.5 ± 3.1 | -4.8 ± 3.4 | +0.7 ± 3.5 | +31.0 ± 7.1 | +9.85 ± 2.04 |
| **with `rise=0.03`** | +10.0 ± 4.6 | +9.2 ± 3.1 | -3.4 ± 3.3 | -0.3 ± 3.6 | +33.5 ± 7.0 | **+9.81 ± 2.02** |
| **with `rise=0.04`** | +11.4 ± 4.1 | +8.3 ± 3.1 | -1.2 ± 3.2 | -2.5 ± 3.2 | +32.5 ± 6.9 | **+9.71 ± 1.94** |
| 0.03 less 0.02, both told | -0.8 ± 1.1 | -2.4 ± 1.3 | +1.5 ± 1.0 | -0.9 ± 1.0 | +2.5 ± 2.3 | -0.05 ± 0.64 |
| 0.04 less 0.02, both told | +0.5 ± 1.5 | -3.2 ± 1.6 | +3.6 ± 1.7 | -3.1 ± 1.4 | +1.5 ± 3.3 | -0.14 ± 0.90 |

- **Both hold by rule 1 here** (less today's told +7.2 ± 2.1 and +7.1 ± 2.0), and in chips they are 11.2 ± 2.9 and 12.1 ± 3.0 ahead of today's bot.
- **I was wrong that a steeper rise wins less there.** It loses about 3 at `formula` and `learned`, and at `amateur`, the weak spot, it gains as much back. All kinds together it is level, to within 1.3 (0.03) and 1.8 (0.04) at two errors.
- **So one reason in part 6 falls:** "the gentler rise goes first, because it wins more at the mixed tables" isn't what these rows say. The order there was changed for that, before any hand of the real file. And 0.04 is open in fewer hands among strong strangers, so its error there is smaller (0.51 for 0.64 in 2b) and it can be shown sooner. **So `trim-rise-0.04-told` sits in on the real file** (the manager, 06:41 UTC).

**And with three weak of five (read once, 07:28 UTC, all 200 sessions):**

| | folk | formula | amateur | learned | gut | **all five** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **B told with `rise=0.03`, less today's bot** | +14.9 ± 4.9 | +13.9 ± 6.0 | -2.6 ± 4.0 | +2.6 ± 2.4 | +26.7 ± 7.4 | **+11.06 ± 2.34** |
| **B told with `rise=0.04`, less today's bot** | +14.3 ± 4.6 | +13.1 ± 5.4 | -1.9 ± 4.1 | +1.9 ± 2.3 | +28.3 ± 7.5 | **+11.13 ± 2.25** |
| 0.03 less 0.02, both told | +3.1 ± 2.4 | +0.1 ± 1.9 | -3.0 ± 1.5 | -1.5 ± 1.2 | +2.6 ± 2.0 | +0.27 ± 0.81 |
| 0.04 less 0.02, both told | +2.5 ± 3.6 | -0.6 ± 2.6 | -2.4 ± 1.7 | -2.1 ± 1.3 | +4.3 ± 2.6 | +0.34 ± 1.10 |

**Both hold by rule 1 here too** (less today's told +8.3 ± 2.4 and +8.3 ± 2.3; in chips +18.9 ± 3.7 and +18.0 ± 3.5 over today's bot). The steeper rise costs nothing at either table, two weak or three. What it gained at `amateur` with two weak ones it lost there with three, so that was luck. `learned` pays about 2 to 3 at both, and that is likely real: its players' notes climb slowest. **So at mixed tables nothing speaks against 0.04, and the strong ones decide.**

## Part 3: the first 100 hands at the weak tables (read once, 07:54 UTC, all 200 sessions)

Five weak ones of one kind, nobody strong, 40 sessions of 100 hands at each of the five kinds, priced. **Rule 3 stops nothing: no told form loses there.** It decides nothing else.

| | Over the plain file | Told less untold | Less today's as it is |
| --- | --- | --- | --- |
| Today's | +13.61 ± 2.71 | | |
| A | +28.23 ± 4.45 | | +14.62 ± 4.48 |
| B | +27.61 ± 4.61 | | +13.99 ± 4.57 |
| Today's, told | +13.91 ± 2.72 | +0.30 ± 0.60 | +0.30 ± 0.60 |
| A, told | +32.63 ± 4.49 | +4.40 ± 2.88 | +19.02 ± 4.61 |
| B, told | +27.89 ± 4.87 | +0.28 ± 2.27 | +14.28 ± 4.76 |

- **Among weak ones only, the word does little.** The notes find out soon that nobody there is one of ours, and then the price falls by itself. The word pays where strangers sit whom the notes can't place, so at the mixed tables. A's +4.40 is one and a half errors, no win that shows.
- **When:** in the first 30 hands all forms are level with today's (told: A +1.08 ± 5.53, B -1.44 ± 5.38). The lead comes in hands 31 to 100: A told +26.70 ± 6.13, B told +21.02 ± 6.67.
- **By kind,** told less today's: folk +28.47 ± 13.01 for A and +26.20 ± 10.94 for B, formula +25.59 ± 9.76 and +12.74 ± 11.27, `amateur` -14.67 ± 10.07 and -4.10 ± 9.73, `learned` +6.25 ± 4.65 and +4.09 ± 3.93, gut +49.44 ± 12.02 and +32.47 ± 14.49. `amateur` is the weak spot again, as at the mixed tables, and again it doesn't show clearly.
- The steeper rises and the third answer didn't sit there.

## Part 4: a cheat, on paper (03:45 UTC)

`told_cheat.py`: the evening is worked out by `../bold/safety/paper.py`, the strikes are the real file's as `safer/README.md` and the checker's page give them. bb/100 that a perfect cheat takes from all of ours together, more than from plain files in the same seats, in the middle; in brackets the end of the strike's error, where a page gives one. The cheat needs the first ten hands of each new name to open the gate, for nothing.

| Who sits there, and what each believes | | Today's | A | B |
| --- | --- | ---: | ---: | ---: |
| **One of ours, told: right** | an evening | +8.3 (+14.8) | +17.0 | +1.7 (+6.5) |
| | **a new name every 17 hands** | +3.9 (+7.0) | **+7.2** | **+0.7 (+2.8)** |
| One of ours, not told, four strangers who may be ours | an evening | +4.1 (+7.3) | +0.6 | +0.1 |
| | a new name every 17 hands | +3.9 (+7.0) | +2.2 | +0.2 |
| Two of ours, each counts two | an evening | +5.7 | +6.1 | +3.1 |
| | a new name every 30 hands | +8.3 | +22.4 | +11.6 |
| **Two of ours, both told that they are alone: wrong** | an evening | +8.3 | **+30.6** | **+15.6** |
| | a new name every 17 hands | +5.2 | +13.9 | +7.2 |
| Five of ours, all told that they are alone: wrong | an evening | +27.0 (+41.0) | +95.8 (+118.1) | +57.6 |
| Five of ours, each counts five | an evening | +9.3 (+15.9) | +1.5 (+1.8) | +0.9 |

**The two figures for the owner:**

1. **If the word is right, new names bring a cheat less than staying.** With the count at 1 the 60 blinds last a whole evening anyway (300 hands cost 57), so nobody has to come back for more, and every new name costs him ten quiet hands. Every 17 hands: +7 from A, +1 from B, +4 from today's told. The most he gets is an evening under one name: +17, +2 and +8. That is what the pages say of one alone today, because beside weak players that we know the count is 1 without the word as well. **What the word gives up is the shield among strangers:** there A gives him about 1 today, and told about 17.
2. **If the word is wrong, two of ours lose about five times as much an evening** (A +31 for +6, B +16 for +3), and five of ours lose sixty times as much (A +96 for +1.5). So the word must never be said at a table with a second bot of ours.

**What follows for an exam:** its attackers sit against five of ours, and so does the strong file that sits alone. There the word would be wrong five times over. A told form can be examined fairly only with one of ours at the table, or with the word left out wherever several of ours sit.

**How far to trust these:** the paper is an upper bound. At the table a live cheat got about half of it and less (`BREAK_IT.md` on `claude/fresh-eyes-1`: one of ours +14 where the paper says +23). Four things push the other way or are unknown. What a strike itself is booked is left out here, so today's figures for two and five are lower than on the other pages (6 and 9 for 8 and 13.5); it changes nothing in the told rows of A and B, whose account is full. B alone: another attacker gets 0.108 a hand and not 0.018 from it, but wins far less at that table; who had both would take up to +11. A alone rests on two of the three weak kinds. And nobody has struck one of ours alone among strong strangers, where the word matters most.

**The lab's rows** (parts 1 to 3): `told_lab_rows.tar.xz` here, with `strong_rows.tar.xz` and `../mixed/roof_rows.tar.xz` unpacked into the same folder. `read_told.py FOLDER` with `m2`, `m3`, `a3`, `a5` and `m5` gives the figures above to the last digit.

## Part 5: the real file, one command a machine (written down 30 December, before any hand of it; it waits for parts 1 and 2)

**It is started only if a form holds in part 1 with two and with three weak ones and in part 2.** Free machines, $0, an hour at most each, six of them or more. `told_real.sh` does it all: it builds `room`, checks every file and card group against its sha256, plays, and pushes the rows unread.

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=NUMBER/N BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/council/alone/told_real.sh
```

- **Who plays:** `five` in its small form with its mend for very big raises, 200 card groups (`room` takes `patch=` since tonight, off unless asked for). Six forms on the same cards: today's, A and B, each untold and told. **Or the forms that the start line names,** the same for all machines, by their names in `forms.txt`: `FORMS="today trim-rise-0.02 today-told trim-rise-0.03-told"` in front of `COMMIT=`. Today's as it is and told, and each told form's own untold one, have to be among them, or the line is refused; a machine with rows of other forms refuses too.
- **At which tables,** in one list for all machines, 16 sessions of 300 hands a block (`told_real.sh` starts the program anew for each, half a minute): two and three weak of five at each of the five kinds, with `small` in the strong chairs in the even rounds and `second` in the odd ones; and five of `small`, five of `second`. Fresh cards: 1,320,579 to 583 (folk, formula, amateur, learned, gut), 1,320,584 and 585. People: 1,316,671 from session 130,000 on, 1,317,859 from 110,000 on.
- **How long:** 50 minutes each; the clock says where the list ends, never a figure. By the lab's speed a machine makes about one round, which is 80 sessions at each of the two mixed tables and 32 against each stranger; six machines make about 480 and 190. More machines only make the errors smaller.
- **A machine without `small` or `second`** leaves out that one's blocks and says so. Without `five` or its mend it stops and says so.

- **Tried in miniature** on the lab's files with practice cards, 04:17 to 04:31 UTC: two machines played and pushed all 14 blocks, the reader read both packs, the start line given again after a lost container played nothing twice, a machine without `five` stopped and said so, and the mend changes what the file plays (18 of 20 sessions). With forms named in the start line it was tried again at 04:55 to 04:59: four machines of 14 played them, and three wrong lists and a change of forms on a machine that had rows were refused. Not tried: the real files themselves, which aren't here. Any commit from `7b80770b` on has the programs, with `TABLES=` too (tried 06:10 to 06:12 UTC with only the strong tables: played, pushed and read). The kit as part 6 needs it: from `bfa3218f` on.

**How it is read,** once, when all machines are done (`read_told.py FOLDER real`), bb/100 and priced as above:

1. **Mixed tables:** two and three weak ones together, half each. A told form holds if it is ahead of today's bot as it is by more than two errors, isn't behind it by two errors at either of the two, and isn't behind today's told by two errors.
2. **Strong tables:** the two strangers count the same. A told form holds by the rule of part 2: not below itself untold by more than two errors, and the lower 97.5% bound over the plain file above -0.75.
3. **`amateur` by itself,** because it was the weak spot in the lab: if a told form is behind there by more than two errors, less today's or less today's told, that stands in the headline beside whatever else holds, and the manager decides whether it goes on.

A form that holds in 1 and 2 is worth an exam with one of ours at the table. It adopts nothing.

### The question for the manager (06:11 UTC)

**By the rule above the real file isn't started: no form holds in part 2.** What stops it is the size of the error, not a loss that shows, at least for B. Three ways on, the first is mine:

1. **Only the strong tables on the real file, at 07:30 UTC, seven machines, 50 minutes,** with today's, B, and B told with the two steeper rises. By the lab's speed that is about 1,400 sessions, an error of about 0.25: a form that truly loses nothing passes the -0.75 about nine times in ten, one that loses 0.2 about six times in ten. It is the question the lab can't answer, on the strangers that matter. The start line is the one above with `FORMS="today trim-rise-0.02 today-told trim-rise-0.03-told trim-rise-0.04-told" TABLES="0"` in front.
   **Its reading, fixed now:** rule 2 by `read_told.py FOLDER real`, both strangers the same. If both rises hold, the gentler one goes on, because it wins more at the mixed tables; never the one with the better figure. One that holds plays the real mixed tables next (`TABLES="2 3"`), read by rules 1 and 3 of this part. If none holds, the word is given up for these forms, and the way on is the third answer in the notes.
2. Wait for the third answer in the notes ("strong, but not one of ours"), which goes at the cause.
3. Give the word up at tables with strong players in them, and keep it for tables where nobody is strong; but whoever seats the bot seldom knows that.

## Part 6: the strong tables of the real file (rewritten 30 December, 07:22 UTC, before any hand of it)

**The manager's answer to the question (06:11 UTC): the real file's strong tables are played with sessions enough, together with the third answer in the notes.** `claude/search-road-1` has built that one (`../strong_stranger/README.md`): the council carries other strong files as guesses, and nobody is called weak whom one of them explains.

**What changed since 06:41 UTC, and why** (the manager, 07:20 UTC). `claude/search-road-1` has read its own strong tables on the real files: 240 sessions, five of `second` and five of the outside bot. Over the plain file B told lost 0.82 ± 0.43 and B told with the guesses in place of the rise 0.53 ± 0.26 (lower end -1.04), so neither holds alone; untold both do. The outside bot costs the told forms most. So the guesses and a rise now sit **together** in one form, the outside bot is a third stranger, and the forms that are answered already leave: `trim-third`, `trim-third-told` and `trim-rise-0.03-told`.

**Six forms on the same cards** (`forms.txt`): `today`, `today-told`, `trim-rise-0.02` (B), and told: `trim-rise-0.04-told`, `trim-third-rise-0.02-told`, `trim-third-rise-0.04-told`.

**Three strangers, each by himself in all five chairs,** 300 hands a session: `small` (cards 1,320,584), `second` (585) and the outside bot `bot` (586). The bot's file lies only on two machines, which don't have `small`, so the machines are two groups with a list each:

| Group | `MACHINE` | `STRANGERS` | `MINUTES` |
| --- | --- | --- | --- |
| **The two with the bot** | 1/2, 2/2 | `"bot"` | 75 |
| **The five others** | 1/5 to 5/5 | `"small second"` | 60 |

**The guesses, by table and the same on every machine that plays it.** His own file never sits there. A machine needs only the files of its own tables, and stops with a name if one is missing:

| Table of | Guesses | Without `big-tree` |
| --- | --- | --- |
| `small` | `big-tree`, `second` | `second` |
| `second` | `big-tree`, `small` | `small` |
| `bot` | `big-tree`, `second` | `second` |

**`big-tree` (1 GB, its small form) has to be fetched by the machines that lack it:** only three have it. Without it one guess is left at each table, at `second`'s the small file with 10 card groups, which nobody has measured as a guess; and at the bot's table the list with it is the very one that `../strong_stranger/README.md` played. If it can't be had everywhere, all seven take the list without it. Never some with and some without: the reader refuses that.

The start line, the same for all but for the three words of the table above:

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT BRANCH=YOUR-OWN-BRANCH TABLES="0" \
  MACHINE=1/2 STRANGERS="bot" MINUTES=75 \
  FORMS="today today-told trim-rise-0.02 trim-rise-0.04-told trim-third-rise-0.02-told trim-third-rise-0.04-told" \
  GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

For the five others the second line is `MACHINE=1/5 STRANGERS="small second" MINUTES=60 \`. Without `big-tree`: `GUESSES="small:second second:small bot:second"`.

**Ordered (the manager, 07:30 UTC)** at the commit `55fce554`, with `big-tree` on every machine, so the list with it. The rows come to `told-rows/` on the machines' own branches: `claude/shared-tree-1` and `claude/exam-four-1` (the bot), `claude/shared-tree-lines-2`, `claude/search-road-lines-2`, `claude/search-road-lines-1`, `claude/week-bot-1` and `claude/anchored-1` (`small` and `second`). This branch gathers and reads them, once, when all seven have said that their rows are there.

**How many sessions:** about 500 a stranger, 1,500 in all. A block of 16 sessions of six forms takes a bit over four minutes, in the lab and by the pace of `claude/search-road-1` on the real files; the clock ends it, never a figure. By the errors seen so far that is about ±0.1 to ±0.2 for a told form over the plain file, all strangers together.

**Tried in miniature** with exactly these forms and lists, on lab files and practice cards, 07:22 to 07:25 UTC: one machine of the two and two of the five played, pushed and were read together; at each table the forms carried the two files of the list above and never his own; five wrong start lines were refused. **Any commit from `db0f31c0` on has the programs.** Not tried: the real files. In the try another lab file sat for the outside bot; `room` seats the real one by the same words as on `../strong_stranger/README.md`.

**How it is read,** once, when all machines are done (`read_told.py FOLDER real`), bb/100, priced, by session, the three strangers counting the same:

1. **A told form holds** if its lower 97.5% bound over the plain file is above -0.75, if it isn't below **B untold** by more than two errors, and if no single stranger is clearly worse than -0.75 (by more than two errors).
2. **If several hold, the order is fixed** (the manager, 07:20 UTC): first `trim-third-rise-0.02-told`, then `trim-rise-0.04-told`, then `trim-third-rise-0.04-told`. Never the one with the better figure for that alone.
3. What goes on plays the mixed tables of the real file next (`TABLES="2 3"`), read by rules 1 and 3 of part 5. If none holds, the word `shared=off` is given up for these forms.
4. Beside it, deciding nothing: each stranger by himself, hands 1 to 100 and 101 to 300, and in how many hands each form is open.

### The answer (read once, 09:14 UTC, when all seven machines were done)

85 blocks, 1,360 sessions, 408,000 hands a form: `small` 432 sessions, `second` 464, the outside bot 464. All machines played the same forms and guesses, no block lies there twice, none crashed. bb/100, priced:

| | `small` | `second` | outside bot | **All three** | Lower end | Less B untold | |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`trim-third-rise-0.02-told`** | -0.46 ± 0.21 | +0.07 ± 0.16 | -0.13 ± 0.15 | **-0.17 ± 0.10** | -0.37 | -0.18 ± 0.12 | **holds, goes on** |
| `trim-rise-0.04-told` | -0.40 ± 0.36 | +0.39 ± 0.27 | -0.15 ± 0.25 | -0.05 ± 0.17 | -0.39 | -0.05 ± 0.18 | holds |
| `trim-third-rise-0.04-told` | -0.33 ± 0.14 | +0.15 ± 0.11 | -0.09 ± 0.10 | -0.09 ± 0.07 | -0.23 | -0.09 ± 0.10 | holds |
| B untold | +0.01 ± 0.18 | -0.01 ± 0.12 | +0.01 ± 0.06 | +0.00 ± 0.07 | | | |
| Today's | -0.01 ± 0.27 | +0.23 ± 0.17 | +0.08 ± 0.15 | +0.10 ± 0.12 | | | |
| Today's, told | +0.21 ± 0.37 | +0.28 ± 0.19 | +0.49 ± 0.21 | +0.32 ± 0.16 | | | |

**All three hold, so the order decides:** `trim-third-rise-0.02-told`. The -0.75 is far away for each of them, and no stranger by himself is clearly under it.

What stands beside it and decides nothing:

- **At `small` the two forms with the third answer lose a little that shows** (-0.46 ± 0.21 and -0.33 ± 0.14, more than two errors below zero, both above the line).
- **Today's bot told is the best one there:** the three told forms are behind it by 0.38 ± 0.21 to 0.50 ± 0.17. Rule 1 of part 5 asks for that comparison at the mixed tables.
- **How often they speak:** the form that goes on in 0.4% of the hands, `trim-rise-0.04-told` in 1.3%, B untold in 0.3%, today's in 2.0%, told in 3.6%.
- **By time,** the form that goes on: hands 1 to 30 -0.45 ± 0.28, 31 to 100 -0.13 ± 0.24, 101 to 300 -0.15 ± 0.12. The late loss of the lab no longer shows.
- **In chips:** -0.12 ± 0.16, +0.21 ± 0.27 and -0.09 ± 0.12 in the order of the table.
- **How far it carries:** two of the three files that the forms carry as guesses are strangers of our exams. At his own table a stranger's file was never a guess, but each of these strangers had two other strong files of our making standing for him. A strong player who is unlike all of them could still be taken for weak more often.

**Rows:** `told_real_strong.tar.xz` here; unpacked, `read_told.py FOLDER real` gives these figures to the last digit.

## Part 7: the mixed tables of the real file (written down 30 December, 08:12 UTC, before any hand of it and before part 6 is read)

**Played only if a form holds in part 6, and then by the one form that goes on by its order.** Two and three weak ones of five, all five kinds, 300 hands, fresh cards (1,320,579 to 583). The strong chairs belong to one stranger at a time: `small` and `second` in turn on the five machines, the outside bot on the two that have him. The same seven machines, the same guesses for one stranger everywhere.

**Four forms on the same cards:** `today`, `today-told`, `trim-rise-0.02` (B untold) and the one that goes on.

**About 40 minutes each.** A block of 16 sessions takes about four minutes, so seven machines make about 100 sessions a kind at each of the two tables, 1,000 in all. By the lab's errors that is about ±1 for the lead over today's bot at both tables together, where the lab's lead was 10 to 13.

The start line, with the form that goes on for `FORM`:

```
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && \
  COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=YOUR-OWN-BRANCH TABLES="2 3" MINUTES=40 \
  MACHINE=1/2 STRANGERS="bot" \
  FORMS="today today-told trim-rise-0.02 FORM" \
  GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

- The five others take `MACHINE=1/5` to `5/5` and `STRANGERS="small second"`. For `trim-rise-0.04-told`, which carries no guesses, the line has no `GUESSES`.
- **`W=$HOME/told-mixed` belongs in the line,** because a machine refuses rows of two settings in one folder. To look: `W=$HOME/told-mixed bash docs/research/runs/council/alone/told_real.sh look`.
- **Tried in miniature,** 07:45 to 08:12 UTC, on lab files and practice cards: one machine played part 6 and then this line on the same branch, a second one and one of the five played beside it, and all 30 blocks were read together. Before it, the two groups would have played the same session numbers beside different strangers, and the reader would have refused them; the bot's group has numbers of its own now.

**How it is read,** once, when all seven are done (`read_told.py FOLDER real`): rules 1 and 3 of part 5. A form that holds is worth an exam with one of ours at the table. It adopts nothing.

### Ordered, with other shares (written down 09:23 UTC, before any row was read)

**The manager ordered it at 09:23 UTC at `d93fb649`, on five machines instead of seven,** because two are busy. Forms, tables, guesses and rules are unchanged:

| Machine | `MACHINE` | `STRANGERS` | `MINUTES` | Whole about |
| --- | --- | --- | --- | --- |
| `claude/shared-tree-lines-2`, `claude/week-bot-1`, `claude/anchored-1` | 1/3, 2/3, 3/3 | `"small second"` | 60 | 10:30 UTC |
| `claude/shared-tree-1`, `claude/exam-four-1` | 1/2, 2/2 | `"bot"` | 40 | 10:10 UTC |

- **Shares of three beside shares of two are fine:** the reader takes the rows as they lie and never counts machines, and in 30 rounds of both lists no table is played twice and no evening has two strangers (checked).
- **Three things beside the rules, deciding nothing,** in `read_told.py` before a row was read: the form that goes on against **today's bot told**, which was the best one at the strong tables; its lead **without `gut`**, because on the cards of `claude/search-road-1` nearly all of the word's gain came from that one kind; and the error with the two tables of one evening taken together, because two and three weak ones share their people and cards there and rule 1 counts them as two. If a rule comes out otherwise by that last error, the headline says so.

### The seven start lines as they were proposed (part 6 has named the form; each machine about 40 minutes and the last push, $0)

`look`: `W=$HOME/told-mixed bash docs/research/runs/council/alone/told_real.sh look`. The end is the script's own last headline. **The rows of the strong tables are gathered,** so the pack of the same name on the branch may be replaced.

**claude/shared-tree-1**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/shared-tree-1 TABLES="2 3" MACHINE=1/2 STRANGERS="bot" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

**claude/exam-four-1**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/exam-four-1 TABLES="2 3" MACHINE=2/2 STRANGERS="bot" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

**claude/shared-tree-lines-2**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/shared-tree-lines-2 TABLES="2 3" MACHINE=1/5 STRANGERS="small second" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

**claude/search-road-lines-2**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/search-road-lines-2 TABLES="2 3" MACHINE=2/5 STRANGERS="small second" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

**claude/search-road-lines-1**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/search-road-lines-1 TABLES="2 3" MACHINE=3/5 STRANGERS="small second" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

**claude/week-bot-1**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/week-bot-1 TABLES="2 3" MACHINE=4/5 STRANGERS="small second" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

**claude/anchored-1**

```bash
git fetch -q origin d93fb649c61c6e693b37f5769c2b129d83c6397c && git checkout -q --detach d93fb649c61c6e693b37f5769c2b129d83c6397c && COMMIT=d93fb649c61c6e693b37f5769c2b129d83c6397c W=$HOME/told-mixed BRANCH=claude/anchored-1 TABLES="2 3" MACHINE=5/5 STRANGERS="small second" MINUTES=40 FORMS="today today-told trim-rise-0.02 trim-third-rise-0.02-told" GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second" bash docs/research/runs/council/alone/told_real.sh
```

### The answer (read once, 10:21 UTC, when all five machines were done)

66 blocks, 1,056 sessions, 316,800 hands a form: 512 sessions with two weak ones (96 or 112 a kind), 544 with three (96 to 128). By stranger: `small` 25 blocks, `second` 20, the outside bot 21. The packs are those of the commits `38078f40`, `b1e892be`, `b0ba58f5`, `4d3d91a8` and `e82d04f6`; one setting everywhere, no block missing from a machine's own count, none there twice, none crashed. bb/100, priced:

| Over the plain file | folk | formula | `amateur` | `learned` | gut | **All five** | Hands open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Two weak:** the form that goes on | +8.4 ± 2.7 | +12.5 ± 2.2 | +12.7 ± 2.1 | +10.6 ± 2.2 | +21.9 ± 3.6 | **+13.21 ± 1.18** | 11.9% |
| Today's | +4.3 ± 1.2 | +3.1 ± 0.9 | +4.8 ± 1.1 | +3.2 ± 0.7 | +8.5 ± 1.9 | +4.77 ± 0.55 | 10.1% |
| Today's, told | +6.8 ± 1.4 | +6.7 ± 1.2 | +5.8 ± 1.3 | +5.4 ± 0.9 | +9.3 ± 2.1 | +6.79 ± 0.65 | 15.1% |
| B untold | +2.5 ± 1.2 | +2.1 ± 0.8 | +0.7 ± 0.6 | +0.6 ± 0.8 | +10.4 ± 2.3 | +3.27 ± 0.58 | 2.5% |
| **Three weak:** the form that goes on | +19.3 ± 3.0 | +20.9 ± 2.7 | +12.7 ± 2.8 | +16.8 ± 2.2 | +37.6 ± 4.1 | **+21.45 ± 1.35** | 20.1% |
| Today's | +8.7 ± 1.4 | +7.7 ± 1.0 | +5.4 ± 1.4 | +6.6 ± 1.0 | +12.2 ± 2.1 | +8.14 ± 0.65 | 16.9% |
| Today's, told | +9.9 ± 1.4 | +10.2 ± 1.2 | +8.0 ± 1.7 | +8.2 ± 1.2 | +13.0 ± 2.2 | +9.88 ± 0.71 | 23.5% |
| B untold | +5.3 ± 1.4 | +5.3 ± 1.3 | +4.1 ± 1.4 | +4.6 ± 0.9 | +19.7 ± 3.5 | +7.77 ± 0.87 | 6.5% |

| The form that goes on, less | Two weak | Three weak | **Both, half each** | By evening | Without `gut` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Today's** | +8.44 ± 1.07 | +13.32 ± 1.30 | **+10.88 ± 0.84** | ± 0.98 | +8.76 ± 0.84 |
| **Today's, told** | +6.42 ± 1.08 | +11.58 ± 1.33 | **+9.00 ± 0.86** | ± 1.01 | +6.61 ± 0.85 |
| **B untold** | +9.94 ± 1.07 | +13.68 ± 1.26 | **+11.81 ± 0.83** | ± 0.94 | +11.10 ± 0.87 |

**Rule 1 of part 5: it holds,** at both tables and together, and the careful error changes nothing. **Rule 3: `amateur` is no weak spot of this form,** +7.55 ± 1.68 over today's and +5.76 ± 1.77 over today's told.

What stands beside it and decides nothing:

- **The word does the work, not the braver words alone.** B untold is behind today's bot with two weak ones (-1.50 ± 0.65) and level with three (-0.36 ± 1.01).
- **Where the lead lies:** in hands with only weak ones still in, +8.57 ± 1.06 of the +8.44 with two and +13.40 ± 1.29 of the +13.32 with three. Beside a strong player it wins and loses nothing that shows.
- **When:** it grows with the evening. Over today's, hands 1 to 30 +1.3 ± 2.1 with two weak and +5.9 ± 2.9 with three, 31 to 100 +6.7 ± 2.1 and +11.2 ± 2.6, 101 to 300 +10.1 ± 1.4 and +15.2 ± 1.6.
- **In chips,** without the play-outs: over today's +8.25 ± 1.77 with two and +15.79 ± 2.12 with three.
- **`gut` helps, but it isn't the whole story:** it is the best kind by far, and four other kinds together still say +8.76 ± 0.84.

**Rows:** `told_real_mixed.tar.xz` here; unpacked, `read_told.py FOLDER real` gives these figures to the last digit. The sums over B untold and the ones without `gut` by table were worked out beside it from the same rows.
