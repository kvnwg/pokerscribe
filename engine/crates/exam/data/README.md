# The learned players' files

`people-tuning.bin`, `people-judging.bin` and `people-sealed.bin`: 12 types of player each, one
table of chances a type (call and raise, by situation and kind of hand), and the bet sizes people
used. No hands, no names, no player numbers.

**Source and licence.** "A Dataset of Poker Hand Histories" by Juho Kim (University of Toronto),
2024, [doi.org/10.5281/zenodo.13997158](https://doi.org/10.5281/zenodo.13997158), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The file is `poker-hand-histories.zip`
(1,878,471,961 bytes, md5 `0918a30f97bda0129897b7e0f1ec895a`); we used its HandHQ part, real
tables of July 2009.

**What we changed.** These three files are not the dataset. We read some of its hands, sorted the
people into 12 types, and kept only each type's pooled chances and bet sizes. The dataset's author
had no part in this and doesn't endorse it.

**Which files.** All from one site, folders `IPN-2009-07-01_2009-07-23_<stake>_OBFU`, by name:

| Range | People | 100NLH | 200NLH | 400NLH | 1000NLH |
| --- | --- | --- | --- | --- | --- |
| tuning | part 1 of 3 | 0 to 119 | 0 to 99 | 0 to 59 | 0 to 39 |
| judging | part 2 of 3 | 120 to 239 | 100 to 199 | 60 to 119 | 40 to 79 |
| sealed | part 3 of 3 | 240 to 359 | 200 to 299 | 120 to 179 | 80 to 119 |

No file is in two ranges. No person is either: people are shared out by name, and in each range
only its own third counts.

**Why this site.** The players in an agent's own models must never come from the same files. The
models of the audit's council (`programs/pops`, its "even" files) were learned from 400 files of
the same dataset, and nobody wrote down which. But its learner only counts players with 50 to 250
big blinds, and this is the one site that records no stacks: all of its players read as "unknown"
and none passes. So whatever those 400 files were, no player of this site is in those models. (That
filter is the program's default. The commands weren't kept, but the one log that was fits it: 78.5%
of the seats counted, which is what sites with stacks give, 76 to 84% at most stakes. With this
site's hands in the pile it would be lower.)
**Rule from now on: an agent's own models never learn from the IPN folders.**

**What it costs.** Short stacks can't be left out, so a few of these players push all in with
little money and look wilder than they are. README.md, "The learned players", has the check.

**Making them again** (for one range about 1 minute to read its 320 files, 1 or 2 to fit):

```bash
python -I tools/exam_hands.py poker-hand-histories.zip tuning.txt 1/3 IPN-2009-07-01_2009-07-23_100NLH_OBFU:0:120 IPN-2009-07-01_2009-07-23_200NLH_OBFU:0:100 IPN-2009-07-01_2009-07-23_400NLH_OBFU:0:60 IPN-2009-07-01_2009-07-23_1000NLH_OBFU:0:40
```

```bash
cargo run --release -p exam -- learn --hands tuning.txt --stacks 50:10000 --out people-tuning.bin
```
