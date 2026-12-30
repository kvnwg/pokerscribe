# Two small parts, once more with the new council

**Status, 30 December 2026, 11:20 UTC: ANSWERED, both parts pass with the careful council (`trim-rise-0.02`). The whisper wins +0.13 ± 0.04 bb/100 at five weak kinds (3.7 errors) and costs nothing among strong strangers. The mend stops somebody who raises to 60 on purpose: he wins 5.75 ± 2.16 less (3.65 ± 0.51 without the one session that sticks out).** Both may go into the next bot (`../exam/NEXT_VERSION.md`). $0, free machines, our own programs only. This page adopts nothing.

## Like you're five

Our bot has a brave new helper, the **council**. It speaks up much more often than the old one. Two small tricks were tested with the old helper:

1. **The whisper.** On the last card the council whispers to the thinker what cards it believes the other one holds. That helped a little. Now the council whispers far more often. Does it help more, or does it lead us astray more often?
2. **The last 40 chips.** Somebody raises to 60 of his 100 chips. Our bot thinks "that's everything", and later throws in the last 40 with any cards at all. The mend stops that. Does it, and does it change anything else?

**What came out:** the whisper still helps, but only about half as much as with the old helper. The mend works, and at normal tables it changes almost nothing. So both tricks go on the list for the next bot.

## The answer

Read once, by the rule below, on 30 December at 11:17 UTC, when all 1,192 sessions of the nine machines were there (357,600 hands, all from `4cae9da9d`; no last card failed). Big blinds per 100 hands. The rows are in `rows/`.

### 1. The whisper: it goes in

| Five of | Last cards | The council open | **With the whisper less without it** | As a whole bot | If it knew the true hands |
| --- | ---: | ---: | ---: | ---: | ---: |
| `formula` | 2,206 | 0.88 | +0.19 ± 0.10 | +0.47 ± 0.16 | +0.23 ± 0.10 |
| `amateur` | 1,855 | 0.90 | +0.12 ± 0.05 | +0.01 ± 0.13 | +0.27 ± 0.05 |
| `learned` | 2,076 | 0.18 | -0.00 ± 0.01 | -0.07 ± 0.05 | +0.01 ± 0.01 |
| `gut` | 1,578 | 0.93 | +0.16 ± 0.08 | | +0.33 ± 0.09 |
| `folk` | 2,071 | 0.89 | +0.18 ± 0.11 | | +0.24 ± 0.07 |
| **Mean** | | | **+0.13 ± 0.04** | +0.14 ± 0.07 | +0.21 ± 0.03 |

| Five strong strangers | Decisions | Played otherwise | With the whisper less without it |
| --- | ---: | ---: | ---: |
| `second` | 36,702 | 5 | +0.00 ± 0.00 |
| `small` | 36,564 | 11 | +0.00 ± 0.00 |
| The outside bot | 36,390 | 4 | +0.01 ± 0.01 |

| The rule | What came out | |
| --- | --- | --- |
| **1a.** The five weak kinds together, 2.5 errors | +0.13 ± 0.04, 3.7 errors | yes |
| **1b.** No weak kind 2 errors behind | none is | yes |
| **1c.** The strangers together not 2 errors behind | they aren't; the error is far below the 0.04 allowed | yes |
| **1d.** The whole bot at the three old kinds not 2 errors behind | +0.14 ± 0.07 | yes |

- **It is worth less than with the old council:** +0.13 ± 0.04 instead of +0.24 ± 0.03. There is also less to win. Somebody who knew the true hands would win only 0.21 more on the last card, where it was 0.68. The whisper brings a bit more than half of that.
- **At the strangers it almost never speaks,** 20 of 109,656 decisions. So "costs nothing" there means that the council stays shut, not that its guess is good.
- **At `learned` it does nothing:** the council is open for only 18 of 100 questions there.

### 2. The last 40 chips: the mend goes in

| He raises to 60 | What he wins less with the mend | Sessions in which it changed something |
| --- | ---: | --- |
| at every third raise, with any hand (`fourth=60`) | **+5.75 ± 2.16** (2.7 errors) | 48 of 100: less for him in 45, more in 3 |
| where our file would go all in (`jam=60`) | +0.88 ± 0.36 (just under 2.5 errors) | 11 of 100: less for him in all 11 |

| Usual tables, five of | Decisions | Played otherwise | Worth |
| --- | ---: | ---: | ---: |
| `formula` | 5,332 | 1 | +0.19 ± 0.19 |
| `amateur` | 5,216 | 2 | -0.34 ± 0.33 |
| `learned` | 5,155 | 7 | -0.21 ± 0.81 |
| `second`, `small`, the outside bot | 16,525 | 1 | -0.00 ± 0.00 |
| **Together** | 32,228 | 11 | -0.06 ± 0.15 |

| The rule | What came out | |
| --- | --- | --- |
| **2a.** He wins less, 2.5 errors, in at least one way | in one of the two, 2.7 errors | yes |
| **2b.** He wins 2 errors more in neither | in neither | yes |
| **2c.** At the usual tables nothing changes, or not 2 errors behind | 11 decisions change, -0.06 ± 0.15 | yes |

