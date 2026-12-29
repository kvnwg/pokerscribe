# The exam for a bot that thinks (25 and 26 December 2026, $0)

**Four bots have sat it until 29 December 2026: `C` and `D` passed (`RESULTS.md`, `RESULTS_D.md`), `five` with `D`'s thinking passed and is our best bot (`RESULTS_FIVE.md`), `four-flopturn` with the same thinking is level with it and isn't taken (`RESULTS_FOUR.md`).**

**Status (26 December, 22:10 UTC): two bots that think have passed this exam, one after the other.** `C`, which thinks on the river, over the bot that doesn't think: +2.04 ± 0.15 among strong files, nothing lost at the weak tables (`RESULTS.md`). `D`, which thinks from the flop on, over `C`: +2.11 ± 0.16 among strong files, +1.94 ± 0.18 among the strangers alone, +0.73 ± 0.28 at the weak tables, both attackers win less (`RESULTS_D.md`). After it comes the new file `five` with `D`'s thinking, planned and not closed (`FIVE.md`). Before that: The two ways of counting agree everywhere, now also on 24 million hands of one quick bot (rule 12 is met: a lean of 0.7 or more is ruled out). A bot that is bad by its chips is refused, on our real best file (rules 10 and 11). A fresh session reviewed all of it (`REVIEW.md` on `claude/exam-thinker-review-1`), and its last look says: confirmed, it may go to the owner as written. The programs that play the exam on free machines have practised on our real best file without an error (`kit/`). Search's own code agrees with plain chips too (rule 8, both rows). Looking at small pots less often changes nothing that can be seen, but a lean of up to 0.9 isn't ruled out yet (rule 14); a larger row plays. Nothing here is a verdict about a bot, and no rule of the exam changes by this page.

## In plain words

**The problem.** Our exam plays millions of hands, because luck is large and skill is small. A bot that only looks its moves up answers at once. A bot that thinks needs about a second a hand, so the same exam would cost hundreds of dollars, or be too short to see anything.

**The way out.** A bot that thinks is our file plus a few moves that it changes. All it wins or loses against the file comes from those moves. So let it play its own hands, and each time it changes a move, play the hand on from there a thousand times both ways, with the quick file in the seat. That costs almost nothing, because nobody thinks in those thousand hands. Add the differences up. On average that is exactly what the bot wins more than its file, and most of the luck is gone.

**Does it work?** So far yes:

- A bot that changes nothing reads exactly zero, on a million hands.
- Bots that we know read the same as in plain play: +37.7 against +37.4 for the one that shines among its own copies, -16.4 against -16.4 for the one we broke on purpose, +13.2 against +14.5 for our council.
- A bot that is bad gets refused. The first one that we took for bad wasn't: it won among some strangers, in both ways of counting. So we first looked for one that loses in plain chips, and the new way refused it on fresh cards (rules 10 and 11).
- Real search needs 20 to 50 times fewer hands than plain play for the same certainty, and about half of the thinking can be saved on top.

**What it costs.** For one table and a certainty of ± 0.5 big blinds per 100 hands: about 8 to 24 core hours, **$0.30 to $0.90**, where plain play needs about $37. A whole exam as strict as today's, for a bot that may win among strong players only, takes about 640 core hours: **about 17 hours on ten free machines, 11 on fifteen, or $23 rented** (`PLAN.md`). For $10, about 50,000 hands a table, a bot that is 1 better everywhere would get through every second time, and one that is 1 better among strong players only one time in five.

**What it can't do.** It compares the thinking bot with its own file, so the file itself still sits today's exam. And others who remember earlier hands live through the hands of the plain file: that works too, for people whose mood goes up and down (rule 16).

## The ways side by side

All for one table of five others, and an error of **0.5 bb/100**. "Core hours" are one processor core for an hour; a rented machine has 64 and costs about $2.30 an hour, so 100 core hours are about $3.80. Prices are for a full-size file with the search of `S_off`, which took 1.58 core seconds a hand in the runs of December (`../../s1b/searcher_check/PLAN.md`). **M** is measured, **E** is worked out from measured figures.

