# The braver exam, a second reading

**Status, 30 December 2026, 07:26 UTC: SAME. Both candidates pass, by both readers.** Read once at 07:24 UTC, after the manager's word, from the rows at 428882209. My reading was printed and pushed (47fda2254, [`second/READ.md`](second/READ.md)) before I opened the manager's page.

**Like you're five.** Two people added up the same bill, each with their own pencil. All 173 numbers came out the same. Both braver bots win clearly more from weak players and lose nothing we can see to strong ones.

| bb/100 over today's best | A (`lent-rise-0.02`) | B (`trim-rise-0.02`) | Asked |
| --- | ---: | ---: | --- |
| All weak tables, test 1 and test 2 | +31.99 ± 1.25, +31.38 ± 1.41 | +21.02 ± 1.03, +22.45 ± 1.17 | 2.5 errors each: 26 and 22, 21 and 19 |
| **All weak tables** | **+31.68 ± 0.94** | **+21.73 ± 0.78** | |
| `formula`, `amateur`, `learned` | +50.98 ± 2.21, +8.25 ± 0.95, +35.82 ± 1.46 | +35.89 ± 1.74, +7.70 ± 0.89, +21.61 ± 1.27 | none down to -2, error included |
| All strong files; the strangers alone | -0.06 ± 0.05; -0.06 ± 0.06 | -0.04 ± 0.04; -0.05 ± 0.05 | not down to -0.75 |
| One strong file alone among five wins more; a stranger | +0.07 ± 0.06; +0.09 ± 0.09 | +0.01 ± 0.06; +0.02 ± 0.08 | at most +0.75 |
| fcpa6, wide-T | the very same bot to them, to the last digit | the same | at most 5 and 20 more |
| **Verdict** | **passes** | **passes** | |

- **Side by side:** `second/beside.py` takes every figure off the exam's page and holds it against mine: 173 of 173 the same to the last digit shown, and the same two verdicts. In my printed page one figure that decides nothing stands otherwise, A less B among strong files: +0.00 ± 0.05 there, -0.02 ± 0.03 on the exam's page. I had taken the hand held there and not all hands; that is put right.
- **No verdict hangs on a reading that the plan leaves open.** 1.96 or 2.06 errors, groups or each strong file, fcpa6 against whom: all the same. Of the 48 mixtures 10 would refuse, for both bots alike. All 10 count a changed move for the hand held alone, the rougher way that `settings.json` doesn't use among strong files, and ask for more than the plan besides (each file by itself, or 2.5 errors).
- **All the exam's looks at itself hold.** 4,160 sessions were played by two machines, and none came out otherwise.

## What to know, though it changes no verdict

- **The ruler flatters the lead at the weak tables a little, perhaps.** It stands above the plain chips of the same sessions by 4.4 ± 2.0 for A (2.2 errors) and 4.6 ± 1.9 for B (2.5 errors); at 3 the exam would have said nothing. The two aren't two pieces of news: both share today's best and the cards. **By plain chips alone both still win clearly in both tests:** A +27.3 ± 2.1 (10.0 and 8.7 errors), B +17.1 ± 1.9 (6.9 and 6.0), and no weak kind comes near -2. So the honest size is "about 27 to 32" for A and "about 17 to 22" for B. (`second/chips.py`, looked at after the reading.)
- **A wins 9.95 ± 0.78 more than B, all of it at `formula` and `learned`.** At `amateur` the two are level (+0.56 ± 0.92).
- **What the exam doesn't see** is the cheat who first plays badly on purpose. His figures are in [`../../council/alone/safer/CHECK.md`](../../council/alone/safer/CHECK.md): alone beside weak players he takes about 17 from A, 2 from B and 3 from today's best. So the pass reads "not to be adopted yet" until the owner's line on that stands, as the plan says.
- **What a second reading can't find:** a fault in the rows themselves. Both readers add up what one engine wrote.

## A rule with two readings: against whom do fcpa6's 5 count?

**Decided by the manager at 06:18 UTC, before any counted row was read: reading (a).** fcpa6 may win at most 5 more, error included, from the new bot than from today's best itself and than from that bot without its thinking; wide-T at most 20 more than from R+. For the attackers' error the exam's reader stays at 2.06 and mine at 1.96, and if a verdict hangs on that, both pages say so.