- **Don't quote the 5.75 as its size.** One session of the 100 shows 214 bb/100 and makes up 2.1 of the 5.75. It also makes the error 2.16, where 0.6 was planned. Without that session it is 3.65 ± 0.51 (7 errors), so the yes doesn't hang on it. This look came after the reading and decides nothing.
- **That session is luck of the draw, not a fault in the count.** Played again with every decision written out, it gave the same row. The whole 214 is one decision on the turn: our file goes all in, the bot with the mend checks. The pot was small on the flop. The ruler looks at such hands less often and lets each count for more (`--whole-from 100`), and this one was drawn.
- **The usual tables can't show a small loss:** 11 decisions are too few. They say that the mend is rare there, not that it is free.

### What this doesn't say

- **Nobody faked weakness here.** Under the old council the whisper gave such a player nothing more (`../council_guess/README.md`, "The third answer"). With the careful one that isn't asked yet.
- The figures belong to `trim-rise-0.02` alone. Another form of the council, such as the one told that it sits alone, opens at other moments.
- The two parts were never played together.

## What is asked

| | The bot with the part | The bot without it | Off unless named |
| --- | --- | --- | --- |
| **Question 1** | `both:hands=posterior@river:COUNCIL\|SEARCHER` | `both:COUNCIL\|SEARCHER` | yes |
| **Question 2** | `...&known=0.01&unless=lost@...` | `...&known=0.01@...` | yes |

**The bot is the one of the exam that runs today, to the letter** (`../exam/braver/settings.json`; a test holds the names together): the file `five` with its mend for big raises, `D`'s thinking on every street after the flop, and a council from `../council/alone/forms.txt`. `lent-rise-0.02` is the exam's A, `trim-rise-0.02` its B. **`FORMS=` in the start line says which are asked, so only what passes the exam is.**

**One thing to know beforehand.** The new councils correct their models towards what a player really did (`pull=`), but the whisper doesn't use those corrected models. It takes the same models as before (`Council::hands_at`). So it isn't a better guess than on 27 December, only one that is heard more often.

## How it is counted

| Count | Who sits there | What it says | The ruler |
| --- | --- | --- | --- |
| `river` | the five weak kinds of `../council_guess`, the same people, fresh cards | question 1, **the figure that decides** | the one that gave +0.24 ± 0.03, word for word (`council_river`): our file plays in the seat, the council sits behind it, and each last card of two is worked out over every hand of both |
| `strong` | five of `second`, of `small`, of the outside bot | question 1, no loss | both whole bots in one chair (`forks`, `more:A than B`), each last card worked out over every hand (`--rivers whole`) |
| `bot` | the three old weak kinds | question 1, beside it: the whole bot. It comes to other last cards than the plain file does | the same |
| `moves` | the three old weak kinds and the three strangers | question 2: how many decisions the mend changes at our usual tables | both in one chair, every hand looked at |
| `sixty` | somebody who raises to 60 on purpose, alone among five of ours | question 2: what he wins from us before and after | the exam's attacker `fcpa6` after the flop: he knows our bot and puts the last 40 in exactly where that pays |

**The opponent is new** (`exam::tricks`, for the lab alone, two words):

- `jam=60`: he plays our file before the flop, but where it would go all in he raises to 60 and keeps 40.
- `fourth=60`: he answers **every** third raise with a raise to 60, whatever he holds.

After a call he looks at the flop and then decides about the last 40. That look is what our mistake gives him for nothing.

**At `formula`, `amateur` and `learned` the kinds of model that were made from the same players sit out,** as in the first measurement. So nobody is known from home there. `gut` and `folk` were never used for any model.

## The rule, written before the first counted hand

It is read once, when every session is there (`small.py read` refuses before), for each form by itself.

**The guess goes into the next bot** if all four hold:

- **1a.** At the five weak kinds together it wins at least 2.5 errors more than nothing.
- **1b.** At none of the five it is 2 errors behind.
- **1c.** At the three strangers together it isn't 2 errors behind.
- **1d.** The whole bot at the three old kinds together isn't 2 errors behind.

Otherwise it stays out. **No answer** if more than 1 last card in 100 couldn't be worked out. **No answer yet** if all four hold but the strangers' error is above 0.04, because then a loss of 0.1 wouldn't show; more sessions are played then, and only the error says how many.

**The mend goes into the next bot** if all three hold:

- **2a.** He who raises to 60 wins less from us with it, by 2.5 errors, in at least one of his two ways.
- **2b.** In neither way he wins more, by 2 errors.
- **2c.** At the usual tables it changes no decision; or, if it changes some, they aren't 2 errors behind together.

Otherwise it stays out. A mend for something that costs nothing isn't needed.

## The sizes

