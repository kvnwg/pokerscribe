# The one-blind question

30 December 2026, $0. The first idea of the owner's brainstorm; four helpers came to it by themselves.

## In plain words

Bots that play from a book have a blind spot: they have no page for a bet of one single blind. They take it for the smallest bet that they know, a third of the pot, and fold to it as often as to that. We had the same blind spot and mended it. Now we ask others whether they have it: late in a hand, where our bot would check to one player, it bets one blind instead. If he folds, he is asked again. If he never folds, or raises, he is left alone.

**It is not strength.** A bot that thinks for itself, as the best ones do, has no such hole. What this wins at players with a book stands on a line of its own and is never added to a figure for strength.

## The answer: YES (30 December, 14:43 UTC, read once, by the rule below)

Six free machines, 588 evenings of 300 hands and 10,500 played against somebody who folds on purpose. bb/100 that our bot of today wins more with the word than without it, ± one standard error:

| Five of | Council | Plain file beside it | Evenings |
| --- | --- | --- | --- |
| **the outside bot** | **+8.6 ± 0.5** | +8.5 ± 0.4 | 152 |
| `small` | +10.1 ± 1.3 | +9.7 ± 1.1 | 32 |
| `second` | +10.3 ± 1.2 | +11.0 ± 1.6 | 20 |
| `big-tree` as it was, with the hole | +11.9 ± 1.3 | +11.9 ± 1.3 | 32 |
| **our own, mended** | **-0.2 ± 0.1** | -0.2 ± 0.1 | 48 |
| **the folk** | **+2.3 ± 1.0** | +1.1 ± 0.3 | 120 |
| `formula` | +9.4 ± 3.2 | +10.9 ± 1.4 | 20 |
| `learned` | +2.5 ± 2.2 | +3.5 ± 0.6 | 32 |
| `amateur` | +5.1 ± 4.6 | +1.4 ± 0.8 | 24 |
| two weak ones, three strangers | +6.6 ± 0.9 | +7.7 ± 1.0 | 24 |
| *with its head:* the outside bot | +8.1 ± 0.9 | +10.0 ± 0.6 | 64 |
| *with its head:* our own | -1.4 ± 0.8 | -0.4 ± 0.2 | 20 |

One who folds three times on purpose among four of ours: with any hand, and then a raise by the pot, he loses 6.6 ± 0.3 more than without the word; with bad hands alone he wins 0.2 ± 0.1 more, whether he then raises by the least or plays as always.

All five rules hold. It adopts nothing: it is worth a question in the next exam. And **it is not strength**: these are players with a book. One who thinks has no such hole, and our own mended file shows what the word brings there, nothing.

**One thing isn't right yet, the head after a question.** Among our own the whole bot loses 1.4 ± 0.8 with the word, and in the lab it lost 2.9 ± 1.1, where the council and the plain file lose 0.2 to 0.4. The rule allows it (it isn't clearly more than 1), but the cause is known and it is a fault of the build. After its own one-blind bet the searcher found that bet in none of its solves, so it left the rest of the street to the file, and on the next street it took its own hands for those before the bet. The mend is a word of the searcher's, `over:tiny=check&...`: such a bet was made with the hands that it checks. It came after the kit, so nothing above has it. In the lab the whole bot with it is at +0.2 ± 1.4 among our own (12 evenings, before -2.9 ± 1.1 in 16); what is lost after a raise went from -2.5 ± 0.9 to +0.6 ± 1.1. The next kit measures it.

## The second step's answer: NO (30 December, 16:58 UTC, read once, by the rule below)

Eight free machines, 304 evenings of 300 hands with the whole bot, its head included. bb/100 that it wins more with the word than without it, ± one standard error:

| Table | Whole bot | Plain file beside it | Evenings |
| --- | --- | --- | --- |
| five of the outside bot | **+9.1 ± 0.8** | +9.9 ± 0.6 | 104 |
| **five of ours, mended** | **-1.27 ± 0.64** | -0.26 ± 0.07 | 64 |
| one of ours folds on purpose, then plays as always | -0.17 ± 0.61 | -0.19 ± 0.13 | 64 |
| one of ours folds on purpose, then raises by the least | -0.85 ± 0.67 | -0.17 ± 0.14 | 72 |

