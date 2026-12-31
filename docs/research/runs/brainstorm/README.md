# Throwing ideas at the wall: what could make our bot better that nobody has tried ($0)

**Like you're five.** We asked five different people who don't exist: a gambler, a researcher, somebody who knows nothing about poker bots, a poker professional and an engineer. Each wrote down the ideas they liked best, sober ones and mad ones. For every idea there had to be a small, free test that can kill it. Then we started the tests.

**The owner's wish** (30 December 2026, about 10:55 UTC): brainstorm from unconventional to conventional and see whether any idea sticks. Five fresh sessions wrote the lists between 11:12 and 11:53 UTC, each without seeing the others. The figures marked G are their guesses. Those with ± were counted, most of them in a small look that decides nothing.

**Status, 30 December 2026, 12:25 UTC:** all five came to the same idea first, bet one blind where we would check. Seven tests run on free machines. No idea is in our bot, and nothing here adopts anything.

## Being tested

| Idea | In plain words | What was seen or guessed | Who, where | Killed if | Seeds |
| --- | --- | --- | --- | --- | --- |
| **One blind** | After the flop bet one single blind where the file would check. Bots that play from a book fold far too often to it, because they read it as a bet of a third or half of the pot | **+16.9 ± 1.1 bb/100** among five of the outside bot, 12,000 hands, thinking off. Among people who don't fold to it, it costs: folk -9.6 ± 3.1, five of our own mended file -5.2 ± 1.0. So it needs a count for each player that switches it off | `claude/fresh-eyes-1`, `../council/alone/one_blind/` | under +5 at the outside bot, or more than 1 lost at the folk | 1,321,261 to 300 |
| **The loaded coin** | Where the file mixes two moves, it throws a coin. Let the council's four kinds choose instead, from the first hand on, without gate or price: both moves are the file's own | 4.3 of the council's 17.2 at mixed tables come from such moves. G: +2.5 | `claude/one-bot-1`, `../council/alone/loaded_coin/` | under +1.5 at mixed tables, or a learner wins clearly more | 1,321,301 to 340 |
| **Fuzzing** | A program writes 180 one-sentence habits and plays each against strangers and against our whole bot. What beats us is a hole. What beats strangers and not us is a weapon | G: +3, and safety | `claude/big-pots-1`, [`../exam/thinker/fuzzing/`](../exam/thinker/fuzzing/README.md) | nothing ahead by four errors | 1,321,341 to 380 |
| **The answers** | A small formula learns at the table how each player answers a bet, by its size, starting from many made-up crowds | At best +24.2 ± 1.6 over our best council, +17.6 ± 1.6 if nobody is told apart | `claude/bold-fielded-1`, [`../council/answers/`](../council/answers/README.md) | by its page | 1,321,381 to 420 |
| **How much to bring, and a shallower book** | Sit down with more chips where the others are weak. And at a weak table play the book for fewer chips, which won 3.5 to 4.8 more there | G: +6; +1 to +3 | `claude/stack-sizes-1`, `../stack_sizes/` | under +5; under +2 | 1,321,421 to 460 |
| **The company** | If four at the table are surely weak, believe it sooner of the fifth | waiting for the gate costs 9.0 ± 4.1 at all-weak tables, that is the roof | `claude/one-bot-lines-amateur`, `../council/company/` | the roof under +3 | 1,321,501 to 540 |
| **The false draws** (not from the lists, found by the audit of the same morning) | Two of our four kinds of model call one card beside two of its suit a strong draw, so they think that nobody folds on the flop | 35.8 of 100 random flop hands are called one, 7.4 are one | `claude/bold-safety-1`, `../council/draws/` | under +3 at the exam's three kinds | 1,321,461 to 500 |

Two small ones beside them: **the same floor** (`claude/search-road-lines-2`, 1,321,541 to 580: may one odd move of a shown hand count ten times as much against our file as against a model?) and **a smooth D** (`claude/search-road-1`, 1,321,581 to 620: the kind of model that still holds a row for each recorded person gets a distribution instead, as the folk has).

## Waiting for their turn

| Idea | Guess | Why it waits |
| --- | --- | --- |
| Two gears for the head: think with less doubt about the others' cards while everybody looks strong | +0.3 to +0.5 among strong strangers; the parts were seen at +0.26 ± 0.06 and +0.31 ± 0.09 | Needs a machine with the outside bot |
| Hear how loudly they bet: a bet's size is a word too | +1 to +2 at real people, 0 at the exam's kinds | It is part of "the answers" |
| Three scores a person (entering, answering, betting) instead of one | 0.03 bits a move or it dies | After "the answers" |
| Send a learner to the strangers and keep the leaks that several of them share | +2 to +10, a quarter sure | After fuzzing |
| Shout with the best hands on the river, speak between their bet sizes | +1 to +6 against bots that round bets | After fuzzing; worth nothing against somebody who thinks |
| Keep the page: notes that last longer than an evening, for programs that come back under the same name | +1.5 ± 0.7 with two weak ones, +2.6 ± 0.8 with three | Only for our own bots; no page on any person |
| Pick the table, leave the table | +7 to +10 | Easy money, not strength. It changes no move of the bot |

## Thrown away, with the reason

Paying early to see somebody's cards (the roof is 1.5 to 2.6), choosing a seat by who sits left of us (-3.5 ± 7.1 in the count that was meant to show it), squeezing the strong player out of the pot (+1.3 ± 1.4), a river bluff of two pots with hopeless hands, angry losers, insurance, one theory a hand (guessed -5 to +10), a private book trained during the evening (a fifth sure).

**One number a player for how often they give up, used only for the price of raises** (31 December 2026, [`../council/rest/WHO_GIVES_UP.md`](../council/rest/WHO_GIVES_UP.md)): our raises lose at amateurs and real people because of the hands that stay in, not because we don't know how often they give up.

**A warning that all of them share:** the first idea and its cousins beat bots that play from a book. They win nothing from a bot that thinks, and nothing from people. So whatever they win is reported by itself and never called strength.

**A lesson for all ideas with models in them** (31 December 2026, [`../council/rest/WHERE_DARING_PAYS.md`](../council/rest/WHERE_DARING_PAYS.md)): more dice make a wrong picture sharper, not truer. Trying a move out on twice as many deals takes away luck. It doesn't take away what the models have wrong about the player, and raising against people is where they are wrong most.