`PLAN.md`: "fcpa6 at most 5 more, wide-T at most 20 more than from the fixed file R+." For fcpa6 it names nobody, or R+.

| Reading | Where it stands | What it lets through |
| --- | --- | --- |
| **a. 5 more than from today's best itself, and than from that bot without its thinking** | what the exam's reader does | the least |
| b. 5 more than from today's best **without its thinking** alone | `../thinker/PLAN.md`: "Today's best in this line always means the plain file under the thinking bot"; the last exam's page prints it so | today's best stands 10.59 ± 1.70 better there, so a bot from which he takes about 12 more than from today's best still passes |
| c. 5 more than from R+ | the sentence itself, if "than from the fixed file" belongs to both | `../thinker/PLAN.md` calls the figure for that unusable, and the settings hold none |

A made-up bot from which fcpa6 wins 10 more is refused by (a) and passes by (b), all else the same. **My proposal: (a), the strictest and what the reader does already.** In the practice he met the very same bot, and then all of them say the same.

## Where the plan is silent, but its own tables or the settings settle it

I read these so, and so does the exam's reader:

| | Read as | What settles it |
| --- | --- | --- |
| "Errors are included": how many? | 1.96 at the tables. The exam's reader takes 2.06 for the two attackers, I take 1.96 | The owner's "lower 97.5% bound" (`../../audit_2026_12_23/APPENDIX.md`, section 5). The plan's own table: level at `amateur` passes 34 times in 100. With 1.96 that is 33, with 2.5 it would be 16 |
| Limits on each test, or on both together? | Both together | The same table |
| "One strong file alone among five of it": each one, or all together? | The four together, and the three strangers together | The plan's table: 0.40 more at each stranger passes 94 times in 100 |
| "Strong files not 0.75 worse": each? | The four together, the strangers together | The same: 90 in 100 |
| The three weak kinds together | Each counts the same, though `amateur` has more hands | The plan's error of 1.23 |
| "The strangers must say it too, with 2 errors" | Both tests together | `../thinker/PLAN.md` |
| A changed move counted for the hand held, or averaged over all hands? | Over all hands, at the weak tables for the hand held | `ways` in `settings.json`, fixed before |
| "One look, when every row is there": also `tiny` and fcpa6's long sessions, which decide nothing? | **I wait for them, the exam's reader doesn't** | Nothing. If they are there, it makes no difference |

**Of these, only the number of errors could turn a verdict, at `amateur`.** With an error of 1.3 there a bot must lead by 0.6 with 1.96 errors and by 1.3 with 2.5. My page prints the verdict under all 48 mixtures of these readings (2.06 errors among them), so everybody sees if one hangs on them.

## The reader

`second/second.py`, written from the plan's words between 06:10 and 06:14 UTC. **Not quite a stranger's:** last night I checked the exam's kit ([`CHECK.md`](CHECK.md)) and had read its reader then. I wrote mine without looking at it again and took nothing from it. Afterwards I looked, to see which readings it takes. After that look I changed two things: the figure is now the average over all hands and not the calmer of the two ways, and fcpa6 is held against both bots.

- **On rows whose figures are known** (the last exam, `../thinker/kit/rows-FOUR`, 29,056 sessions): the leads I compared with its second reading are the same to the last digit shown (`small` +2.65, `bot` +2.66, `formula` +0.57, `amateur` +1.76, one small stranger alone -3.11).
- **On 14 made-up exams with two candidates** (`second/trial.py`): every verdict is the same as the exam's reader's, for both candidates. Among them a win, a tie, each limit broken, a missing session, a session that came out otherwise on another machine, a second name that isn't 0, a ruler that doesn't see `D`, a bad bot that isn't bad, chips that are 9 off, another file and another commit.
- It refuses counted rows until it is told when the word was given.

```
KIT=A_CHECKOUT_OF_17f17437f python3 docs/research/runs/exam/braver/second/trial.py FOLDER
WORD='06:00 UTC, commit ...' python3 docs/research/runs/exam/braver/second/second.py read ROWS SETTINGS
```