**Line 2 says no:** among five of ours it may lose 1, and it lost 1.27. The other lines hold. So the word doesn't sit in tonight's exam, and our best bot stays without it.

How sure is that? Not very: the figure is 1.6 of its errors from what the plain file loses there, and the two tables below it, where four of the five are ours too, say less. But the rule was written before the hands were played, and it reads the middle. That the middle lies under what the plain file loses is the third time in a row for the head (-2.9 ± 1.1 in the lab and -1.4 ± 0.8 in the first step, both without the mend). What the head loses there has to be found and not averaged away.

**Where it sits** (looked at after the answer, so a hint and no result). Among five of ours the plain file has 10 decisions an evening that differ because of the word, nearly all of them the questions themselves, and they cost it 0.26. The whole bot has 15. So the question isn't dearer with the head; the five more are what the head does afterwards, when it is raised after a question or thinks on the next street. On the turn it loses 0.68 ± 0.24 and the file 0.15 ± 0.07, on the river 0.59 ± 0.58 and 0.11 ± 0.03.

**What comes next for it, if anybody wants it:** (1) the same tables with every such decision written down (`--detail 1`), to see whether it is the answer to a raise; that takes free machines, because it needs a hundred evenings of thinking. (2) A smaller purse (`purse=2` instead of 4) asks our own kind less often and so loses less, at some cost at the outside bot, where there is room: 9.1 won and 5 asked for. Neither has been tried, and either needs a new rule and fresh hands.

## The second step: the whole bot with its thinking (the plan, written before a hand of it was played)

**The question.** The council and the plain file are measured. The bot that would really play is the whole one: its file, its council and its head. What does the word win for it at the outside bot, does it still lose about 2 among our own, and what does somebody win who knows of the word and folds on purpose?

**Who plays.** Our bot of today to the letter ([FROZEN_BRAVER.md](../../../exam/braver/FROZEN_BRAVER.md)) with one word more in its head, `tiny=check`, the mend above. Without the question nothing hangs on that word: the bot never makes such a bet by itself, and it moves as without it. So both sides have it, and one sits with `ask:on:` and one without, each for its own evening of 300 hands on the same cards.

| Table | Seed | Evenings, about |
| --- | --- | --- |
| five of the outside bot | 1,321,274 | 160 |
| five of ours, mended | 1,321,275 | 80 |
| four of ours, and one who folds to the first three questions on purpose, with hands that beat less than three in ten, and then plays as always | 1,321,276, from 1,000 | 80 |
| the same, and then the least raise every time | 1,321,276, from 31,000 | 80 |

**Whoever folds on purpose sits at the calm program now** (`bait:...` as a table of `forks`). In the first step his evenings were really played, card by card. With the plain file that was good enough. With the whole bot it isn't: once a question has changed its notes, the two sides play other hands for the rest of the evening. He answers to what a bot did earlier in the evening, so each side has its own evening with him, and he counts his folds in each by itself (`Five::Baits` in `engine/crates/exam/src/forks.rs`). The test plays him in every phase and holds the calm figure against the real chips (`tests/bait.rs`); it found one error of mine before the kit was ready.

**The rule, read once when all shares are in** (`read.py --second`):

1. At the outside bot it wins at least 5 bb/100 more with the word, and at least 2.5 of its standard errors.
2. Among five of our own it loses at most 1.
3. Whoever folds on purpose wins at most 1 more, in both forms.
4. Every line's standard error is under 1. If one isn't, that line is played on before anything is read as an answer.

All four: YES. Then the word is ready to be asked for in the next exam, and that exam decides, not this page. A NO on line 2 or 3 alone sends the word back to me, with its loss at the head.

**Rule 3 asks less than I thought** (found in the lab at 16:40 UTC, before the rows were read). He who folds three times with bad hands alone never gets to his raise: in 400 evenings of 300 hands not one differed by what he meant to do afterwards. He isn't asked often enough. So the two forms are one and the same, in the first step too, and all that they show is what his folds cost him. The rule stays as it is, and beside it stand the impatient ones, really played with the plain file, 3,000 evenings each, one of them among four of ours (seed 1,321,295). What our bot wins more with the word than without it, bb/100:

