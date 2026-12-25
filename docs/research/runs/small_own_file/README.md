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
