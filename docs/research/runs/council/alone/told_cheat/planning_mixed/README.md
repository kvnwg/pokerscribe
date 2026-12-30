# Does planning ahead pay at mixed tables, too?

**Status, 30 December 2026, 17:29 UTC: running; no figure read.** The joined program gives the old rows of three check runs (12 sessions at two tables) to the last digit. $0, in one container, lab files. No gate: a figure with its error. Nothing is adopted here.

Another session found that a council that asks itself "and what will I do then?" (`ahead=12:2`) wins 33.1 ± 2.5 bb/100 more than our best bot's council from five weak ones. Tables are rarely all weak. So the same question where two or three of the five are weak and the rest are strong strangers.
Planning stands behind our lock: `trust=10:0.3` lets it count only while one of our weak kinds explains everybody still in (no more than 10 + 0.3 x hands bits above what that kind expects, when the hand starts; [`../upper/`](../upper/README.md)). Against anybody else the council plays as without it. Both words are the engine's of the joined code (commit 08c0c2532).

## What is played

The 16 mixed tables of [`../upper/lines.sh`](../upper/lines.sh), on the same cards (1,320,592): `formula`, `folk`, `amateur`, `learned`, two and three weak ones, beside each of two strong strangers, 300 hands a session. [`play.sh`](play.sh):

- **a.** The told form as the exam seats it (`rise=0.04&shared=off&door=0.02&fits=10:0.3`), with `ahead=12:2&trust=10:0.3`, less the same without those two words.
- **b.** Our best bot untold (`rise=0.02`), with the two words, less itself without them.

The forms without the two words were played before (`../upper/`), so they aren't played again. **First check:** at two tables, 4 sessions each, the joined program has to give their old rows to the last digit. If it doesn't, they are played again beside the new ones.

Rounds of 4 sessions a table: first a at all 16 tables, then b at all 16, then the next round of both; no table is begun after 18:45 UTC. A round that isn't whole isn't read, so every table counts the same number of sessions.

## How it is read, once at the end; a first figure after the first round of a

By session, every kind the same weight, one standard error, [`read.py`](read.py):

1. What the two words bring, bb/100: priced (each move of the council against the hand that the other really has, played on 60 times) and in chips won. All together, by number of weak ones, by kind.
2. The noise a hand: the spread of a session's difference over the square root of 300, in blinds, for both measures.
3. Core seconds a hand with the two words and without.
4. The share of hands with a move of ours that differs.
5. How often the lock shuts planning, by kind: of the hands in which the council was open to everybody in at one of our decisions, those in which somebody still in was over the line when the hand started. For a the told door is shut by the same line, so there it can only happen behind our best bot's own door.

One thing to keep in mind: both forms' evenings take different paths after the first move that differs (`../upper/`, the check), so the differences carry that noise as well.