| He folds | and then | With the word |
| --- | --- | --- |
| never | raises by the least, every time | **-0.86 ± 0.16** |
| once, a hand that beats less than three in ten | raises by the least | -0.36 ± 0.13 |
| the same | plays as always | -0.25 ± 0.12 |
| the same | raises by the pot | -0.23 ± 0.13 |
| twice, the same | raises by the least | -0.32 ± 0.12 |
| once, a hand that beats less than half | raises by the least | -0.27 ± 0.16 |
| once, any hand | raises by the least | +2.31 ± 0.25 |

Five of our own without any plan cost it 0.2 to 0.3, so folding on purpose brings him next to nothing. The best that somebody can do is not to fold but to raise every question: about 0.6 more, and three raises end it for the evening.

**What it doesn't say.** Nobody here thinks but our own bot: five of our whole bot as the others aren't played (they take minutes for a hand, and the calm program can only guess at them). The folk and the weak tables were measured with the council alone. And the outside bot is one bot: another one with a book may have mended the hole, then the word wins nothing from it and costs what it costs among our own.

**A stronger form may exist.** On the same day another session of this project found three sentences that win 21 ± 0.5 from `second` and 17 ± 0.5 from `small`, and nothing from us (`docs/research/runs/exam/thinker/fuzzing/README.md` on its branch, "Weapons"; its figures, not checked here): most of it on the turn, by betting a tenth of the pot unless the hand is good. That is another hole of the same family, small bets that a book reads as bigger ones, and it wins twice as much as one blind does. But it is a habit that is always on, and it shows the hand: whoever sees a tenth of the pot knows that we are weak. One blind says nothing about our cards. The two fit together: first the one-blind question finds out who plays from a book, then only he gets the tenth of the pot. That would be the next build, if this step says YES.

**What is really played** (written at 15:37 UTC, before a row is there). The long form, from commit a9207854d, on eight machines that come free at different times: the outside bot in three shares (`ONLY=outside`, 1/3 for 80 minutes, 2/3 and 3/3 for 50), our own three kinds in five (1/5 and 2/5 for 80 minutes, 3/5 to 5/5 for 50). The tables, the numbers and the rule are those above. It is read once, when all eight shares are in, at about 17:00 UTC, by `read.py --second`. Tonight's exam seats a second bot with the word only on a YES. The short form below was built for the case that only two machines are free, and isn't played.

**The short form, so that tonight's exam can have the word** (asked for at 15:00 UTC, written at 15:26, before a hand of it was played). Two machines that hold the outside bot, 60 minutes, two thirds of the time among five of ours: about 60 evenings there and 40 at the outside bot, with their own table numbers (from 61,000). Nobody folds on purpose in it; that stays with the four other machines and is read when they are in, and until then only the plain file's figures speak for it (0.2 ± 0.1 for him). The rule, read once (`read.py --short`):

1. Among five of ours the middle isn't under -1, and it isn't clearly under -1 either (2 errors), and the error is under 0.7.
2. At the outside bot it wins at least 5, and at least 2.5 of its errors, with an error under 1.5.
3. `tiny=check` without a question of ours changes no move at all. That is a test, not a run: `without_a_question_the_word_changes_no_move` in `engine/crates/search/src/over.rs`, whole hands to the last digit. **It holds** (15:33 UTC), and in the lab too: the whole bot on our lab file played four half evenings among five of ours with and without the word, 946 decisions, and not one was different.

**Start lines** (COMMIT is the commit with the headline that says the kit is ready). $0:

```
ONLY=short STEP=2 COMMIT=... MACHINE=1/2 BRANCH=... bash docs/research/runs/council/alone/one_blind/play.sh          and 2/2: the short form, 60 minutes, both with the outside bot
ONLY=short STEP=2 bash docs/research/runs/council/alone/one_blind/play.sh look
```

The long form: two machines that hold the outside bot, and four others that need only our own file, 80 minutes each. After the short form the two outside ones may be left out; the four others bring who folds on purpose:

```
STEP=2 ONLY=outside COMMIT=... MACHINE=1/2 BRANCH=... bash docs/research/runs/council/alone/one_blind/play.sh        and 2/2
STEP=2 COMMIT=... MACHINE=1/4 BRANCH=... bash docs/research/runs/council/alone/one_blind/play.sh                     to 4/4
STEP=2 bash docs/research/runs/council/alone/one_blind/play.sh look
```

