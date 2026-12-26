# River search that asks the council what the others hold

**The answer (26 December 2026, 08:53 UTC, read once): half a yes, so it stops short of a bot.** The council's guess at the other player's cards is better than today's, and the bot with the council wins **+0.41 ± 0.06 bb/100** more when its river search thinks with it (6.5 errors, 2.5 asked). But the old bar, a third of what the wrong guess costs, is reached at `amateur` only by a little and at `formula` not at all.

**And the more useful finding, beside the rule:** today's river search doesn't help a bot that has the council. It costs 0.39 ± 0.15, at `amateur` 1.65 ± 0.26. With the council's guess that loss is gone (+0.03 ± 0.15), and no more. So on rivers of two our best bot, the council alone, is as good as either.

$0, offline, our own programs only. It adopts nothing and changes no bot.

## Like you're five

On the last card, our bot can stop and think the hand through anew. To do that it has to guess which cards the other player has. Today it guesses: "you play like me, or maybe you have just anything". Weak players don't play like us, so the guess is wrong, and a wrong guess spoils the thinking.

But our bot has a second helper, the council. It has watched this player all evening and knows how several kinds of weak players play. So we ask the council what the other one is likely to hold, and think with that. Only against somebody the council is sure about. Against everybody else nothing changes.

**What came out:** the helper does guess better, and the thinking gets better with it. But the helper already knew what to do against weak players. So thinking on top of its advice adds nothing that we could see.

## The result

200 sessions of 300 hands at each table (700 to 899), 12,353 rivers of two, none that couldn't be worked out. `posterior`, chosen on practice. bb/100, ± one standard error (`read.py rule rows posterior`):

| Table | Rivers | Search with the true hands, more than today's search | A third of it, the bar | Search with the council's guess where the council is open, more than today's search | More than the bar | **With the council on top, more than the council with today's search** |
| --- | --- | --- | --- | --- | --- | --- |
| `formula` | 4,354 | +3.39 ± 0.34 | +1.13 | +0.72 ± 0.18 | **-0.41 ± 0.17** | **+0.41 ± 0.11** |
| `amateur` | 3,743 | +5.84 ± 0.32 | +1.95 | +2.21 ± 0.22 | **+0.27 ± 0.16** | **+0.86 ± 0.15** |
| `learned` | 4,256 | +1.33 ± 0.13 | +0.44 | +0.08 ± 0.10 | (not asked) -0.37 ± 0.09 | **-0.02 ± 0.05** |
| Mean | | | | | | **+0.41 ± 0.06** |

- **Point 1, no:** 2 errors above the bar were asked at `formula` and at `amateur`. It is 2.4 errors below at one and 1.7 above at the other.
- **Point 2, yes:** 6.5 errors, 2.5 asked, and behind at no table.
- So the rule's third line holds: "Only 2. It helps less than hoped for. The manager decides whether that is worth the next step."

**What stands beside the rule** (from the same rows, not asked for before, so no more than a hint, but the errors are small):

| More than the council alone, our best bot | `formula` | `amateur` | `learned` | Mean |
| --- | --- | --- | --- | --- |
| The council with today's river search | +0.12 ± 0.30 | **-1.65 ± 0.26** | +0.37 ± 0.23 | **-0.39 ± 0.15** |
| The council with search and its own guess | +0.52 ± 0.29 | -0.80 ± 0.23 | +0.35 ± 0.23 | **+0.03 ± 0.15** |
| The council with search that knows the true hands | +1.90 ± 0.31 | +0.48 ± 0.25 | +0.64 ± 0.23 | +1.01 ± 0.15 |

- **Where the council is open but plays as the file, today's search plays something else, and against weak players that is worse than the file.** Search thinks that they play the river well. Even with their true hands it wins only 1.0 more than the council alone.
- Without a council today's search was a little ahead of the plain file at two tables (+0.75 ± 0.33, +0.63 ± 0.27) and not at `amateur` (-0.47 ± 0.39).
- The council's guess is best early and stays so: at `formula` +0.30, +0.14 and +0.28 in the three thirds of a session, at `amateur` +0.75, +0.69 and +0.78 (`read.py when`). At `learned` the council is open in only a third to a little over half of the rivers.

**What I would do with it** (the manager decides; point 3 was answered in part the same morning, in the next section):

