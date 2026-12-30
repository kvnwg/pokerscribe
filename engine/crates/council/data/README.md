# The models' files

| File | What it holds |
| --- | --- |
| `types-small.bin`, `types-big.bin` | 8 types of player each (small and bigger stakes): how often such a player folds, checks, calls and raises, by kind of spot and kind of hand, and 64 usual sizes for each kind of bet |
| `doubles.bin` | One small network that copies single players, six style numbers for each player, and the bet sizes |
| `people.bin` | One small network for single people, the bet sizes they used, and a smooth distribution of styles, from which new people are drawn. In the folk's format (`engine/crates/folk/data/README.md`): no row stands for one person |
| `answers.bin` | The first guess of the learner for the answers (`src/answers.rs`): the usual 69 numbers of a player, and how unlike two crowds and two players of one crowd are. Made from made-up players only (our own four makers, the folk's open people, invented ones; never `gut`, never the exam's kinds) by `docs/research/runs/council/answers/answers.py` |

The first three are the audit's own files, byte for byte (`docs/research/runs/audit_2026_12_23/programs/pops`:
`small-even.bin`, `big-even.bin`, `doubles-big-even2.bin`).

**No hands, no names, no player numbers.** The doubles' style numbers are averages of how somebody
played, and nobody can be found from them. What people did is an observation, never a label of good play.

**Source and licence.** "A Dataset of Poker Hand Histories" (PHH), Juho Kim, University of Toronto,
tag v3, HandHQ part: real tables of July 2009. The audit took it from the project's own repository,
under the MIT License. These files are not the dataset: they hold only what was learned from some of
its hands. Its author had no part in this and doesn't endorse it.

**Never the IPN folders.** Those hands made the exam's people (`engine/crates/exam/data/README.md`, which
also says why none of them is in here). A new fit must keep away from them too.

**`people.bin`** (letter P, 25 December 2026) keeps away from them: it was learned from the five other sites of the same HandHQ hands, ABS, FTP, ONG, PS and PTY, 100NLH to 1000NLH, from
`poker-hand-histories.zip` of [doi.org/10.5281/zenodo.13997158](https://doi.org/10.5281/zenodo.13997158) (Juho Kim, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
md5 `0918a30f97bda0129897b7e0f1ec895a`). We fitted a model to some of its hands and kept only the model and a smooth distribution of styles. How to make it again: `docs/research/runs/council/people/own/README.md`.

The invented players and the amateurs need no file. Their numbers are drawn from ranges in
`src/invented.rs` and `src/amateur.rs`, not from those of any bot in our tables.