## For the exam

**The whole name** (FIVE, CARDS and MEND as in FROZEN_BRAVER.md; only `ask:on:` and `tiny=check&` are new in it):

```
ask:on:both:council:FIVE?tables=CARDS&read=never-all-in+near-all-in+tiny-first&map=1&patch=MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02|over:tiny=check&streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@patched:blueprint:FIVE?tables=CARDS&read=never-all-in+near-all-in+tiny-first&map=1|MEND?from=1.6
```

**The lists.** Neither word belongs into `WEIGHED` (`council/src/agent.rs`) or `NOT_IN_AN_EXAM` (`tools/exam/make_config.py`). Both lists are of the council's own words, and a test holds them to each other (`tools/exam/tests/test_fourth.py`), so a stranger in them fails it. `tiny=check` is a word of the searcher's: in the exam's settings it stands in the line `"search"`. `ask:on:` stands before the whole name. Neither does anything unless named.

**The files**, all of them unchanged on main since this branch left it, so they can be taken by path:

- for the bot: `engine/crates/search/src/ask.rs`, `over.rs`, `agents.rs`, `lib.rs` (all in `search/src`), `engine/crates/search/tests/ask.rs`, `engine/crates/arena/agents.json`, `app/tests/test_agents_list.py`;
- for the calm program: `engine/crates/exam/src/minds.rs`, `bait.rs`, `forks.rs`, `lib.rs`, `engine/crates/exam/examples/forks.rs`, `asks.rs`, `engine/crates/exam/tests/bait.rs`.

