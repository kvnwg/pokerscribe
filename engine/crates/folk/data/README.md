# The folk's files

`folk-tuning.bin` (564 kB) and `folk-sealed.bin` (566 kB), one for each range of people. In each:

- the numbers of one small network, the same for everybody;
- the bet sizes people used, all together;
- a few smooth bell curves over the styles, from which new people are drawn. Tuning has two, the smaller with
  513 people behind it. Sealed has three, the smallest with 177. Fewer than 100 people behind a curve isn't allowed;
- one straight line that says how likely a style is to be solid.

No hands, no names, no player numbers, and no row that stands for one person.

**Source and licence.** "A Dataset of Poker Hand Histories" by Juho Kim (University of Toronto),
2024, [doi.org/10.5281/zenodo.13997158](https://doi.org/10.5281/zenodo.13997158), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The file is `poker-hand-histories.zip`
(1,878,471,961 bytes, md5 `0918a30f97bda0129897b7e0f1ec895a`). We used its HandHQ part, real tables of
July 2009: the five folders `IPN-2009-07-01_2009-07-23_<stake>_OBFU`.

**What we changed.** These files are not the dataset. We fitted a model to some of its hands and kept only
the model and a smooth distribution of styles. The dataset's author had no part in this and doesn't
endorse it.

**Which files and people.** Every file of the five folders except the ones the exam's three ranges used
(`engine/crates/exam/data/README.md`), and nobody those ranges learned from. People are dealt out by a hash
of their name: two in five tuning, two in five sealed, one in five in no fit at all (they are the test).
Files are shared, people never are.

**Rule, as for the exam: an agent's own models never learn from the IPN folders.**