| Count | Sessions of 300 hands | What the error should be, bb/100 | So |
| --- | ---: | ---: | --- |
| `river` | 100 at each of five kinds | 0.055 for the five together | A true +0.24 reads at about 4 errors, and gets past 2.5 in 97 of 100 tries |
| `strong` | 100 at each of three strangers | 0.04 or less, **not measured yet** | A loss of 0.1 reads at 2.5 errors or more. If the error comes out larger, the answer is "not yet", never a yes |
| `bot` | 40 at each of three kinds | 0.1 to 0.2 for the three together | It sees only a large harm, and only that can stop the guess |
| `moves` | 12 at each of six tables | nothing to average if no move differs | 21,600 hands, every one looked at |
| `sixty` | 100 for each of his two ways | 0.6 for `fourth=60` | The first practice (below) says that this is plenty there. `jam=60` comes up more rarely |

- **Where the 0.055 comes from:** at `formula`, `amateur` and `gut` a session's figure spread by 1.03, 1.11 and 1.38 in the first measurement (450 sessions looked at again, no new figure), in every lot of 50 about the same. The old council was open at 83 to 89 of 100 last cards there already, so the new one can't open many more.
- **Question 2 is played once,** with the first form of `FORMS`: what the mend does hangs on the thinker, not on the council's words, and against the raiser the council has no notes and is shut.

## What each choice may cost, and how that shows

| Choice | What it may hide or cost |
| --- | --- |
| At `river` our file plays the hand up to the last card, not the bot | The bot gets there with other hands and in other pots. `bot` looks at that, at three kinds, with a larger error |
| `gut` and `folk` aren't at the `bot` count | The engine can't work out a last card against players with moods in a whole bot |
| Last cards of two alone | The part itself only speaks there |
| He who raises to 60 meets a council without notes, as every attacker of our exams does | A council that has taken him for a weak player isn't tested here |
| **Not asked here: somebody who fakes weakness,** with the new council and the whisper together | It gave him nothing more under the old council (`../council_guess/README.md`, "The third answer"). `../council_guess/safe.sh` can ask it again; the manager decides |

## The start line

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=K/N BRANCH=claude/YOUR-OWN FORMS=trim-rise-0.02 bash docs/research/runs/small_parts/free.sh
```

| FORMS | Machines | About so long each |
| --- | ---: | ---: |
| one council | 9 | 65 minutes |
| both, `trim-rise-0.02+lent-rise-0.02` | 17 | 65 minutes |
| both | 9 | 115 minutes |

The minutes are worked out from the seconds of older counts and of the tiny try, on machines that do nothing else; add 5 for the build. They may be off by a third.

- **Files** (each held against its sha256, another form is refused; what is missing waits, the rest goes on, and the last headline names it): `five` and its mend on every machine; the outside bot on machines 1 and 2, `second` on 3 and 4, `small` on 5 and 6. Cards that aren't there are built.
- It comes back at once and goes on by itself. `free.sh look` says what it does. Its rows go to the machine's own branch every 15 minutes, unread. After any stop the same line goes on.
- The end is the headline `SMALL PARTS, MACHINE K OF N: ALL ITS ROWS ARE THERE`.
- Then: `FORMS=... python3 docs/research/runs/small_parts/small.py whole FOLDER` says whether anything is missing, and `read FOLDER` gives the tables and the answer. FOLDER holds the machines' `machine-K-of-N.tar.xz`.

**What it really took:** 35 to 100 minutes of playing for a share, where 60 to 64 were planned. `moves` took 400 to 640 core seconds a session (150 were planned), because every hand is looked at there; the other counts took as long as planned or less.

## The try in miniature

On practice cards, 30 December, before any counted hand:

- **The whole way of the kit** with stand-ins for the two game programs, on three pretended machines that push to a folder of my own: start, pushes in between, a hard stop in the middle and the same line again, a branch with older work on it, a stranger's file that is missing (it waits, the rest is played, the last headline names it). `whole` finds what is missing and `read` refuses.
- **The real programs, in tiny:** `river` at `gut`, `moves` at `formula`, `sixty` in both ways with this kit's engine, and `strong` at the outside bot with the exam's own. They ran without an error, and at `formula` the mend changed none of 13 decisions.
- **He who raises to 60 is really there:** in 12,000 practice hands of `fourth=60` the mend changed the result in 23 of 40 sessions, and he won 4.2 ± 0.9 bb/100 less with it. I looked at this one practice figure for the size of the count, after the rule was written. It counts for nothing.
- `app/tests/test_small_parts.py` (9 tests) holds the names against the exam's, the shares against each other and the rule against made-up rows; `engine/crates/exam/tests/holes.rs` holds his two habits.
- **Not tried yet:** the real programs through the whole kit at full length, and how far the figures at the strangers spread.

**Seeds:** 1,321,061 to 1,321,100 (`../../seeds.json`, `small-parts`): `river` 061 to 065, `strong` 066 to 068, `bot` 069 to 071, `moves` 072 to 077, `sixty` 078 and 079, practice 091 to 096. The people are the tuning people and open seeds of the first measurement. No judging seed, no held-out table, no sealed person.
