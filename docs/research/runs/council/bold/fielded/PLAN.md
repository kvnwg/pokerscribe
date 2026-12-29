# Which braver council wins as it is really fielded? The plan ($0, lab file)

**Written on 29 December 2026, 18:30 UTC, before any counted hand.** Nothing here adopts anything, and no gate changes.

**In plain words.** Our robot has four advisers. The first look (`../README.md`) sent one of them out of the room whenever the players at the table were its own cousins. In real play all four are always in the room. So here all four sit, and we ask again which braver way of listening to them wins, and whether it loses anywhere.

## Step 1: six forms, all four kinds of model seated

| Name | Words, all with `salt=1&home=seat` and the usual `kinds=GTDR` |
| --- | --- |
| `today` | `pays=0.06&credit=7.5` |
| `V2` | `pays=0.19&credit=5&agree=off&bluffs=agree` |
| `bold-agreed` | `pays=0.06&credit=7.5&bold=0.19:1:agreed` |
| `bold-average` | `pays=0.06&credit=7.5&bold=0.24:2:average` |
| `bold-fitted` | `bold-agreed` and `pull=1:1:0.03` |
| `average-0.24` | `pays=0.24&credit=7.5&agree=off` |

The exact words: `forms.txt`. The same seat, players, cards and dice for all, and the plain file beside them.

- **The file:** `five`'s own tree (today's), 60 card groups instead of 200, one hour of training on 4 cores, seed 1,320,421. It reads bets as today's bot does (`tiny-first`). Without the mend for very big raises, which belongs to the full-size file, and without the thinking.
- **The tables:** `formula`, `amateur`, `learned` and `gut` by the tuning players of 1,316,671, `folk` by the open people of 1,317,849, all from session 70,000 on. Many pages played the first few thousand sessions of these seeds, and I know of none that came this far.
- **The size:** 200 sessions of 300 hands a kind, in 25 rounds of 8 sessions a kind. Every other move than the file's is played out 60 times against the very players at the table (`--price 60`). That priced figure decides, and the chips stand beside it.
- **Read once, when all 25 rounds are in.** Until then only the number of finished rounds is looked at.

**What is read:** each form less `today`, by session, at each kind, over the exam's three kinds and over all five (plain means), ± one error.

**"Would pass the exam's rule"** means both: over `formula`, `amateur` and `learned` it is ahead of `today` by 2.5 errors, and at none of the three does the difference less two errors reach -2 or below. With six forms and one reading this is a screen, no test: the best of five looks better than it is.

**The best form,** for step 2, is the one that passes with the largest lead over all five kinds. If none passes, the one with the largest lead over all five among those that are clearly ahead there.

## Step 2: where and why it loses at `amateur`

1. The moves of step 1 (`--moves`), each form less `today` at `amateur`: by street, kind of move and hands seen so far.
2. A look of its own with a diary (what each council believed about its moves, asked anew on more deals), on cards 1,320,441, that chooses nothing. If the diary can't tell the kinds of model apart, the same moves are asked of one kind at a time.
3. **At most one simple repair,** as an engine word that is off unless asked for, with a test. Its rule, its size and what would make it fail are written here before its first counted hand. Then it plays beside `today` and the best form of step 1 on fresh cards (1,320,432 to 436) and fresh players (sessions 80,000 and up of the same seeds).

A learned judge is another worker's.

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| 60 card groups and an hour instead of the full size | The sizes may differ on the real file; the order of the forms less so | Anything that is to be bought is tried on the real file |
| No strong players, no strikes | A braver form may cost more against somebody who fakes | Prices are another page's; nothing here says that a form is safe |
| No thinking after the flop | The thinking bot changes some of the same moves | The exam of the whole bot |
| The four kinds of model include the players' relatives at three kinds | Flatters every council there | Meant so: it is what the exam seats |

## Time

The practice block (cards 1,320,471, sessions from 90,000, never counted) took 14 minutes for 8 sessions at all five kinds, half a minute of each kind for loading the file. **So step 1 takes about 5.7 hours** on 4 cores.

**Said beforehand: at `amateur` 200 sessions are few.** From earlier pages a session's difference there jumps by about 30 bb/100, so the error will be near 2, and only a form that is truly 2 or more ahead can be shown to be above -2 with two errors counted in. So beside the rule's yes or no I also say whether a form is clearly behind (2 errors), because "not shown to be safe" isn't "worse".

The lab file: 27.7 million rounds of 128 hands in 3,600 seconds, 3.7 GB.