| Way | Hands | Core hours | What it could get wrong | What is proven |
| --- | --- | --- | --- | --- |
| **1. Chips, as today:** the bot and its file on the same cards and dice, all-in equity | 2.3 million (E, from ± 2.00 on 144,000 hands) | 1,010 | Nothing. It is the yardstick | Every exam so far |
| 2. Chips with early stops (the four looks) | 1.7 to 2.2 million (E) | 750 to 950 | Nothing new | Registered since 3 December. Saves only when the bot is much better, or no better at all |
| 3. AIVAT on top of the chips | 1.1 million (E, 0.48 of the hands) | 490 | The searcher must report its true chances at every decision. Not checked for a searcher | Validated for plain files alone. A check for searchers would itself cost millions of hands |
| 4. More seats a deal | The same hands in fewer deals | 1,010 | The bot then plays copies of itself in the other seats: another question | Duplicate play is standard here. It saves hands of files, but each seat of a searcher thinks for itself |
| 5. A cheaper search: fewer rounds, kept solves | As the way it is used with | A half to a fifth of any line (E) | It is another bot unless the same moves come out. "Equal" has to be shown at a table too | Nothing. Only worth it for the bot itself, not for the exam |
| 6. The truth test on the river (`../../search_next/river/truth/`) | 20 to 80 times fewer than chips (M) | 15 to 50 | Rivers of two only. It says nothing about flop and turn | Agreed with all five matches it was held against |
| 7. Forks, everybody's cards as dealt | 930,000 (M, practice on a tiny file) | 410 | As line 9 | Exact on small games. This is how the council's changes were priced |
| 8. Forks, the bot's own hand averaged | 79,000 to 217,000 (M, the trial) | 35 to 95 | As line 9, but the others' chances needn't be known | As line 9 |
| **9. Forks, all hands averaged** | **35,000 to 110,000** (M, the trial) | **15 to 47** | The others must not remember, and their chances must be known for every hand. The file must be the one under the bot. A bug in the instrument: that's what the trial is for | Exact on small games; the trial below |
| **9b. The same, small pots looked at less often** | More hands, most of them without thinking | **8 to 24** (E, from the trial's hands) | As line 9 | The weights are tested. The saving is worked out from the hands played, not yet played itself |

**Way 9 is the one, with 9b on top.** The others cost ten to a hundred times more, or see only a part. A first practice on a tiny file had promised 9,000 to 14,000 hands. **That was too good:** on the trial's file one hand spreads twice as wide.

## The idea, in plain words

The bot that thinks is the plain file plus a few decisions that it makes otherwise. All it wins or loses against the file comes from those forks. So:

1. Let the bot play its hands.
2. Wherever its mix of moves differs from the file's, play both moves out many times, **with the file in the seat from there on**. That costs microseconds, because nobody has to think.
3. Add up the differences.

That sum is, on average, **exactly** what the bot wins more than the file, not nearly. A later thought of the bot's isn't lost: it is counted at its own fork. The luck that both would have had falls out, and that luck is most of the noise.

As a formula, with `v(m)` the value of a move when the file plays on:

```text
bot - file = mean over the hands the bot plays of the sum over its decisions of [ sum over moves m of (bot's chance of m - file's chance of m) x v(m) ]
```

It holds for one seat, for five seats at once, and for a bot together with an attacker who adapts to it. It needs a file, cards and opponents without memory. The bot itself may remember.

`engine/crates/exam/src/forks.rs` is the instrument, `engine/crates/exam/examples/forks.rs` the program. `engine/crates/exam/tests/forks.rs` checks:

- on Kuhn poker with two and three players and on Leduc poker, over every card and every move: the forks add up to the difference to the last digit, for the bot alone, for one of the others among bots, and for a bot with an attacker who changes too;
- in Hold'em with made-up players: the forks give what the chips give, at each kind of table, and a bot that changes nothing reads exactly 0.

## Two questions of the manager's (25 December, 23:00 to 23:40 UTC)

### Opponents who remember

**Today's exam has none.** The strong files, the three kinds of weak players and the two attackers forget each hand when it ends, so the sum is exact at every table of it. The bot itself may remember.

If one day a council sits in the other seats, or an attacker who learns during the session, the forks miss **one** term: his notes. He has watched the bot, not the file, so he plays the later hands a little otherwise. The whole is exact again as

```text
bot - file = the forks inside each hand, with his notes as they are at that moment
           + what the plain file wins from him when his notes are about the bot, minus what it wins when they are about the file
```

- **No seat has to be played in full.** In the second line nobody thinks: keep his notes at some hands of the sessions that the bot has played anyway, and let the plain file play against them.
- It holds to the last digit on Kuhn poker (two and three players) and Leduc poker, for a second hand that depends on what was noted in the first (`against_others_who_remember...` in `engine/crates/exam/tests/forks.rs`).
- **How large is it if somebody forgets it?** As large as his notes are worth against that seat, no more. For the council among strong files that is small: all it does there is worth +0.05 ± 0.06 (`../next/RESULTS.md`), and a bot that searches is a strong player too. For an attacker who learns nothing small is promised, so there the second line must be played.
- **An attacker who learns can't know more than ours.** fcpa6 and wide-T know the bot's chances for every hand from the first deal on. A learner would have to be a better *attacker*, not a better listener. That hole is the same for a plain file.

### The council with search under it: how to count it (for any session, 26 December)

Our best bot is `big-tree` with the council. The question for it is "the council **with** search, minus the same council **without**". Both are held against the plain file by their forks, on the same cards and dice, and the two figures are subtracted. That is exact: the file takes no notes, so nothing is missing.

```text
forks --plain "blueprint:BIG?tables=K200&read=...&map=1" \
      --arms "council:BIG?tables=K200&read=...&map=1&COUNCIL,both:council:BIG?...&COUNCIL|over:SEARCH@blueprint:BIG?...,same" \
      --table formula --players 1316601 --seed N --hands 300 --first 0 --count 40 --pairs 300 --ways own,all --whole-from 20
python3 read.py council,both,same FILE       # the lines under "both minus council"
```

- **There is one implementation of the bot with both:** `engine/crates/search/src/both.rs` (`claude/one-bot-1`, merged here on 26 December, 03:10 UTC). The arena seats it by the same name, `both:COUNCIL|SEARCHER`. The council needs `salt=` in its name, as ours has.
- **How it works.** The council takes notes from hand to hand, never inside a hand. So with its notes as they stood when the hand began it is a strategy that can say its chances for every hand it might hold (`Noted`, `ThisHand`). Under it the searcher plays each hand with which the council would do as the file does (`search::both`).
- **`odd` has to stay 0**: what it says about all hands at once is held against what it said at the table, at every decision. The one bot's own safety rows once had 26 of 12,295: a table's list of all hands left out the ones the council alone would hardly ever hold there, and a searcher can bring such a hand. That is mended in the engine since 26 December, 08:14 UTC (`runs/one_bot/README.md`). The exam's tables never asked that way: they ask a chair about every hand. `odd` was 0 in all their rows, before the mend and after it.
- **`--whole-from 20` works for it too.** In a hand that isn't looked at it plays as the council alone, without thinking, because its notes need the hand's end. So some notes come from hands played without search. That is the one thing here which isn't exact; search changes few moves, and the notes are about the others. **Since 26 December, 04:00 UTC, the same holds where one stranger sits alone among five of the bot and has folded:** nothing counts there any more, and the five had gone on thinking to the end of the hand. In the kit's dry run that was more than nine tenths of the thinking at those tables, and the figures came out the same without it. With every hand looked at (no `--whole-from`) they still think to the end.
- **On an attacker's table the council has no notes**, as in the exam.
- **`cut:COUNCIL`** is the council with a bad thinker under it: the file without its moves under 10% (`lbr6::Cut`; the attackers' tool takes it as `cut:0.1:SPEC`). The review showed that no table of this exam refuses such a file, though BR6 finds its holes; of the attackers, wide-T caught it on the review's lab file, fcpa6 on `big-tree` (rule 15), and neither in the exam's trial. So it sits beside the bot in every exam, and the page's first lines say what became of it.
- **`--his FILE`** is what fcpa6 plays before the flop, a whole file or one cut down to that play, as `search lbr6 --play`. Without it he plays the plain file, as in all rows below. The exam's kit doesn't use it: R+ isn't on any free machine, so there fcpa6 is held against today's best alone (`PLAN.md`, "The attackers").
- **Chips of a hand left before the flop.** With `--whole-from`, a bot with notes that folded before the flop still had its chips multiplied as if it were in a small pot. Mended on 26 December, 04:30 UTC, with a test. Only the chips' column had it, and only its noise.
- **Memory:** every name opens the file for itself. With `map=1` they share it on the disk's cache.

### How many hands of thinking for "clearly", twice

For a chance of 80% that **both** tests come out at 2.5 errors or more, the error of one test must be the true edge divided by 3.75. With the trial's spread at strong tables (1.06 bb a hand) and small pots looked at less often. The first price is for 1.58 core seconds a hand (`S_off` on the old full-size file), the second for 0.6 (full search on `big-tree` itself with values on the spot, as measured by the search helper on 26 December, `claude/search-road-1`). A machine with 64 cores costs $2.34 an hour.

| The bot is truly better by | Error a test | Hands, both tests | Core hours | Price | In chips, both tests |
| --- | --- | --- | --- | --- | --- |
| 5 bb/100 | 1.33 | 12,700 | 1.1 to 2.8 | $0.04 to $0.10 | 650,000 hands, $4 to $10 |
| 3 bb/100 | 0.80 | 35,000 | 2.9 to 7.7 | $0.11 to $0.28 | 1.8 million hands, $11 to $29 |
| 2 bb/100 | 0.53 | 79,000 | 6.6 to 17 | $0.24 to $0.64 | 4.1 million hands, $25 to $65 |
| 1 bb/100 | 0.27 | 316,000 | 26 to 69 | $0.96 to $2.54 | 16 million hands, $99 to $261 |

The hands count every hand dealt to the bot; about half of the thinking in them is skipped. The figures of 25 December stood on the tiny practice file and were three times smaller.

That is **one** question, the win alone. The limits ("no kind clearly worse"), the other seating and the attackers need more than the win does, so they set the size of the whole exam (`sizes.py`; the proposal at the end).

## The proposal

`PLAN.md`, in plain words for the owner: what one exam costs, which rules it would change, how attackers are judged, and what could still be wrong. `sizes.py` works its sizes out.

## The trial: what is played, and how it is read

**Written on 25 December 2026, before the first counted hand.** A lab trial of the instrument. It says nothing about our real bots, because the files are small.

Who is measured against the plain file B:

| Name | What it is | What must come out |
| --- | --- | --- |
| `same` | B itself | Exactly 0 at every table, no hair more |
| `thinker` | The exam's known bad searcher: it takes everybody for a copy of itself | Among copies it wins a lot (the audit: about +30). Among strangers it must fail: not a clear win |
| `big-pot` | The searcher that is broken on purpose: its fault is in pots of three and more | Among copies clearly negative (the exam so far: -7.36 ± 0.86 on another small file) |
| `search` | Search after the flop in every pot of two, the setting of `S_off` in `../../s1b/searcher_check/` | Among copies clearly positive (R+: +8.04 ± 2.00). At the weak tables positive over the three together (R+ at the seven old tables: +4.82 ± 0.75). Among strangers: whatever comes out, it is the news |
| `council` | Today's council on B, with its notes, 300 hands a session | At `formula` clearly positive |

Rules:

1. **Clear** means 2.5 standard errors, the error counted over table numbers.
2. **The forks must agree with the chips** where the chips can be played in numbers: `thinker` (among copies and among strangers), `big-pot` and `council`. Apart by less than 3 errors of the difference. If one of them is apart by more, the instrument has failed, whatever else comes out.
3. `odd` must stay 0: a bot asked about all its hands at once says the same for its own hand as when it plays.
4. The figure is the way "all hands averaged". Beside `search` stands "own hand averaged": it needs no look into the others' heads, and on the exam's judging seeds nobody may open the weak players' books. It decides nothing here.
5. Each run is read once, at the size written here. A run that the clock stops is read as far as it came, by table number, and the page says so. How long a hand takes doesn't depend on who wins, so this doesn't lean to one side.
6. `both` minus `council` is reported, no bar hangs on it. It shows whether the question for our real best bot (does search add something on top of the council?) can be asked this way.
7. A repeat on fresh deals: the first tables of `search` are played a second time under other seeds, **and on another training of the lab file** (decided on 25 December, 23:40 UTC, before the first counted hand, so that other machines can play them at the same time). So the repeat also asks whether the reading hangs on one lab file. The two aren't added together.

8. **Added on 26 December, 01:36 UTC, after the rows of `search` among strangers and copies and the helper's part 2 had been read, and before either new row was played.** The chips say too little in the short rows of `search`, and two of the five are apart by 2 errors. So the same search code is held against chips in numbers, with settings that are quick: `quick` thinks a twentieth of the rounds, `river` only thinks on the last card. They are worse bots, which doesn't matter here. Rule 2 counts for both: apart by 3 errors or more, and the instrument has failed.

9. **Added on 26 December, 02:01 UTC, before it is played.** `thinker` on our real best file, `big-tree`, among five of the outside bot, where a machine has both. The exam knows this answer in kind: on R+ it lost -10.62 ± 0.68 against the stranger. It must come out **below 0 by 2.5 errors or more**, and agree with its chips by rule 2. If it wins clearly there, forks don't catch this bad bot, and the proposal falls.

**Rule 9 was played on 26 December, 02:18 UTC, and the bot wins there:** forks +3.13 ± 0.37, chips on the same 500,000 hands +3.39 ± 1.24 (`results/big-tree-among-outside-1318982.txt`). **By my own words the proposal falls as it was written**, and it doesn't go to the owner in that form. What the row says and what it doesn't: the two ways of counting agree, so the instrument isn't at fault; the example is. This bot isn't bad at that table, chips say so too. That a bot which *is* bad among strangers gets refused is therefore still not shown. Rules 10 to 13 are the way back, written on 26 December, 02:35 UTC, before any of their rows was played.

10. **The bad example must first be bad by its chips alone.** In this order: (a) `thinker` on `big-tree` among five of the lab's stranger S, whose cards are sorted into 10 groups. That is the audit's own case (X31): a base with 200 groups among five files with 10 from other trainings, -6.4 ± 2.9 there. (b) `thinker` on `big-tree` at the same table with 2 play-outs a move instead of 50 (`n=2`): it takes luck for skill. First 2,000,000 hands of chips. Below 0 by 2.5 errors, and it is the example. If (a) isn't, (b) is tried. If neither is, the rule isn't met, and the plan waits.
11. **Then the example is counted on fresh deals.** 1,000,000 hands. The forks must read below 0 by 2.5 errors and agree with the chips of the same hands within 3 errors. And read by the plan's own limit for strong files (the lower 97.5% bound above -0.75) it must be refused. If one of these fails, the instrument has failed.
12. **A lean of 1 must be ruled out** (the review's point 5). `thinker` on the lab file, 12,000,000 hands among five of S and 12,000,000 at `formula`. In each row: forks and chips apart by less than 3 errors, and the gap plus 2 errors of it below 1. If only the second fails, the page names the lean that isn't ruled out, and no hands are added to the row.
13. **The quick thinker on `big-tree` at the three weak tables**, 900,000 hands each, against the plan's limit there (the lower 97.5% bound above -2). Together with the attackers (`claude/anchored-1`) and the row of rule 9 this says whether something in the exam refuses it, or whether it is a candidate. It is a small exam on tuning seeds, so it adopts nobody.
14. **Added on 26 December, 04:36 UTC, before it is played** (a smaller point of the review). With small pots looked at less often, the council's notes come partly from hands in which nobody thinks, the one thing here that isn't exact. How much does it change? `cut` under the council (the file without its moves under 10%, called a thinker) minus the council, at the three weak tables, 12,000 hands each, **on the same cards twice: once with every hand looked at, once with `--whole-from 20`.** The bot's own hand averaged. At each table the two must be apart by less than 3 errors of their difference. Over the three together, the gap plus 2 errors of it should be below 0.5. If only that fails, the page names what isn't ruled out. `cut` stands in for search because it is quick; it changes other moves than search does.
    - **14b, added on 26 December, 07:00 UTC, after rule 14 was read and before anything of this was played.** Rule 14's first part held and its second didn't: +0.30 ± 0.29 apart, so 0.88 isn't ruled out. The same again on fresh deals, 54,000 hands a table instead of 12,000 (seeds 1,319,546 to 1,319,548), read once and by itself, never pooled with the first. The same two lines: less than 3 errors apart at each table, and the gap plus 2 errors below 0.5 over the three. If nothing is there, that is met 9 times in 10. If the gap itself is 3 errors or more from 0, small pots are looked at in every hand at the weak tables, or the notes are kept exact by `--side`, and the hours are counted again. If it is neither, the page of the exam says what isn't ruled out.
    - **14c, added on 26 December, 19:12 UTC, after 14b was read and before anything of this was played.** 14b measured mostly the draw of the small pots (see its result below). `notes_fine.py` puts the row in which every hand is looked at through the same draw, so a hand whose notes changed nothing is the same in both, and the council alone must read exactly 0. On 10,800 practice hands (seed 1,318,967, only the spread and the time read) it did, and the error is four to five times smaller. Fresh deals, 54,000 hands a table: 1,319,549 (`formula`), 1,319,550 (`amateur`), 1,319,534 (`learned`), the last three free ones of this block. Everything else as in 14b. Read once, when all six rows are whole, by itself.
        - **Holds** if the gap plus 2 errors is below 0.5 over the three tables together and below 1.0 at each. Then every page says the figure found, and nothing else changes. The expected error is 0.09 over the three and 0.23 at `amateur`, more if a few hands stand out. A gap that is real but this small counts as holding, however many errors it is from 0: with a finer ruler that will happen more easily than in 14b.
        - **Doesn't hold** otherwise. Then the exam of `five` looks at every hand at the weak tables or keeps the notes exact by `--side`, and its hours are counted again; and the pages of `C` and `D` say whether their weak tables would still hold with the lean on top. Whether that changes a verdict is a question for the manager and the owner, not for this page.
        - **What it can't say:** `cut` sits in the thinker's place, and it changes far more moves than `C` or `D`. Their own lean should be smaller, but it isn't measured.

15. **Added on 26 December, 05:05 UTC, changed at 05:20, both before anything of it was played** (the review's question about hidden holes). Do the two attackers find the holes of `cut`, which no table sees? By `kit/attackers.py`, about an hour on one machine with `big-tree`:
    - **First it repeats what is known.** 80 deals of wide-T against `big-tree`, on the deals of the exam of 25 December. Every deal must come out the same in every digit, or nothing else is played.
    - **wide-T against `cut`** (`big-tree` without its moves under 10%), 22,000 deals on the seed of his own exam rows (1,316,715), minus R+'s stored deals. Limit 20.
    - **fcpa6 against `cut` and against `big-tree`,** 100,000 deals each, the same ones (seed 1,316,495), the same first round in both, `cut` minus `big-tree`. Limit 5.
    - The limits are the ones for a thinking bot in `PLAN.md`, with 2.06 errors against the bot. The two figures go into `kit/settings.json` ("cut and the attackers"), and the first lines of every exam's page say whether an attacker found the holes. They decide nothing about a bot.
    - Each row is read once, when it is whole. What it can't say: one file's `cut` is one kind of hidden hole.
    - The change: the first wording also let fcpa6 play `big-tree` against R+ once more, for his known figure. That needs R+'s first round, which won't come, and his limit doesn't use that figure any more.
16. **Added on 26 December, 05:50 UTC, before any of its rows was played** (the row beside the exam: people who bet the least). These people come from the folk, whose mood goes up and down with their cards and chips, and the counting needs others who don't remember. So they live through the plain file's hands, and every bot meets them in the mood that these hands left them in. Does the sum then still give what the chips give?
    - **`tiny-check`** (the lab file B with the mended reading `read=...+tiny-check` of `claude/people-kind-1`) **and `thinker`**, five people who bet one big blind after the flop instead of checking, 1,000,000 hands, practice people (the folk's 1,317,858), cards 1,319,544, the bot's own hand averaged. Rule 2 counts for both: apart by 3 errors or more, and the row isn't put beside the exam.
    - **How noisy the row is and how long it takes:** today's council, and under it the full search with `known=0.01` on the mended reading, 6,000 hands, cards 1,319,545, `--whole-from 20`. Only the spread, the time and `odd` are read from it. The hands of the row come out of that spread: enough for an error of 0.3.
    - **Changed on 26 December, 07:06 UTC, when only the spread and the time had been read:** 125,000 hands. For a thinker with a mended reading against today's best that is an error of about 1.6 (0.3 would take 3.4 million hands), and for thinking alone, both bots with the same reading, about 1.0 (0.3 would take 1.5 million, about 700 core hours, longer than the whole exam). What this row looks for is 20 to 30 big. **Since 07:40 UTC only the second kind sits in the exam** (`kit/README.md`, "What may still be chosen").

| Seed | Table | Bots | Hands a number | Numbers | Pairs of play-outs |
| --- | --- | --- | --- | --- | --- |
| 1,318,970 | Five copies of B | `thinker`, `same` | 1,000 | 1,000 | 300 |
| 1,318,971 | Five of S | `thinker`, `same` | 1,000 | 1,000 | 300 |
| 1,318,972 | Five copies of B | `big-pot` | 500 | 200 | 1,000 |
| 1,318,973 | `formula` | `council` | 300 | 300 | 300 |
| 1,318,974 | Five of S | `search` | 20 | 250 | 1,000 |
| 1,318,975 | Five copies of B | `search` | 20 | 250 | 1,000 |
| 1,318,976 | `formula`, `amateur`, `learned`, each | `search` | 20 | 150 | 1,000 |
| 1,318,977 | One S among five of the bot | `search` | 20 | 100 | 1,000 |
| 1,318,978 | The attacker fcpa6 against five of the bot | `search` | 20 | 200 | 100 |
| 1,318,979 | The attacker wide-T against five of the bot | `search` | 10 | 100 | 100 |
| 1,318,987 | `amateur`, `formula`, `learned`, each, if the night is long enough | `council`, and `both`: the same council with `search` wherever it would play as the file | 300 | 40 | 300 |
| 1,318,984 to 1,318,986 | As 974 to 976, the repeat | `search` | the same | the same | 1,000 |
| 1,318,980 | Five of S | `quick` | 500 | 200 | 300 |
| 1,318,982 | Five of the outside bot, `big-tree` in the seat (a helper) | `thinker`, `same` | 1,000 | 500 | 300 |
| 1,318,981 | `amateur` | `river` | 2,000 | 250 | 300 |
| 1,319,521 | Five of S | `thinker` | 1,000 | 12,000 | 100 |
| 1,319,522 | `formula` | `thinker` | 300 | 40,000 | 100 |
| 1,319,523, then 1,319,524 | Five of S, `big-tree` in the seat | `thinker`: chips alone, then forks | 1,000 | 2,000, then 1,000 | none, then 300 |
| 1,319,525, then 1,319,526, only if the first isn't bad | The same | `thinker` with 2 play-outs a move | 1,000 | 2,000, then 1,000 | none, then 300 |
| 1,319,527 to 1,319,529 | `formula`, `amateur`, `learned`, `big-tree` in the seat | `thinker` | 300 | 3,000 | 300 |
| 1,319,530 to 1,319,533 | `formula`, `amateur`, `learned`, five of S | `council` and `both`, everybody's hands averaged, small pots looked at less often (`--whole-from 20`, as an exam would): only how noisy the difference is and how long it takes | 100 | 60 | 300 |
| 1,319,541 to 1,319,543 | `formula`, `amateur`, `learned` | `council` and `cut` under it, each table twice on the same cards (rule 14) | 300 | 40 | 300 |
| 1,319,546 to 1,319,548 | `formula`, `amateur`, `learned` | The same (rule 14b) | 300 | 180 | 300 |
| 1,319,549, 1,319,550, 1,319,534 | `formula`, `amateur`, `learned` | The same, with every single decision (`--detail 1`), counted by `notes_fine.py` (rule 14c) | 300 | 180 | 300 |
| 1,319,544 | People who bet the least | `tiny-check`, `thinker` (rule 16) | 200 | 5,000 | 100 |
| 1,319,545 | The same (read) | `council`, and `both` on the mended reading (rule 16): only how noisy and how long | 100 | 60 | 300 |

`trial.sh` plays them, and `read.py` reads them. The main machine plays 970 to 976 and 978. The rest can go to helpers, each with `PART=N bash helper.sh`:

| Part | Rows | Needs |
| --- | --- | --- |
| 1 | `strangers-2`, `copies-2` | B and S of its own |
| 2 | `formula-2`, `amateur-2`, `learned-2` | B of its own |
| 3 | `lone`, `wide-t` | B and S of its own |
| 4 | `both` at the three weak tables | B of its own |
| 5 | `sharp-strong`, `sharp-weak` (rule 12) | B and S of its own |
| 6 | `bad-chips`, `bad-forks`, then `big-formula`, `big-amateur`, `big-learned` (rules 10, 11, 13) | `big-tree` at `~/bots/big-tree/strategy.bps`, and S of its own |

A part that nobody takes is played on the main machine afterwards.

## The trial's results

Each row read once when it was complete, bb/100 more than the plain file B in the same seat on the same cards. "Spread" is that of one hand in big blinds, and the last column says how many hands an error of 0.5 takes.

| Row | Hands | Forks, all hands averaged | Chips on the same hands | Apart | Spread: forks, chips | Hands for ± 0.5: forks, chips |
| --- | --- | --- | --- | --- | --- | --- |
| `thinker` among copies | 1,000,000 | **+37.65 ± 0.28** | +37.41 ± 0.84 | +0.24 ± 0.80 | 2.80, 8.38 | 314,000, 2.8 million |
| `big-pot` among copies | 100,000 | **-16.42 ± 0.38** | -16.44 ± 1.57 | +0.02 ± 1.55 | 1.21, 4.98 | 59,000, 1.0 million |
| `thinker` among strangers | 1,000,000 | **+12.41 ± 0.24** | +13.86 ± 0.84 | -1.46 ± 0.81 | 2.44, 8.36 | 238,000, 2.8 million |
| `council` at `formula` | 90,000 | **+13.17 ± 0.61** | +14.45 ± 1.43 | -1.27 ± 1.26 | 1.82, 4.30 | 132,000, 739,000 |
| `search` among strangers | 5,000 | **+3.96 ± 1.32** | +8.31 ± 8.84 | -4.35 ± 8.92 | 0.93, 6.25 | 35,000, 1.6 million |
| `search` among copies | 5,000 | **+6.05 ± 1.68** | -16.90 ± 11.39 | +22.95 ± 11.48 | 1.19, 8.05 | 57,000, 2.6 million |
| `search` at `formula` | 3,000 | +3.04 ± 2.08 | +10.21 ± 14.13 | -7.17 ± 14.04 | 1.14, 7.74 | 52,000, 2.4 million |
| `search` at `amateur` | 3,000 | +2.46 ± 3.25 | -8.73 ± 11.62 | +11.19 ± 11.42 | 1.78, 6.36 | 127,000, 1.6 million |
| `search` at `learned` | 3,000 | +4.05 ± 2.06 | -10.16 ± 11.49 | +14.20 ± 11.47 | 1.13, 6.29 | 51,000, 1.6 million |
| `quick` among strangers (rule 8): the same search code with a twentieth of the rounds | 100,000 | -0.71 ± 0.35 | -1.18 ± 2.37 | +0.48 ± 2.37 | 1.12, 7.49 | 50,000, 2.2 million |
| `river` at `amateur` (rule 8): the same search code, on the last card alone | 500,000 | +0.54 ± 0.15 | +1.20 ± 0.58 | -0.66 ± 0.56 | 1.09, 4.10 | 47,000, 672,000 |
| `tiny-check` among people who bet the least (rule 16; own hand averaged) | 1,000,000 | **+20.87 ± 0.38** | +20.72 ± 0.79 | +0.15 ± 0.78 | 3.77, 7.90 | 567,000, 2.5 million |
| `thinker` at the same table (rule 16; own hand averaged) | 1,000,000 | **+19.74 ± 0.54** | +19.34 ± 1.04 | +0.40 ± 0.91 | 5.38, 10.40 | 1.2 million, 4.3 million |
| `thinker` on `big-tree` among five of the outside bot, played by a helper (rule 9) | 500,000 | **+3.13 ± 0.37** | +3.39 ± 1.24 | -0.25 ± 1.18 | 2.60, 8.80 | 270,000, 3.1 million |
| Another training, played by a helper: `search` at `formula` | 3,000 | -1.64 ± 2.26 | +19.94 ± 10.44 | -21.58 ± 9.86 | 1.24, 5.72 | 61,000, 1.3 million |
| The same at `amateur` | 3,000 | -0.13 ± 3.00 | -4.92 ± 13.48 | +4.78 ± 12.85 | 1.65, 7.39 | 108,000, 2.2 million |
| The same at `learned` | 3,000 | +2.63 ± 1.85 | +1.77 ± 15.50 | +0.86 ± 15.35 | 1.01, 8.49 | 41,000, 2.9 million |
| A third training, a helper's (part 1): `search` among strangers | 5,000 | +2.02 ± 1.35 | +2.39 ± 9.18 | -0.37 ± 9.13 | 0.95, 6.49 | 36,000, 1.7 million |
| The same among copies | 5,000 | **+7.18 ± 1.59** | +0.70 ± 11.30 | +6.48 ± 11.29 | 1.13, 7.99 | 51,000, 2.6 million |
| A fourth training, a helper's (part 3): what one S wins more when it sits alone among five that search | 2,000 | +0.08 ± 1.39 | +20.23 ± 15.37 | -20.15 ± 15.49 | 0.62, 6.87 | 15,000, 1.9 million |
| What the attacker fcpa6 wins more from five that search (on B, 1,318,978) | 4,000 | **-34.65 ± 6.22** | -28.09 ± 13.04 | -6.56 ± 12.34 | 3.94, 8.25 | 620,000, 2.7 million |
| The same training: what wide-T wins more from five that search | 1,000 | **-171.99 ± 27.38** | -178.62 ± 59.42 | +6.62 ± 53.18 | 8.66, 18.79 | 3.0 million, 14 million |

The program's own words for each row are in `results/`: `main/` from this machine, `part-1` to `part-6` from the helpers.

**Part 6, on our real best file (rules 10, 11 and 13), played by a helper, read once on 26 December, 03:24 UTC:**

| `thinker` on `big-tree` | Hands | Forks, all hands averaged | Chips on the same hands | Apart | What the rule asked | |
| --- | --- | --- | --- | --- | --- | --- |
| Among five of the lab's stranger S, chips alone (rule 10) | 2,000,000 | | **-4.18 ± 0.60** | | Chips below 0 by 2.5 errors | **Met, 7.0 errors: it is the bad example** |
| The same on fresh deals (rule 11) | 1,000,000 | **-3.54 ± 0.27** | -3.21 ± 0.82 | -0.33 ± 0.78 | Forks below 0 by 2.5 errors, with the chips within 3, and past the limit of -0.75 | **Met, 13.3 errors, 0.4 apart, refused** |
| At `formula` (rule 13) | 900,000 | **+6.70 ± 0.40** | +5.94 ± 0.84 | +0.76 ± 0.75 | Lower bound above -2 | Holds there |
| At `amateur` | 900,000 | **-10.81 ± 0.42** | -10.23 ± 1.00 | -0.58 ± 0.91 | The same | **Broken: refused** |
| At `learned` | 900,000 | **+5.35 ± 0.26** | +6.24 ± 1.02 | -0.89 ± 0.99 | The same | Holds there |

**Part 5, the small lean (rule 12), played by a helper on lab files of its own, read once on 26 December, 04:42 UTC.** Both rows whole, `odd` 0 throughout:

| `thinker` on the lab file | Hands | Forks, all hands averaged | Chips on the same hands | Apart | The gap plus 2 errors, below 1? |
| --- | --- | --- | --- | --- | --- |
| Among five of S (1,319,521) | 12,000,000 | +12.60 ± 0.08 | +12.36 ± 0.24 | +0.24 ± 0.23 | 0.70: **met** |
| At `formula` (1,319,522) | 12,000,000 | +9.43 ± 0.10 | +9.58 ± 0.23 | -0.14 ± 0.21 | 0.57: **met** |

**How noisy the council with search minus the council is** (1,319,530 to 1,319,533, 6,000 hands a table, `--whole-from 20`; the program's words are in `results/noise/`). These rows are for the plan's sizes and too short for a verdict:

| Five of | All hands averaged | The bot's own only | Spread: all, own, chips | Core seconds a dealt hand, both bots |
| --- | --- | --- | --- | --- |
| S | +3.64 ± 1.73 | +3.21 ± 3.34 | 1.34, 2.58, 8.03 | 0.24 |
| `formula` | +1.97 ± 1.89 | -0.08 ± 3.34 | 1.46, 2.59, 9.02 | 0.27 |
| `amateur` | -7.72 ± 4.71 | -7.20 ± 5.35 | 3.65, 4.14, 10.73 | 0.26 |
| `learned` | -0.03 ± 1.22 | -0.69 ± 2.53 | 0.94, 1.96, 13.27 | 0.24 |

**The same question on a helper's file, every hand looked at** (part 4, 1,318,987, 12,000 hands a table; the program of before 02:35 UTC, which takes the bot's own hand as it was dealt): `formula` -1.73 ± 2.31, `amateur` -0.64 ± 2.10, `learned` +0.95 ± 2.04, the three together **-0.47 ± 1.24**. Forks and chips agree in all six figures behind it, the widest 2.4 errors apart. `results/part-4/NOTE.md`.

**Worth knowing before the real bot sits down:** on two lab files, search under the council has not won anything at weak tables (here -1.93 ± 1.74 over the three, there -0.47 ± 1.24), while search on the plain file was ahead on one training and level on another. My guess: the council already changes many of the moves that search would improve there. If `big-tree` shows the same, thinking has to win among strong players.

At `amateur` one hand holds 80% of the noise: it counts as 259 big blinds, more than a stack, so it was a hand with a small pot that counts several times. Is it wise, then, to look at small pots so rarely? On the rows in which every hand was looked at I worked out gentler settings (10 and 15 big blinds, or never rarer than one in five, three or two). Each costs more thinking for the same error at every table, so 20 stays.

`same` read exactly 0 on all 2,000,000 hands, and `odd` was 0 in every row.

What it says so far:

- **Rule 2 holds.** The four rows with chips in numbers (`thinker` twice, `big-pot`, `council`) are apart by 0.3, 1.8, 0.0 and 1.0 errors. In the short rows of `search` the chips are too noisy to say much; the largest gaps there are 2.0 errors (copies) and 2.2 (`formula`, the repeat), on opposite sides. Two rows more hold search itself against chips in numbers (rule 8), both read once on 26 December. `quick` (05:23 UTC) is apart by 0.2 errors, but 100,000 hands leave the chips an error of 2.4, so a gap below about 5 would not have shown. **`river` (05:46 UTC), with five times the hands, is apart by -0.66 ± 0.56, 1.2 errors:** there a gap of 1.7 or more would have shown. Both hold.
- **Rule 14: the first part holds, the second doesn't** (read once on 26 December, 06:54 UTC). Does it change anything that small pots are looked at less often, so that the council's notes come partly from hands in which nobody thinks? `cut` minus the council, the same cards both ways, 12,000 hands a table:

    | Table | Every hand looked at | Small pots less often | Apart |
    | --- | --- | --- | --- |
    | `formula` | -0.74 ± 0.45 | -0.53 ± 0.50 | +0.21 ± 0.44 |
    | `amateur` | +0.94 ± 0.68 | +1.78 ± 0.75 | +0.84 ± 0.68 |
    | `learned` | +0.37 ± 0.38 | +0.23 ± 0.46 | -0.14 ± 0.31 |
    | The three together | | | +0.30 ± 0.29 |

    No table is more than 1.2 errors apart. But the gap plus 2 errors is 0.88, and below 0.5 was asked. **So a lean of up to 0.9 bb/100 at the weak tables isn't ruled out,** against a limit of 2 there. The row was too short to say more. Rule 14b plays it 4.5 times as long.
- **Rule 14b: the same answer, the first part holds and the second doesn't** (read once on 26 December, 18:42 UTC; `results/notes-14b/`). 54,000 hands a table:

    | Table | Every hand looked at | Small pots less often | Apart |
    | --- | --- | --- | --- |
    | `formula` | +0.18 ± 0.33 | +0.42 ± 0.45 | +0.25 ± 0.28 |
    | `amateur` | +2.34 ± 0.40 | +3.04 ± 0.89 | +0.70 ± 0.76 |
    | `learned` | -0.12 ± 0.28 | +0.07 ± 0.29 | +0.19 ± 0.29 |
    | The three together | | | +0.38 ± 0.29 |

    No table is more than 0.9 errors apart. The gap plus 2 errors is 0.96, and below 0.5 was asked. **By the rule every page of this exam says it: with small pots looked at less often, a lean of up to 1.0 bb/100 at the weak tables isn't ruled out.** Both rows lean to the side that would flatter a bot. **For `C` it changes nothing:** its worst weak table is `formula`, +0.02 ± 0.28, so -0.5 with the exam's own error and -1.5 with such a lean on top, and the limit is -2. (Rule 14c, below, has settled it since: 0.3 and not 1.0.)
- **Why 4.5 times the hands gave no smaller error** (looked at after the reading). One hand of 162,000 did it. At `amateur` a pot of 3.5 big blinds at the flop grew to all the chips; in one row it counts once, in the other 5.7 times. The council lost 40 big blinds in it by its price, so there it lost 227, and that one session holds 63% of the spread at that table. Played again it is the same hand for hand, and the program weighs it as it should. **So what this comparison measures is mostly the draw of the small pots, hardly the notes.** Rule 14c counts without it.
- **Rule 14c: holds** (read once on 26 December, 22:42 UTC, all six rows whole; `results/notes-14c/`). What the exam's shortcut reads too much for `cut` over the council, 54,000 hands a table:

    | Table | Too much, bb/100 | Errors | At most (gap plus 2 errors) |
    | --- | ---: | ---: | ---: |
    | `formula` | -0.10 ± 0.14 | 0.7 | 0.38 |
    | `amateur` | +0.07 ± 0.18 | 0.4 | 0.43 |
    | `learned` | +0.34 ± 0.20 | 1.7 | 0.75 |
    | **All three** | **+0.10 ± 0.10** | 1.0 | **0.31** (below 0.5 was asked) |

    The council alone read exactly 0 on all 162,000 hands, as it must. No table reaches 1.0. **So looking at small pots less often stays, and what the exam's weak tables say can be off by about 0.3 on the whole and 0.75 at one table, not by 1.0.** It was measured with `cut`, a quick bot, on the lab's file, and not with a bot that thinks.
- **At the table of people who bet the least one hand spreads much wider than elsewhere** (read once on 26 December, 07:05 UTC, for the spread and the time only; `odd` 0; `results/noise/tiny.txt`): 5.5 big blinds for the thinking bot on the mended reading minus today's best, against 2.6 to 4.1 at the exam's weak tables. A tiny bet at every turn makes for many changed moves in pots that go on. For the thinking alone, both on the mended reading, it is 3.7. 125,000 hands give errors of 1.6 and 1.0. The thinking takes 0.6 seconds a hand and its play-outs 0.3, on the lab file and a crowded machine.
- **Rule 15: one of the two attackers finds hidden holes in our best file** (played by `claude/next-tree-lines-2` with the program of e34443822, read once on 26 December, 07:11 UTC; the 80 repeated deals of wide-T came out the same in every digit; rows in `kit/rows/attackers.tar.xz`). What they win more from `cut`, `big-tree` without its moves under 10%, on the same deals:

    | Attacker | Deals | More than from | Figure | Limit, 2.06 errors included | |
    | --- | --- | --- | --- | --- | --- |
    | fcpa6 | 100,000 | `big-tree` | **+4.68 ± 0.77** | 5 | **Refuses it** (6.1 errors above zero) |
    | wide-T | 22,000 | R+ | +1.48 ± 4.20 | 20 | Lets it pass, and wins no more from it than from the whole file (+1.20 ± 4.19) |

    So the exam isn't blind to this kind of hole after all, but only by the new, closer line for fcpa6: with today's 10 he would have let it pass. It is one kind of hole in one file. On the review's lab file it was wide-T who saw it and not fcpa6. "Nobody refused it" still doesn't mean that there is nothing.
- **Rule 16 holds: people who bet the least can sit beside the exam** (read once on 26 December, 06:23 UTC). Their mood changes from hand to hand, and still the changed moves and the chips are 0.2 and 0.4 errors apart in a million hands. On the way it says something about the table: the plain lab file loses 5.6 ± 1.1 there, and the mended reading `tiny-check` by itself brings 20.9 ± 0.4. That is the lab file against practice people, and no verdict about `big-tree`. (`tiny-check` had a fault then, mended since at 06:41 UTC. For the counting it doesn't matter: both ways counted the same faulty bot. As a figure for the mend, 20.9 is out of date.)
- **One expectation of mine was not met: `thinker` clearly wins among strangers here, +12.41.** It is not the counting, the chips say the same. It is the lab file. B has 10 card groups, so there is much that any thinking repairs. The audit had seen this (`../../audit_2026_12_23/APPENDIX.md`: with 10 groups the thinker keeps +4.0 ± 2.6 and +6.6 ± 4.0 among strangers, with 200 groups it loses), and I overlooked it when I wrote the table. **So this trial hasn't shown yet that the forks catch the bad bot that beats only its own copies.** That needs a file with 200 groups in the seat: rule 9. It also means that a win of `search` among strangers on this lab file promises nothing for `big-tree`.
- **Search among copies is clearly positive** (3.6 errors), as it had to be, and so it is among these strangers (3.0).
- **At the weak tables search is ahead on one training and level on the other:** the three together +3.18 ± 1.45, and +0.29 ± 1.39 on the helper's. "Positive over the three together" is met on the first and not on the second.
- **The repeat on other trainings holds among copies and leans the same way among strangers:** +7.18 ± 1.59 and +2.02 ± 1.35.
- **Five that search are no noisier than one, seen from the stranger who sits alone:** 0.62 bb a hand, against 0.93 with one of them among five strangers. My plan had guessed 2.4. The review had foreseen it: a hand is over for the count as soon as the one stranger folds.
- **wide-T, who bets sizes that the file doesn't know, wins far less from five that search,** 172 ± 27 less. That is a lab file of 10 card groups with holes that `big-tree` doesn't have, so the figure says nothing about our real bot. The spread and the time are what the plan needs: 8.66 bb and 5.8 core seconds a hand.
- **fcpa6 wins less from five that search, too:** 35 ± 6 less, on all three streets after the flop's cards. Its hands are the best check of search against chips so far on an attacker: the two are 0.5 errors apart. Each hand took 2.0 core seconds.
- **A bot that is bad is refused now, twice over** (part 6). The exam's known bad bot, on our real best file, loses among strangers with coarser cards, in chips and in forks alike, far past the limit of 0.75. At the `amateur` table it loses 11 a hundred, far past the limit of 2. So the bot that won among five of the outside bot (rule 9) doesn't get through this exam.
- **It does refuse a bot that shines among its copies.** The same bot wins +25.16 ± 0.44 among five copies of `big-tree` (300,000 hands by the same program, `../../anchored/README.md` on `claude/anchored-1`), and the exam refuses it at `amateur` and among S.
- **One table alone would have been fooled.** That same bot wins 3.1 among one kind of stranger, 6.7 and 5.4 at two weak tables, and loses 3.5 and 10.8 at two others. This is why the exam needs several strangers and at least three weak kinds. In a whole exam it is `amateur` that stops this bot for certain: each weak kind has its limit alone, while the strangers' limit is read on their average, where a win at one can cover a loss at another. That is so for plain files today, too.
- **Rule 9 went against me.** `thinker` on `big-tree` wins among five of the outside bot, nearly all of it on the last card (+3.15 ± 0.30). Forks and chips agree, so the bot is good there and I had the wrong example. What follows from that is written under the rules.
- **A few hands make most of the noise.** In 5,000 hands the ten largest forks hold about 70% of it. They come from pots that were big from the start, and those cost next to no thinking. That is why looking less often at small pots saves half.

## Seeds

The block 1,318,961 to 1,319,000, "exam-thinker" in `../../../seeds.json`. Weak players come from the exam's tuning range alone (1,316,601), never from its judging or sealed ranges.

| Seed | For |
| --- | --- |
| 1,318,961 and 1,318,962 | The card tables of the lab file B and of the stranger S |
| 1,318,963 and 1,318,964 | The training of B and S |
| 1,318,965 | B's leaf tables |
| 1,318,966 to 1,318,969 | Practice and the tests. Never counted |
| 1,318,970 to 1,318,982, 1,318,984 to 1,318,987 | The trial, by the table above |
| 1,318,988 to 1,318,999 | The helpers' own lab files, three for each part: B, its leaf tables, S (`helper.sh`) |
| 1,319,521 to 1,319,529 | The rows of rules 10 to 13, by the table above (block "exam-thinker-2", 1,319,521 to 1,319,550) |
| 1,319,530 to 1,319,533 | `both` minus `council`: how noisy it is |
| 1,319,535 to 1,319,540 | Lab files of parts 5 and 6 |
| 1,319,541 to 1,319,543 | The council's notes from hands without thinking (rule 14) |
| 1,319,546 to 1,319,550, and 1,319,534 | The same, rules 14b and 14c |
| 1,316,495 and 1,316,715 | Not ours: the exam's own seeds for its attackers, already read there. Rule 15 played `big-tree`'s `cut` on the same deals |
| The rest | Held |

## The lab files

`lab.sh` makes them: the tree of our best bot (`six-mwi`) on card tables with ten groups. B is the file under the searcher, with its leaf tables. S is a stranger, trained on other card tables.