1. **Not the steps under "If it passes".** The gain is over a bot that we don't have. Over the one we have it is nothing.
2. **Any bot with the council and river search needs a look at `amateur` first.** That goes for `../one_bot/` too: there today's search under the council may cost 1 to 2 bb/100 on rivers of two.
3. **One cheap question is left:** the plainest form of search, the one that never makes a move that the file makes under 1% of the time (`runs/anchored/` on `claude/anchored-1`), was far better at `amateur` (+2.71 ± 0.36 over the file, where today's was at 0). With the council's guess in it, does it beat the council alone? Same instrument, fresh sessions, about 4 hours of one free machine.

## Search under the council: which form costs nothing?

**The answer (26 December 2026, 10:46 UTC, all three tables): yes, one form wins under the council. It is `known`: today's river search, but it never makes a move that the file makes under 1% of the time with that hand. +0.75 ± 0.08 bb/100 more than the council alone, our best bot (9 errors, 2.5 asked), and ahead at every table.** Today's search as it is loses 0.39 ± 0.15.

bb/100 more than the council alone, 200 sessions a table, 12,353 rivers of two, the same ones as above, all paired (`read.py under under`):

| | `amateur` | `formula` | `learned` | Mean |
| --- | --- | --- | --- | --- |
| Today's search | **-1.65 ± 0.26** | +0.11 ± 0.30 | +0.37 ± 0.23 | **-0.39 ± 0.15** |
| The same, resting where the council is open | +0.02 ± 0.17 | +0.63 ± 0.24 | +0.36 ± 0.19 | +0.34 ± 0.12 |
| **`known`** | **+0.67 ± 0.14** | **+0.47 ± 0.14** | **+1.11 ± 0.14** | **+0.75 ± 0.08** |
| `known`, resting | +0.44 ± 0.10 | +0.41 ± 0.10 | +0.93 ± 0.13 | +0.60 ± 0.06 |
| `raises` (holds back rare bets and raises alone) | -0.71 ± 0.25 | -0.18 ± 0.19 | -0.39 ± 0.21 | -0.42 ± 0.13 |
| `raises`, resting | +0.16 ± 0.18 | +0.27 ± 0.12 | -0.19 ± 0.17 | +0.08 ± 0.09 |

- **By the rule below** four things had to hold, and they do: the mean is far more than 2.5 errors above zero, no table is behind, it has the largest mean, and no simpler form is within one error (today's search, resting, is 0.41 ± 0.11 behind it). **So `known` is the form to be tried in a bot.**
- **By the manager's rule for the exam:** `known` is above -1 and not behind at any of the three, with and without resting. The other half of that rule, the exam kit's chance table, isn't worked out here.
- **The manager's guess was right about today's search:** its loss comes from where the council is open (-0.72 ± 0.09 in the mean, -1.68 ± 0.20 at `amateur`). Resting mends that. But `known` mends it better, and doesn't need resting: where the council is open it even wins a little more than the file (+0.15 ± 0.05).
- **Holding back only bets and raises isn't enough:** `raises` is 1.17 ± 0.09 behind `known`, at each table by 5 errors or more. So much of the harm is in calls, checks and folds that the file hardly ever makes. That is a warning for every form of full search with `only=raises`.
- Without a council `known` is +1.79 ± 0.11 over the plain file, today's search +0.30 ± 0.19.
- The council was open at 87%, 83% and 46% of the decisions.
- The rows come from eight machines and agree with this morning's: today's search comes out the same at all three tables, to 0.01.

### A smaller blind share under the council: no (26 December 2026, read at 10:35 UTC)

River search doubts its own guess of the others' cards: a fifth of the time it thinks of "any hand". Without a council a smaller doubt, 5%, was worth a little (`../strong_guess/README.md`). Under the council it isn't.

**The rule, written at 09:47 UTC before any row:** 5% takes the place of 20% (`known` with `blind=0.05`) if it is ahead by an error or more at `amateur`, and not 2 errors behind at what is played of `formula` and `learned` by then. The same rivers, the same council, bb/100:

| | Sessions | 5% less the council alone | **5% less 20%** |
| --- | ---: | ---: | ---: |
| `amateur` | 200 | +0.76 ± 0.15 | **+0.09 ± 0.02** |
| `formula` | 120 | +0.63 ± 0.18 | **+0.04 ± 0.03** |
| `learned` | 100 | +0.86 ± 0.17 | **-0.23 ± 0.04: behind by 5 errors, so no** |

So the exam's bot keeps 20%. `share/share.sh` played it on eight machines, `share/read.py KIND under -- share` reads it, and the rows lie beside them.

**The plan below was written at 09:11 UTC,** after the run had started and before any of its rows was opened.

**Why now:** the bot with full thinking under the council was opened at 09:00 UTC (`../one_bot/`). At the amateurs' table it is 3.47 ± 1.03 behind the council alone, 2.06 ± 0.71 of it on the river. The hint above says the same of the river (1.65 ± 0.26). So the manager asks: what does river search cost or win under today's council, in these forms?

| | Where the council plays another move than the file | Where the council is open and plays as the file | Where the council is shut |
| --- | --- | --- | --- |
| The council alone, our best bot | the council | the file | the file |
| Today's search under it | the council | search | search |
| `known` (`known=0.01`: never a move that the file makes under 1% of the time with that hand) | the council | that search | that search |
| `raises` (`known=0.01&only=raises`: the same for bets and raises alone) | the council | that search | that search |
| **Resting**, for each of the three | the council | **the file** | that search |

**Why resting may be the point:** the council has looked at a weak player with its models and found that no move beats the file's. Then a searcher who believes that everybody plays like us overrules it.

**The same rivers as above:** sessions 700 to 899 at each table, the same cards, `amateur` first, then `formula` and `learned`. The file, the council, today's search and both together are worked out once more, and on four sessions they came out the same to 4 chips a river. So everything is paired. The true hands and the models' hands are left out, which makes it twice as fast.

**How it is read** (`read.py under FOLDER`): each form less the council alone, by session. `amateur` is opened as soon as it is there, because the bot is stuck on it. **A form is good enough to be tried in a bot** if the mean of the three tables is at least 2.5 errors above zero and no table is 2.5 errors below. If several are, the one with the largest mean, unless a simpler one (today's search, resting) is within one error of it. If none is, the river stays with the council alone. It adopts nothing: the bot that gets the form is tested on fresh hands by `../one_bot/`.

**The manager's own rule for the exam** (09:30 and 09:41 UTC, also before any row was opened): the bot with river search goes to the exam first if the form's best figure under the council, less the council alone, is above -1 at each of the three weak kinds and not clearly below it anywhere, and the exam kit's own chance table gives it one half or more. The form it has in mind first is `known`. That is another question than the one above. Both are answered.

**Is resting here the same as `both:rest=open` in `../one_bot/SECOND.md`? Yes.** Both take the council's word wherever it is open at this very decision: everybody still in has paid, the hand counts, and nobody looks too much like us. Read in the code of both (`Followed::open` here, `Adviser::judged` there, set at the same place), not played against each other. Here it is asked on the river only.

**What it can't say:** nothing about the turn and the flop, and nothing about strong tables, where the council is hardly ever open.

**The command for another machine** (from the root of any checkout of this repository, on a free one; the same command goes on after a stop):

```
git fetch origin claude/cheaper-safety-1 && { [ -d ~/river-under ] || git worktree add --detach ~/river-under 427da20a0cbdbe82c1282e023f33dbec872e977c; } && PART=learned bash ~/river-under/docs/research/runs/council_river/helper.sh
```

- `PART=learned` first. Then `PART=formula DOWN=1`: from session 899 downwards, because the machine of `claude/cheaper-safety-1` plays `amateur` and then `formula` from 700 upwards. FROM and TO share a table: `PART=learned FROM=700 TO=800` and `PART=learned FROM=800 TO=900`. About 2.5 minutes for ten sessions.
- It builds (`cargo build --release -p exam --example council_river`), checks the bot's file and the card groups by their fingerprints, and plays one practice session that never counts: every river has to come out as on the first machine (`known/`). Then ten sessions at a time.
- After every ten sessions the rows are packed unread in `docs/research/runs/council_river/under/` of the checkout where the command was given. **Commit that folder on your own branch, first line "RIVER UNDER THE COUNCIL, PART: played FROM to TO".** It may be stopped at any time.
- **Who plays what** (the manager, 09:41 UTC): this machine `amateur` and `formula` 700 to 749. `learned` in four shares of 50 and the rest of `formula` in five go to seven other machines. Two shares end in the middle of a ten, so some sessions are played twice; the reader takes them once and stops if the two aren't the same.
- What it sets by itself: `FORMS='known:known=0.01,raises:known=0.01&only=raises'`, `CARDS` 1,319,171 (so `formula` is on 1,319,171 and `learned` on 1,319,173), 300 hands a session, today's council with its price of 0.06. `MIXES` isn't used here.

The forms are `claude/anchored-1`'s, taken over from its commit a14356f70.

## Why

From the river's truth test with `big-tree` itself in the seat (`../search_next/river/truth/BIG_TREE_RESULTS.md`, on main since 26 December), in bb/100:

| Five of | Today's river search over the plain file | If it knew the others' true chances of every hand | So the wrong guess costs | A third of it, the bar |
| --- | --- | --- | --- | --- |
| `learned` | +1.35 ± 0.27 | +2.47 ± 0.28 | 1.12 ± 0.13 | 0.4 |
| `formula` | +1.36 ± 0.33 | +5.49 ± 0.39 | 4.13 ± 0.33 | 1.4 |
| `amateur` | +0.99 ± 0.54 | +6.31 ± 0.61 | 5.32 ± 0.39 | 1.8 |
| itself | +2.29 ± 0.30 | +3.22 ± 0.33 | 0.93 ± 0.10 | |

Three better guesses were tried on 24 December and failed by far (`../search_next/river/better/RESULTS.md`). None of them knew anything about the players at the table. The council does.

## How it is built, all from parts that exist

| Part | From | New |
| --- | --- | --- |
| When to trust it | The council's own safety: surely unlike us, by the notes and by this hand, and the player's account covers the hand's price | nothing |
| What the other one holds | The council's models, 12 of each kind, those that fit the notes best. Each says for all 1,326 hands how likely it is to have played the hand as we saw it | `Council::hands_at` hands these numbers out. Until now the council drew single hands from them |
| Putting the kinds together | | `Mix`: every kind counts the same (`equal`), or by how well it foretold this player (`posterior`). Perhaps with today's blind share on top (`+0.2`) |
| The thinking | Today's river search. It could already start from given hands: the truth test uses that | nothing |
| Who decides | The council's own move stands where it differs from the file's. Elsewhere search plays | `Way` in `engine/crates/search/src/council_river.rs` |

**It is off.** No agent's name asks for it, so every bot plays exactly as before. If the test says yes, it gets a name of its own.

**The price.** A hand in which the council is open is already charged to the player's account, whether the council changes a move or not. So nothing new is charged. But somebody who only acts weak may win more from an open hand than before, because now more of our moves lean on what the models say. That has to be measured before anybody proposes this for a real bot (below, "If it passes").

## The simplest first test

The truth test's instrument, with the council behind the chair (`engine/crates/exam/examples/council_river.rs`):

- The plain file plays sessions of 300 hands against five weak players. A council behind its chair sees what the seat sees, and keeps its notes and accounts as it would at a table.
- Every river of two that the seat reaches is then worked out over all hands of both, once for every way to play it. So the difference between two ways has no luck of the cards in it.
- The real chances of the weak player come from asking it 64 times with each hand. Search that "knows the truth" is told another set of 64 draws than the one it is scored on.

| Way | What plays the river |
| --- | --- |
| `file`, `guess`, `truth` | the plain file; today's search; search that knows the true hands. As in the old test |
| `X-open` | search with the models' hands where the council is open, today's search elsewhere |
| `council+guess` | the council, and today's search where it would play as the file: what we could already build today |
| `council+X` | the same, but with the models' hands where the council is open |
| `truth-open`, `council+truth` | the ceiling for both |

**The council** is today's (`pays=0.06`, credit 7.5). The kinds of model that are related to the table's players sit out, as in all our honest tests: G at `formula`, R at `amateur`, T and D at `learned`.

**The file in the seat** is our best bot's own, `big-tree` (small form, sha256 `05a2ae68...`, all numbers the same), with its 200 card groups. (Until 01:55 UTC this page said "the lab file": `big-tree` came to this machine at 01:58, before any row.)

**Checked first, with no new figure (26 December, 03:52 UTC): it is the same instrument.** The program played the old test's first 600 hands again (`formula`, cards 1,318,641, 30 hands a table number, players of 1,316,700) and was held against the old rows (`../search_next/river/truth/lines/big-tree-formula.jsonl.gz` on main). All 36 rivers are there. `file` is the same to the last digit at all 36, `guess` and `truth` at 34. The other two are apart by at most 0.3 chips of a pot of 250 and 682, and both have lines rarer than 2 in 1,000: those the file plays on in every way, and with more ways fewer lines are that rare.

**What the check found:** the old rows had `big-tree` in the seat without `read=never-all-in+near-all-in`, the way our best bot reads bets that its tree doesn't know (`READ` in `tools/exam/make_config.py`). With that reading the same 600 hands reach 39 rivers instead of 36, and 10 of the 36 have another value, most by less than 2 chips, one by 670 (today's search in a pot of 18,702). So the figures of the table above are for the file with the plain reading. The runs here use the bot's own reading (`READING` in `run.sh`), so their bar is worked out from their own rows, not from that table.

### The rule, read once

One way of putting the kinds together is chosen on practice sessions, which don't count. **How it is chosen (written at 03:53 UTC, before any practice row was looked at):** 60 sessions at each of the three tables, four ways: `equal`, `posterior`, and both with today's blind share (`+0.2`). The one with the largest `council+X` minus `council+guess` in the mean of the three tables plays. If `equal`, the simplest, is within one error of it on the same sessions, `equal` plays. The number of sessions that count is set from the practice's spreads, not from its averages, and written here before the first one.

**What the practice said (26 December, 05:22 UTC; sessions 900 to 959 at each table, cards 1,319,200, none of it counts):**

| Hands from | At `formula` | At `amateur` | At `learned` | Mean of the three | More than `equal`, same sessions |
| --- | --- | --- | --- | --- | --- |
| `equal` | -0.14 ± 0.28 | +0.35 ± 0.21 | -0.10 ± 0.10 | +0.04 ± 0.12 | |
| `posterior` | -0.21 ± 0.31 | +0.45 ± 0.26 | +0.13 ± 0.08 | +0.12 ± 0.14 | +0.08 ± 0.06 |
| `equal+0.2` | -0.13 ± 0.18 | +0.24 ± 0.22 | +0.08 ± 0.07 | +0.06 ± 0.10 | +0.03 ± 0.05 |
| `posterior+0.2` | -0.24 ± 0.21 | +0.27 ± 0.24 | +0.19 ± 0.07 | +0.07 ± 0.11 | +0.03 ± 0.07 |
| the true hands (the ceiling) | +0.89 ± 0.40 | +1.87 ± 0.23 | +0.26 ± 0.07 | | |

(`council+X` minus `council+guess`.) **`posterior` plays:** it has the largest mean, and `equal` is 1.3 errors behind, more than one.

**How many sessions count: 200 at each table, 700 to 899, and no more after that.** From the practice's spreads that gives an error of about 0.21 at `formula` and 0.17 at `amateur` for point 1, and 0.08 for the mean in point 2, so point 2 can see a gain from about 0.2 bb/100. A smaller one wouldn't be worth the work. The practice makes me expect a no at `formula` (`posterior-open` minus `guess` +0.07 ± 0.40). It is played all the same: 60 practice sessions are no answer, and the rule was written for these.

Then, on fresh sessions and cards:

1. **The old bar for a better guess, at `formula` and at `amateur`:** `X-open` minus `guess`, less a third of `truth` minus `guess`, is at least 2 errors above zero.
2. **It has to help the bot we really have, the one with the council:** `council+X` minus `council+guess`, the mean of the three tables, is at least 2.5 errors above zero, and at no single table 2.5 errors below.

| Answer | What follows |
| --- | --- |
| Both hold | It goes on: the steps below |
| Only 1 | The hands are better, but the council already wins what they are worth. It stops |
| Only 2 | It helps less than hoped for. The manager decides whether that is worth the next step |
| Neither | It stops, with this fact |
| More than 1 river in 100 at a table can't be worked out | No answer |

`run.sh` plays it, `read.py rule FOLDER X` works it out (tests: `tools/council/tests/test_council_river.py`).

### If it passes

1. A bot that really sits at a table with it, and a match against the council with today's search. The instrument knows no memory effects and only rivers of two.
2. What somebody wins who acts weak and then strikes, with this in the seat, against today's price. It may cost more than 0.06.
3. The turn and the flop, where the same hands could be used.

## What it can't say

- Only rivers of two players that the plain file reaches. A council that plays the earlier streets reaches others.
- It knows the others' hands better, not their habits. Search still thinks that they play the river well. The council's own moves are what uses the habits.
- The weak players are three kinds of programs, not people.

## Seeds

`council-river`, 1,319,161 to 1,319,200 (`docs/research/seeds.json`): cards with `big-tree` in the seat 1,319,171 (`formula`), 1,319,172 (`amateur`), 1,319,173 (`learned`), 1,319,174 (five of the file itself, explains only); 1,319,161 to 1,319,164, in the same order, were meant for the lab file and are held; practice and speed, never counted, 1,319,199 and 1,319,200; the rest held. The weak players are the exam's tuning people of 1,316,671, sessions 700 to 899 for what counts, 900 to 999 for practice. No held-out table, no sealed people, no judging seed.

## Beside another run

Builds and tests of this ran beside part 4 of the thinker (`../exam/thinker/`) from 01:29:39 UTC on 26 December. Until 01:42 they took up to one of the four cores, although they ran with `nice -n 19`: this system shares its cores between sessions first (`autogroup`), so `nice` only counts within one. From 01:44 on they ran with `echo 19 > /proc/self/autogroup` and took about a tenth of a core. Part 4's results don't hang on the clock, its times do.
