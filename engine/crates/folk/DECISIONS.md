# Decisions, written before any figure

25 December 2026. What this kind of player is, how it is made and how it will be judged. Written
after looking at the shape of the hands (what is recorded, how many hands a person has) and before
any model was fitted. Changes made later are at the end, each with its reason.

## Blind

These players are a judge for an agent that adapts to weaker players. So they are made without
knowing how it works. None of the closed files was opened.

What I saw by accident:

- `CLAUDE.md`, which every session reads, has one line about the agent: it holds "the file, and
  four kinds of model of weaker players that must agree before it plays another move".
- `engine/crates/exam/data/README.md`, an allowed file, says that its models learned from other
  sites of the same dataset, from players with 50 to 250 big blinds.
- Headings and commit titles that say it passed an exam and that a safer version exists.
- The crate list and the seed list say that a fourth kind of weak player exists. Nothing about how
  it plays.

Nothing here was chosen because of any of that.

## Hands and people

- Source: the `IPN-2009-07-01_2009-07-23` folders, five stakes, $1 to $10 a big blind. There is no
  smaller stake at this site.
- Files the exam's ranges used are left out whole. People the exam's ranges learned from are left
  out in every file. What is left: 3.4 million hands with three to six players, 1.5 million of them
  with six.
- Players are learned from hands with six players only, because the tables they will sit at have
  six. The other hands only say what a person won or lost before (for the moods).
- A person needs 60 hands with six players: 5,949 people have them.
- People are dealt into three groups by a hash of their name: **tuning** (two in five), **sealed**
  (two in five) and **unseen** (one in five). Unseen people are in no fit. They are only there to be
  foretold.
- Tuning and sealed share files, not people. Files of one time and one stake hold everybody who
  played then, so splitting files too would halve every person's hands. What is learned of a
  person is only what that person did.
- At most 1,200 hands a person, so that a few regulars don't become the model.
- Stacks aren't recorded. A player who is passed over although it is their turn must be all in,
  so many short stacks can be seen anyway. People who are all in for less than 40 big blinds again
  and again play another game (short stack). They are left out of the fits.

## The model

- One network for the spots before the flop, one for those after it. In: the spot as everybody
  sees it, and the person's style. Out: fold (or check), call, raise, and the size of the raise.
- Own cards come in as a kind of hand: 169 starting hands, and after the flop 29 kinds of made hand
  times 7 kinds of draw. The network gives weights to a few hidden traits of a hand, so that the
  chance for every hand a player may hold costs one pass of the network. That makes "what did they
  do, over all the hands they may have held" cheap.
- A hand nobody saw is averaged over every hand it can be. A hand mucked at the showdown must have
  lost to the one shown, so only losing hands count there. The exam's learner doesn't use that. Without
  it, people who call too much look as if they called with something.
- Sizes are part of what is learned, and they may depend on the cards. People bet more with more.

## Styles

- A style is a short list of numbers, fitted for each person together with an uncertainty (a bell
  curve for each number). Few hands leave a wide curve, so noise isn't taken for character.
- How many numbers: 4, 8, 16 or 24, whichever foretells the tuning people's own held-back hands best.
- Invented people are drawn from a smooth distribution over styles (a mixture of wide bell curves,
  each over many people), fitted to the whole curves and not to their middles. Middles alone are
  too close together; best guesses without the curves are too far apart.
- No row for a single person is stored, and no bell curve of the mixture may stand for fewer than
  50 people.
- The test of the spread: for real and invented people, the part of the spread that repeats between
  one half of a person's hands and the other. Noise doesn't repeat, so it drops out on both sides.

## Moods

- Tested on the tuning people, each compared with themselves: how often they enter a pot after a big
  loss, after a big win, after many folds in a row, late in a sitting, and when they are down for the
  sitting. "Shown" means 2.5 standard errors by person, and that the hands held back are foretold better
  with it.
- A mood may only read the player's own chips and cards. Nobody reads or remembers anybody else.

## Who sits at the table

- Every person counts once, not by the hands they played. Regulars play the most hands, but they are
  few.
- A style is **solid** if people of that style are foretold to break even or win before the house
  takes its part. That is worked out from what all tuning people won and lost, as a smooth function
  of style, because one person's own result is mostly luck.
- One seat in four is solid at most. If fewer people are solid by themselves, that share stays.

## What decides whether it is good

Tuning range only, on the unseen people. Their first half in time shows who they are; the second
half is foretold.

1. **Bits a hand** (fold, call or raise in every spot, as the exam's scorer counts): this model; the
   exam's 12 types from its tuning file; 12 types fitted by the exam's learner on the same tuning
   people as this model; this model with one style for everybody. Errors by person. It has to beat all
   three by more than 2.5 standard errors.
2. **How they play** and the spread between people, beside real people.
3. **What simple players win** from them: `tag`, `lbr-call`, `b0`, and a small strategy file if one is
   cheap to make.
4. **What still differs.**

## Promises to whoever seats them

- `folk::table(seed, number)` gives five players. The same seed gives the same people and the same
  moves on every machine: every sum uses only additions, products, divisions and square roots, which
  all machines do alike.
- A copy taken in the middle of a hand goes on like the original with the same dice. The dice are the
  hand's own (`View::rng`), and everything a player remembers is in the copy.
- Sealed seeds refuse to play until somebody says why (`folk::open_sealed("why")`, or
  `--open-sealed WHY`). Nobody has played them. The sealed people were fitted by the same command as
  the tuning people, and only the fit's own figures were read.

## What this may cost

| Choice | What it may cost | How it would show |
| --- | --- | --- |
| Stakes of $1 and up, 2009 | The very weakest players are missing | Not at all here. Said in the README |
| No stacks | They play every hand as if 100 big blinds were normal | All-in figures, by eye |
| Kinds of hand, not cards | Fine reads of a board are lost | Bits after the flop, by street |
| A smooth distribution | The oddest single people are rounded off | The spread table |

## Seeds

1,317,841 to 1,317,860 tuning, 1,317,861 to 1,317,880 sealed.

| Seed | Use |
| --- | --- |
| 1,317,841, 1,317,842 | While building, and tests |
| 1,317,843 | How they play, beside real people |
| 1,317,844 | What simple players win from them |
| 1,317,845 | Speed |
| 1,317,846 to 1,317,860 | Held for whoever uses them |

## Changes

- **How a sitting is followed.** The site numbers the chairs anew in every hand. So a table is followed by
  who sits there: the person and two others at least who were there up to 400 seconds ago.
- **How means are counted.** First a person's own rate, averaged over people with enough chances. That
  favoured whoever had many hands. Now chances and times count by the hand, everybody weighing the same,
  so the mean is what a table of these people does.
- **What a fitted curve says.** It holds the hands and the common beginning every fit starts from (0,
  spread 1). The beginning is now taken out before the smooth distribution is fitted. With it in,
  everybody was pulled to the middle twice and invented people were too much alike. Found by the spread
  table while building.
