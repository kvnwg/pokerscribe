# Our own strategy files in a small form ($0)

**The plan, written on 25 December 2026, before the first small file.** Not one answer may change, and nothing is adopted here.

**Why.** Our bigger bot's file (`../big_tree/`) has 16.5 GB. That is too big for a laptop with 8 GB of memory. The outside bot's file became 6.7 times smaller without a change (`../outside_bot/SMALL.md`). Now ours.

## Where the room goes

A first count on lab files with 10 card groups. A row is one situation: a decision with one card group.

| | 1.5 rounds a situation | 15 rounds | Limps from every seat |
| --- | --- | --- | --- |
| Rows never reached in training | 82.9% | 77.0% | 86.6% |
| Rows that always play one move | 4.0% | 5.8% | 8.4% |
| Mixed rows | 13.1% | 17.1% | 5.1% |
| The file now | 321 MB | 321 MB | 933 MB |

Every row takes the same room today, also a row full of zeros.

## The form

By decision, in the file's own order:

1. **Which card groups were reached.** Nothing if it is none or all, else a short list or a bit for each group, whichever is shorter.
2. **For each reached one, a bit for every move: is it ever played?** A row with one move needs nothing more.
3. **For each mixed row, its numbers that aren't 0, the last one left out.** A row adds up to 65,535, so the last one is known. Nothing is rounded.

An index of 3.5 bytes a decision says where each decision lies. One question touches one place in the index and one in the records. A decision's records are at most a few kilobytes.

**Looked at and left out: shorter codes for the numbers.** They spread evenly up to 65,535 (13 bits on average, plus the length). On all three files that came out 6 to 8% larger than 16 bits each.

**Not measured: packing whole blocks.** Every question would have to unpack one, and what is left after steps 1 to 3 is mostly such numbers.

## What must hold

- **The same name:** every program opens the small file under the old name. The first bytes say which kind it is. Old files work as before.
- **The programs:** `blueprint small look IN`, `blueprint small make IN OUT`, `blueprint small check IN OUT`.
- **The rule: no difference is allowed anywhere.** One different number, move or digit, and the form isn't used.

| Proof | What |
| --- | --- |
| Every number | Each number of the old file, asked in the new one by the same code the bots use. And nothing more in the new one |
| The old file again | The new file, written out in the old form, has the old file's own checksum |
| Sessions | The council, and strong files against each other, old file against new, to the last digit |
| Attackers | BR6 and wide-T on a small run, deal by deal. `CLAUDE.md` asks for both when a strategy is stored another way. With every number the same they are the same by construction |
| Speed | Whole programs, old against new, with 16 GB and with 6 GB free |

- **Seeds:** tuning seeds only. No sealed people, no held-out tables.
- **What free machines can't show:** the size and the times of the 16.5 GB file itself. It is on no free machine. `look` tells its size without writing anything.

## Added before the first small file was made (25 December 2026, 09:00 UTC)

The plan above stays as it is. The job got wider, so these come on top.

**What size I expect for `big-tree`: 0.8 to 1.8 GB, most likely about 1.3.** Today it is 16.5 GB, and 4 GB was the goal. An estimate, nothing measured on that file:

| What | Low | High | From where |
| --- | --- | --- | --- |
| Situations reached in training | 390 million (10%) | 620 million (16%) | The six pairs reached 9.7 to 10.8% of this tree with 60 groups (`../trainer_hands/pairs/reading.txt`), and each doubling of the training added about 1.4 points. Seen from there the full training is four doublings longer |
| Of them mixed | 45% | 70% | The lab file `K-3600`: 3.0% of the numbers are 65,535 and 4.8% something else |
| The numbers of the mixed rows | 0.44 GB | 1.17 GB | 1.25 to 1.35 stored numbers a row, 2 bytes each |
| Which moves are played | 0.11 GB | 0.18 GB | 2.3 bits a row |
| Which groups were reached | 0.13 GB | 0.30 GB | Up to 25 bytes a decision, for those reached at all |
| Index and shape | 0.08 GB | 0.08 GB | 4.3 bytes for each of the 19.3 million decisions |

It would pass 4 GB only if more than a third of all situations were reached and mixed. No file of ours was near that: R4 reached 13.3% of its tree.

**More to build:**

- **`blueprint small undo IN OUT`:** the old file again, byte for byte. The small file keeps the old header as it was, and the old checksum. `undo` works the checksum out anew and fails if it isn't the same.
- **Programs that need the whole old array** (packing, post-processing, responses, going on from a file) stop with an error that names `undo`. None may give a wrong answer.
- **A row that doesn't add up to 65,535** can't leave out its last number. `make` stops there and says where. It never rounds.
- **The play table** opens the small file with the council on top: memory and thinking time on 4 cores, and the owner's steps in `docs/PLAY_TABLE.md`.
- **The step on the rented machine:** `look`, `make`, `check` as three commands. **If the check finds one difference, nothing is uploaded.**

**Packing whole blocks** is measured after all, as a figure beside the form: how much a general packer still gets out of the finished small file. Our engine has no packer among its crates today.

**The lab files,** trained on this machine: the play table's small bot, and one file of the bigger tree (`six-mwi`) with 60 card groups by the pairs' own program, 40 minutes on 4 threads.
**Seeds:** 1,318,226 to 1,318,245 (`docs/research/seeds.json`, "small-own-file"): the training 1,318,226, council sessions 1,318,227, strong files 1,318,228, fcpa6 1,318,229, wide-T 1,318,230, speed 1,318,231. The rest is held.
