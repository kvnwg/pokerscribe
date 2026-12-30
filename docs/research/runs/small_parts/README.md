# Two small parts, once more with the new council

**Status, 30 December 2026: THE KIT IS WRITTEN, no counted hand is played.** $0, free machines, our own programs only. It adopts nothing: it says which of two parts may go into the next bot (`../exam/NEXT_VERSION.md`).

## Like you're five

Our bot has a brave new helper, the **council**. It speaks up much more often than the old one. Two small tricks were tested with the old helper:

1. **The whisper.** On the last card the council whispers to the thinker what cards it believes the other one holds. That helped a little. Now the council whispers far more often. Does it help more, or does it lead us astray more often?
2. **The last 40 chips.** Somebody raises to 60 of his 100 chips. Our bot thinks "that's everything", and later throws in the last 40 with any cards at all. The mend stops that. Does it, and does it change anything else?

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

SIZES

## What each choice may cost, and how that shows

| Choice | What it may hide or cost |
| --- | --- |
| At `river` our file plays the hand up to the last card, not the bot | The bot gets there with other hands and in other pots. `bot` looks at that, at three kinds, with a larger error |
| `gut` and `folk` aren't at the `bot` count | The engine can't work out a last card against players with moods in a whole bot |
| Last cards of two alone | The part itself only speaks there |
| He who raises to 60 meets a council without notes, as every attacker of our exams does | A council that has taken him for a weak player isn't tested here |
| **Not asked here: somebody who fakes weakness,** with the new council and the whisper together | It gave him nothing more under the old council (`../council_guess/README.md`, "The third answer"). `../council_guess/safe.sh` can ask it again; the manager decides |

## The start line

START

- **Files** (each held against its sha256, another form is refused; what is missing waits, the rest goes on, and the last headline names it): `five` and its mend on every machine; the outside bot on machines 1 and 2, `second` on 3 and 4, `small` on 5 and 6. Cards that aren't there are built.
- It comes back at once and goes on by itself. `free.sh look` says what it does. Its rows go to the machine's own branch every 15 minutes, unread. After any stop the same line goes on.
- The end is the headline `SMALL PARTS, MACHINE K OF N: ALL ITS ROWS ARE THERE`.
- Then: `FORMS=... python3 docs/research/runs/small_parts/small.py whole FOLDER` says whether anything is missing, and `read FOLDER` gives the tables and the answer. FOLDER holds the machines' `machine-K-of-N.tar.xz`.

## The try in miniature

TRY

**Seeds:** 1,321,061 to 1,321,100 (`../../seeds.json`, `small-parts`): `river` 061 to 065, `strong` 066 to 068, `bot` 069 to 071, `moves` 072 to 077, `sixty` 078 and 079, practice 091 to 096. The people are the tuning people and open seeds of the first measurement. No judging seed, no held-out table, no sealed person.
