# The night kit: four questions of an outside reader

31 December 2026, $0. **Status: the plan stood at 22:56 UTC, before any counted hand; the kit was closed on 1 January 2027, 00:39 UTC, and once more at 00:52 UTC so that the machines' queue can start it (how it starts and says that it is through; no size, seed or verdict changed, one check more: the practice hands' numbers, below). Tried under the queue's own program on made-up files: played, killed in the middle, started again, and it went on where it was. Nothing here adopts anything.**

**Like you're five.** Our newest robot wins a lot from weak players. But who are these weak players? We made most of them ourselves, and our robot's helper learned from cousins of theirs. That is like winning at hide and seek in your own house. So tonight the robot plays in other houses: with pretend people made out of real people's habits, with our own weak players after the helper has forgotten their cousins, and with a strong stranger whom it has never met.

## Who plays

| Name | Who | Page |
| --- | --- | --- |
| `next` | our best bot since 31 December, told that it sits alone | [`../../exam/told/FROZEN_NEXT.md`](../../exam/told/FROZEN_NEXT.md) |
| `B` | our best bot from 30 to 31 December | [`../../exam/braver/FROZEN_BRAVER.md`](../../exam/braver/FROZEN_BRAVER.md) |
| `five` | our best bot from 27 to 30 December: the same file, the first council | [`../../exam/thinker/FROZEN_FIVE.md`](../../exam/thinker/FROZEN_FIVE.md) |
| `B0` | the old rule engine, frozen | `tools/exam/b0.py` |

The first three are whole bots, thinking and mend included, to the letter of their pages (`names.py check` holds them together). Everywhere: six seats, 100 blinds, evenings of 300 hands, the same cards and people for all in one chair.

**Two ways to count.** *The ruler* is the exam's new one ([`../../exam/pieces/PLAN.md`](../../exam/pieces/PLAN.md)): both bots watch the same evening, a coin says who plays each hand, and every decision at which they differ is priced on 100 deals drawn anew. *Plain chips*: every bot plays the whole evening by itself, with all-in equity in place of the run-outs. The ruler is far calmer, and it is about 2 bb/100 too strict with `next` (an estimate for the exam's three kinds; nobody has it for the people here).

## 1. People

**How much of "+33 more at weak tables" is there at players made of real people, and is `next` ahead of `B0` there?**

