# THE CLIMB: the answer (30 December 2026, read once at 11:49 UTC, 11:49 UTC written)

The rule and the forms stand on [the page above](../README.md), written before the first hand. The real file, form B (`trim`), thirteen shares on free machines, whole rounds only, 1,800 evenings of 300 hands for the ways. $0. Nothing is adopted.

**Like you're five.** Our robot expects the other kids to hold on to their sweets when somebody dares them. They don't. We tried two small tricks to tell it so. Neither works. Then a fairy whispered to it how such kids *usually* answer a dare, and it won half as much again. So it is worth building a little helper who learns that.

| bb/100 more than B, priced | Mean of the exam's three | `formula` (408) | `amateur` (440) | `learned` (464) | `folk` (272) | `gut` (216) | The rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| B itself, over the plain file | +33.2 ± 1.1 | +48.1 ± 2.3 | +22.1 ± 1.9 | +29.3 ± 1.4 | +30.4 ± 2.5 | +71.1 ± 4.5 | |
| **Way 1,** corrections start at the folk's answers (`start=1`) | **-1.6 ± 0.8** | -0.6 ± 1.7 | -3.2 ± 1.5 | -1.0 ± 1.1 | +0.2 ± 1.9 | -0.2 ± 3.8 | **Doesn't go on** |
| **Way 2,** corrections may go twice as far (`pull=1:2`) | **+1.8 ± 0.9** | +4.4 ± 1.9 | +1.2 ± 1.7 | -0.1 ± 1.1 | -2.6 ± 2.0 | +4.4 ± 3.7 | **Doesn't go on:** 2.0 errors, 2.5 asked; and 1.3 errors behind at the folk, 1 allowed |
| Both together | +1.3 ± 0.9 | +3.4 ± 1.8 | +1.6 ± 1.6 | -1.2 ± 1.1 | +0.3 ± 2.1 | -0.8 ± 4.0 | Doesn't go on |
| | | (256) | (248) | (304) | | | |
| The five's own answers, told (the ceiling) | +44.8 ± 1.7 | +73.2 ± 3.4 | +41.2 ± 3.2 | +20.2 ± 1.8 | | | |
| **Way 3,** the five's answers in our types' words (`by=words`) | **+24.2 ± 1.6** | +38.8 ± 3.6 | +10.4 ± 2.7 | +23.3 ± 1.8 | | | **Worth building** (10 and 2.5 errors asked; 15 errors) |
| **Way 3,** only the crowd's usual answers (`by=mean`) | **+17.6 ± 1.6** | +26.7 ± 3.3 | +2.2 ± 2.9 | +23.8 ± 1.8 | | | **Worth building** (11 errors) |

Sessions in brackets. Chips say the same: way 1 +0.6 ± 1.1, way 2 +3.3 ± 1.2, both +1.7 ± 1.1, the ceiling +45.4 ± 2.1, words +23.4 ± 2.0, mean +18.7 ± 2.1. All figures: `reading.txt`; the reader `../climb.py`; the packs in `rows/`.

**What it says**

- **The corrections are a dead end.** Way 1 was the well-argued one, and it is, if anything, a small loss. Moving how often our models fold isn't the same as knowing *with what* and *at what price* these players fold.
- **A learner for the answers is worth building.** At best it brings B +24, which is nearly three quarters of all that B wins today. Those are ceilings: they know the exam's own crowds, and nothing that does may ever sit in the exam. A real learner gets a part of it.
- **Nearly three quarters of that needs nobody told apart** (17.6 of 24.2): the usual answers of the crowd are enough at `learned` and do most of it at `formula`. At `amateur` they bring nothing, there one has to see who is who. Of the whole ceiling the mean has 39 of 100 parts, not the half that would have made way 3 a small thing.
- **Our types' words are too coarse** for another 20.4 ± 1.5: at `formula` and `amateur` the five's own answers win 31 to 34 more than the same answers in our words. So a learner needs finer words than our types have.
- **The real file and the lab file agree:** the ceiling was +52 ± 4 for B on the lab file and is +44.8 ± 1.7 here.

**What next.** Way 3 is the same question as planning ahead asks: how will *these* players answer? A plan is only as good as the answers in it. So the learner belongs into the build's plan, not beside it (`../PLANNING_BUILD.md`).
