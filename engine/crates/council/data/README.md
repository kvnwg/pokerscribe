# The models' files

| File | What it holds |
| --- | --- |
| `types-small.bin`, `types-big.bin` | 8 types of player each (small and bigger stakes): how often such a player folds, checks, calls and raises, by kind of spot and kind of hand, and 64 usual sizes for each kind of bet |
| `doubles.bin` | One small network that copies single players, six style numbers for each player, and the bet sizes |

They are the audit's own files, byte for byte (`docs/research/runs/audit_2026_12_23/programs/pops`:
`small-even.bin`, `big-even.bin`, `doubles-big-even2.bin`).

**No hands, no names, no player numbers.** The doubles' style numbers are averages of how somebody
played, and nobody can be found from them. What people did is an observation, never a label of good play.

**Source and licence.** "A Dataset of Poker Hand Histories" (PHH), Juho Kim, University of Toronto,
tag v3, HandHQ part: real tables of July 2009. The audit took it from the project's own repository,
under the MIT License. These files are not the dataset: they hold only what was learned from some of
its hands. Its author had no part in this and doesn't endorse it.

**Never the IPN folders.** Those hands made the exam's people (`engine/crates/exam/data/README.md`, which
also says why none of them is in here). A new fit must keep away from them too.

The invented players and the amateurs need no file. Their numbers are drawn from ranges in
`src/invented.rs` and `src/amateur.rs`, not from those of any bot in our tables.