| Table | Evenings | The ruler | Plain chips |
| --- | ---: | --- | --- |
| Five open folk, tables 0 to 399 of seed 1,317,844 (`engine/crates/folk`: a style each, drawn from 1,664 real people's hands of 2009) | 400 | `next` less `B` | `next`, `B`, `five`, `B0`, on the very cards of the older rows ([`../../exam/after/`](../../exam/after/)) |
| Five of `gut` (`engine/crates/gut`: they go by feeling, written by somebody who never saw our council) | 200 | `next` less `B` | the same four |

**The rule,** at the folk, by the ruler. x is the mean over the evenings, its 95% ends are x ± 1.96 standard errors:

- **It stands** if the lower end of `next` less `B` is over 25.
- **It falls** if the upper end is under 25.
- **Open** otherwise. The manager's forecast is 14 to 17, so it should fall.
- **`next` is ahead of `B0`** at the folk if, in plain chips evening by evening, the difference is at least 2 of its errors. The same is asked at `gut`, and said beside it.

`B0`'s rows at the folk are those of 25 December (`b0-rows.jsonl`). At `gut` it needs no private file, so it plays in the lab before the night (`b0-gut.jsonl` here), and nobody reads it before the rest.

## 2. Without relatives

**How much of the lead over `B` at the exam's three weak kinds hangs on models that come from the same maker?** Our council guesses at weak players with four kinds of model. Each of the exam's kinds has a cousin among them:

| The players | Their cousins in the council | What stays (`kinds=`) |
| --- | --- | --- |
| `formula` (thresholds) | G, invented players | TDR |
| `amateur` (hand-written) | R, hand-written amateurs | GTD |
| `learned` (from recorded hands) | T and D, types and doubles from recorded hands | GR |

`next` less `B` by the ruler, 60 evenings of each kind (tuning people, seed 1,316,697), once as the exam plays it (`GTDR`) and once without the cousins, in both bots and in the third one that plays a tried move on. The same evenings, cards and people both times.

**The rule,** on the mean of the three kinds, each counting alike: if the upper 95% end *without* cousins is under half of the mean that stands *with* them, **most of the exam's weak answer hangs on relatives.** Otherwise that isn't shown. Beside it stands the same figure with both errors counted (without, less half of with, evening by evening), and each kind by itself, which decides nothing.

## 3. An unknown strong one

**Does the council cost `next` anything at strong players that nobody of ours has met?** Five of the sealed week bot (`docs/research/runs/week_bot`), 170 evenings, by the exam's ruler for strong tables (forks, our own hand averaged). `next` less its own file with the same thinking and no council.

**It holds** if the lower 95% end is over -0.75.

## 4. Latecomers

Players who leave and new ones who sit down: a kit of its own, from another session.

## How long, how sure

Core seconds for an evening of 300 hands, measured on practice files on 4 cores (the real files cost about the same: in the exam of `next` its thinking took 0.85 to 1.05 core seconds a hand among weak players, here 0.7 to 0.9). Most come from evenings of 150 hands, doubled; four whole evenings at the folk took 446 s each by the ruler, and 234 s for `next` in plain chips. `night.py sizes 17` adds them up.

| Part | An evening costs | Core hours | The error to expect |
| --- | --- | ---: | --- |
| 1, the ruler | folk 490 s, `gut` 190 s | 65 | folk ± 1.2, `gut` ± 1.7 at most (big blinds a hand as at the exam's kinds) |
| 1, plain chips | folk 240, 175 and 175 s (`next`, `B`, `five`), `gut` 135, 110 and 110 s | 85 | folk about ± 4 for `next` less `B`, ± 6 for `next` less `B0`; `gut` ± 5 and ± 8 |
| 3 | 310 s | 15 | about ± 0.4, a guess |
| 2 | with cousins 585, 450 and 440 s, without 295, 230 and 210 s | 37 | ± 1.8 for the mean of the three |
| **All** | | **202** | **3.0 hours of 17 machines, with the ends of the blocks about 3.3** |

- **Part 2 is cut to 60 evenings of each kind,** as the job allows when all takes more than 3 hours (with 100 it would be 3.4 and more, before the ends of the blocks). It is still a little over 3, because part 1 costs about twice what the reader thought (150 core hours, not 80). Nothing else is cut.
- **If part 2 ends near its line** (the upper end within one error of the half), 60 evenings weren't enough, and the page says that and not "it isn't so".

## What it can't say

- **The folk are distant cousins of two of our models.** The council's types and doubles (T, D) come from recorded real tables of July 2009, and so do the folk: from other people's hands, by another maker and with another network. If `next` does well at the folk, a part of that may be this. `gut` was written blind, by somebody who never saw our council, and learned from no hands.
- **The ruler is strict with `next`:** the third bot that plays on doesn't plan ahead. At the folk and at `gut` nobody has measured by how much. The plain chips beside it aren't strict, but about four times as noisy. If the two are more than 2.5 errors apart, the page says so.
- All people here are open ones, for trying things on. No sealed person and no held-out table is played.
- People with moods go through the evening as it is really played. By the ruler that evening is half `next`'s and half `B`'s.
- 300 hands with the same five people. Real tables change.

## The rules of the run

- **Order of play:** 1, then 3, then 2, the longest blocks first. Every machine gets a mix, block by block to whoever has the least to do (`night.py share`).
- **Nobody reads a row before all are there.** `night.py read` refuses to start before that, and it reads once.
- **Seeds** 1,322,841 to 1,322,880 (`docs/research/seeds.json`): 41 the cards of part 1's ruler at the folk, 48 `gut`'s people and the cards of its plain chips (42 was meant for them and is set aside: while the reader was tried in the lab, at 23:12 UTC, it showed the mean of four of the 200 evenings that `B0` had played there. So there are new people, and `B0` played anew, unread), 43 the cards of the ruler there, 44 part 3, 45 to 47 part 2, 80 what is only tried. The plain chips at the folk use the cards of the older rows.
- **Before it counts,** each machine lets two old bots that need no file play tables 0 to 19 of the folk, and holds them against the rows of 25 December, to the last digit. Then every part plays two hands of practice, and the rows carry their check numbers (`practice.txt`). They must be the same on all machines: if one machine's differ, `night.py read` names it and reads nothing, and its share is played again elsewhere.

## What was tried

On practice files and practice cards, 31 December, none of it counted: both shares of two machines play every block once; stopped on purpose, the start line goes on; a third machine takes over a share whose machine is gone; a missing file stops it with a headline that names the file; the week bot comes out of the history and its card groups are built to the byte; the reader refuses rows that aren't whole, and reads made-up rows rightly on both sides of every rule. Old rows are the same to the digit with the changed ruler (the exam's three kinds by prices and in plain chips, a mixed table, the folk by the old ruler). Suites of `exam`, `folk`, `gut`, `search` and `council`: 839 passed, 0 failed, 19 left out as always.

**Not tried:** the real strategy file and its card groups, which aren't in the container where the kit was made. Each machine's first quarter of an hour is that try.

## What is new in the programs

- The exam's new ruler also seats people with moods (`exam::seated_prices`, `Five::People`). They live through the evening as it is played, and are asked what they would do in the mood in which the hand found them. Rows of the exam's own kinds stay the same to the digit. Tests: `engine/crates/exam/tests/seated_prices.rs`.
- `forks` seats the week bot (`week:GROUPS@FILE`), `examples/evenings.rs` plays whole evenings of any bots in plain chips, and `tools/exam/b0_folk.py --gut` seats `B0` at `gut`.