**In the told form** (`ask:on:both:hands=posterior@river:council:...&rise=0.04&door=0.02&shared=off|over:tiny=check&{SEARCH}&unless=lost@...`; checked in the lab at 15:49 UTC on main as of #470 with these files on top, lab files, seed 1,321,295):

- The word finds its place: the whole name opens and plays, with and without the head.
- With an empty purse (`ask:purse=0:`) the bot below plays move for move as alone: 1,928 decisions of the told council in four evenings with two weak players and three strangers, 247 of the told whole bot with its head, 481 of the told council with `plans=file`, not one different.
- `ask.rs` looks at nothing in the council that the told form changes. It asks the bot below for its move, or its chances, and sees what the whole table sees. Its notes are its own: `shared=off` says that none of the others is our bot, and the word never thought so; what it holds likely is that those at one table are the same program, whoever's it is.
- What it wins there is what it wins in today's form: among five of the lab's file with the hole, 10.8 ± 2.1 bb/100 (12 evenings of the told council; the plain file beside it 10.3 ± 1.6), and 11.6 ± 4.0 for the told whole bot with its head (8 evenings). Among five of ours the told council loses 0.26 ± 0.12, the told whole bot 0.2 ± 1.5 (8 evenings, too few to say more).
- Not checked: `upper=...`, which isn't on main yet.

**What has to stand apart.** The strong tables with and without the word is right, and nothing speaks against it. The same is true at the weak tables: 2 to 9 bb/100 of our gain there would be the word's (the table above). So the bot without the word should answer the exam's questions, and the word gets its own line at both kinds of table. The attackers are the exception: whoever sits there has to meet the bot **with** the word, for it is a new thing to attack.

## What is built

A word above the whole bot, off unless named: `ask:on:` before any of its names (`ask:on:both:...`, `ask:on:council:...`). Without it nothing changes, because it isn't there; with an empty purse (`ask:purse=0:`) the bot underneath plays move for move as alone (a test). The program is `engine/crates/search/src/ask.rs`, the tests `engine/crates/search/tests/ask.rs`.

**When it asks:** on the turn and the river, one player left against us, seven blinds or more in the pot, nobody has bet, and the whole bot, council and head included, has decided to check. In a smaller pot one blind is a real bet, to a book as to a person. On the flop, and into two players or more, always asking won next to nothing from the lab file with the hole. (At `formula` the flop did bring something. That is left lying: his folds there are ordinary ones, which the council is for.)

**Whom it asks:** for each player it keeps his answers and works out how likely he is to play from a book. It starts from "he is mended": one in five plays from a book. Three things move that:

- **Where he stood.** Whoever reads one blind as a check never folds to it before he has checked himself, so there one single fold says nearly all. A mended file folded 0 times in a hundred there, one with the hole 30 times.
- **His raises.** A mended bot answers as if we had checked, so it bets: 43 raises in a hundred against 18.
- **The others at the table.** People who sit together are often the same program, so what one of them does counts for the rest too, but less (`alike=0.9`).

A question to somebody who hasn't acted yet costs next to nothing, 0.15 blinds, even against a mended bot: he answers it as he would answer our check. So the finding out is done there. After he has checked to us it is dearer (a check would have ended the street, and he may raise), up to three blinds in a big pot on the river. That one is put only to somebody who has been found out.

**When it stops:** when his answers make him look mended; when the questions to him would cost four blinds more than they have won (the purse; those of the same hand count); and for the rest of the evening once he has raised three times, where every other answer takes half a raise away. How sure it can become has a bound (`top=3`), so it can't be lulled for long.

**What stays as it was:** the bot underneath decides first, with its own dice, and plays on as if it had checked, because its file reads one blind as a check. Whether it asks hangs on what everybody has seen and on its notes, never on its own cards. So the question gives nothing away about them.

## What the lab file says (practice, seeds 1,321,291 to 1,321,294; these are not the answer)

The two lab files are small ones of our own, trained apart. bb/100 more than without the word, ± one standard error. The first column is the plain file with the word, calm and many tables; the second the council with it (today's words); the third the whole bot with its head. The last two are noisy, because there the two bots' notes drift apart over the evening: the plain file with the word, at the very same 24 tables as the head, wins 11.1 ± 1.2.

| Five of | Plain file | Council | Whole bot with its head |
| --- | --- | --- | --- |
| a file with the hole | +10.3 ± 0.4 | +9.4 ± 2.5 | +8.0 ± 2.2 |
| our own, mended | -0.4 ± 0.04 | -0.6 ± 0.1 | -2.9 ± 1.1 (above: why) |
| `formula` | +9.6 ± 0.8 | +7.6 ± 3.3 | |
| `learned` | +5.5 ± 0.5 | | |
| `amateur` | +1.0 ± 0.5 | | |
| the folk (1,317,841) | +1.0 ± 0.4 | +2.5 ± 2.5 | |
| an attacker who looks for the best answer in each hand, without a memory (`fcpa6`, `trap6`) | +5.1 ± 0.9, +2.6 ± 0.9 | | |
| two `formula` among three with the hole | +9.1 ± 1.1 | | |
| two `learned` among three with the hole | +7.3 ± 0.7 | | |
| two `amateur` among three with the hole | +4.8 ± 0.7 | | |
| two `amateur` among three mended | -0.1 ± 0.4 | | |

**Asking everybody all the time**, split by where he stands (late streets, one player, seven blinds or more): before he has acted it wins 7.7 ± 0.5 bb/100 from a file with the hole and costs 0.7 ± 0.05 at our own; after he has checked it wins 4.4 ± 0.5 and costs 1.8 ± 0.2. The word gets 10.3 of these 12.1 and pays 0.4 of the 2.5.

**Somebody who folds on purpose**, played for real over whole evenings, because there he remembers what we did (`exam/examples/asks.rs`, `exam/src/bait.rs`). What our plain file wins more with the word:

The same again on other cards (seed 1,321,295) agreed: +49.3, +47.4 and +50.3 for the first row, -1.6 ± 0.5 for the dearest.

| Who | What we win more |
| --- | --- |
| five who fold three times, then raise by the pot, by the least, or play as always | +54.5 ± 1.2, +52.7 ± 1.2, +55.2 ± 1.1 |
| five who fold once, then raise by the least, or play as always | +15.7 ± 1.0, +21.8 ± 0.8 |
| five who never fold and raise from the start: the pot, the least, or as always | +0.8 ± 0.7, **-1.3 ± 0.5**, -0.5 ± 0.2 |
| one of them among four of ours: three folds and then the pot, the least, as always | +8.1 ± 0.6, +8.0 ± 0.6, +8.2 ± 0.5 |
| five who fold bad hands alone, three times, then the least, or as always | +0.2 ± 0.3, +0.3 ± 0.3 |
| the same, one fold only | -0.9 ± 0.4, -0.1 ± 0.3 |
| one of those with three folds among four of ours | -0.2 ± 0.2, -0.2 ± 0.2 |

Folding on purpose costs him more than he gets back, and at best nothing, if he gives up bad hands alone. The dearest for us are five at once who raise every question from the start by the least, without folding once.

## The plan (written before the first counted hand)

**What is compared:** our best bot of today to the letter (`five` with its mend, the careful council), with `ask:on:` and without it. Each of the two plays the whole evening by itself on the same cards (`apart:`), 300 hands, every fork priced by 40 pairs of play-outs. In the same hands, beside it, the plain file with the word: calmer, for the size of things.

The council alone decides. With the head a table takes three to four times as long and is twice as noisy, so the same hour says ten times less. The head sits at two tables of its own, to see that the word goes with it: a check, with a rule of its own.

| Table | Seed | Tables a round |
| --- | --- | --- |
| five of the outside bot | 1,321,261 | 16 |
| the folk's open people (1,317,849; never the sealed ones) | 1,321,262 | 16 |
| five of ours, mended | 1,321,263 | 8 |
| five of `small`, of `second`, of `big-tree` as they are | 1,321,264 to 266 | 4 each |
| `formula`, `learned`, `amateur` (people of 1,316,671, a tuning seed) | 1,321,267 to 269 | 4 each |
| two weak ones among three strangers, kinds and strangers in turn | 1,321,270 | 4 |
| one who folds on purpose among four of ours: three times and then a raise by the pot; three times only with bad hands (they beat under 30 in a hundred), then the least raise; the same, then as he always plays | 1,321,271 | 500 evenings each |
| the whole bot with its head, five of the outside bot | 1,321,272 | 8 |
| the whole bot with its head, five of ours | 1,321,273 | 4 |

Table numbers start at 1,000, so none was seen in practice. The clock, never a figure, says where the list ends. With lab files a round takes 65 minutes on one machine, so four machines get through about five in their 80 minutes, and through two or three if the real files are half as fast. Three rounds give about ± 1.0 at the outside bot and ± 1.5 at the folk (guessed there: the council wasn't tried at them). So a bot that wins 1 at the folk would still fail rule 2 one time in ten.

### How it is read

Once, when all machines are done, with `python3 read.py rows/*.tar.xz`, by the council's column. **NO** if one of these fails:

1. it wins at least 5 at five of the outside bot, and that is clearly above 0 (2.5 standard errors); with its head it isn't clearly under 5 there (2 standard errors);
2. it loses at most 1 at the folk, and at most 1 among five of ours; with its head it doesn't clearly lose more than 1 there (2 standard errors);
3. at `small`, `second` and `big-tree` it doesn't clearly lose anything (2 standard errors);
4. at `formula`, `learned`, `amateur` and the mixed tables it doesn't clearly lose more than 1 (2 standard errors);
5. each of the three who fold on purpose wins at most 1 more from it than from the bot without the word (played with the plain file: at a strong table the council is silent).

A YES makes it worth a question in the next exam, with the whole bot and its head. It adopts nothing.

**What is given up, and what isn't tested:** at our own kind it costs a little for nothing (about 0.4). Heads-up tables, other stacks and empty chairs aren't tried. Somebody who has the program and picks his folds better than the three here isn't either; the bound is his purse of four blinds and what his folds have paid for.

## For the free machines

Four machines with 4 cores and 15 GB of memory, an hour and a half at most (`MINUTES=50` in front makes it an hour). Each needs `five` in its small form with its mend, and as many as there are of the outside bot, `small`, `second` and `big-tree`; whoever is missing is left out and said so. The outside bot decides, so somebody has to hold it:

```
COMMIT=<the commit of the headline> MACHINE=1/4 BRANCH=<the machine's own branch> bash docs/research/runs/council/alone/one_blind/play.sh
bash docs/research/runs/council/alone/one_blind/play.sh look
```

**If only one machine holds the outside bot,** that one plays his tables and nothing else, and the four others play the rest as above (theirs then make about six rounds):

```
ONLY=outside COMMIT=<the same> MACHINE=1/1 BRANCH=<its own branch> bash docs/research/runs/council/alone/one_blind/play.sh
```

Tried on 30 December on lab files (seeds from 1,321,281): a whole round, a stop in the middle and the same line again, and `ONLY=outside`. What I couldn't try here are the real files: this machine has none of them.
