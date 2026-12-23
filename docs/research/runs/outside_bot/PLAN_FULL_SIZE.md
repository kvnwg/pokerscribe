# The same match with our full-size file (a plan, nothing is launched)

Written on 23 December 2026 from the speeds measured in `README.md`. The manager session decides.

**In short: do the first one free.** The outside bot's smallest file runs on a free container, and so does ours.
Renting a machine buys one thing only: its biggest file as the opponent.

## Part 1: our full-size file against the file we already have ($0)

| | |
| --- | --- |
| Ours | The base file (R4, 4,096M), and R+ on the same deals. 5.9 GB each, with 200 card groups. Search off |
| Theirs | File B, 28.3 GB, as in `README.md`. Search off |
| Matches | One of ours among five of theirs, and one of theirs among five of ours. 1,000,000 deals each |
| Time | 3.1 and 0.6 hours for one of our files, on 4 cores |
| Error | About ± 0.31 bb/100 in each seating (± 0.23 luck-corrected) |
| Repeat | Once on fresh deals, as every comparison: about 15 hours for both files and the repeat |
| **What's missing** | **Our files aren't on a free container.** They have to be copied to one from where they are kept |

**What it tells us.** Whether our best plain file is ahead of, level with or behind a strong plain file made elsewhere, to
within about 0.6 bb/100. It also says how much of the lab file's gap was only its one hour of training.

## Part 2: against its biggest file (rented, only if part 1 is level or better)

Theirs is then SHARINGAN-2: 169.9 GB, trained nine times longer than file B and on a bigger tree. Its author has it about 0.5
bb/100 ahead of SHARINGAN-1, which is 0.16 ahead of file B. So it is a harder opponent, but not by much.

| | |
| --- | --- |
| Machine | `c4a-highmem-64`, Spot: 64 cores, 512 GB of memory, a 320 GB disk. $2.34 an hour with its disk, as in earlier runs |
| Set-up | Build both programs, download 170 GB, check it, read it into memory: about 1 hour (a guess from the download here) |
| Matches | Both seatings, 1,000,000 deals each, and the repeat: about half an hour if 64 cores do 16 times what 4 did |
| Cost | About $4. High case $6. **Proposed cap: $8** |
| Not checked | Its program was never run on this kind of processor (ARM), and nobody measured our two programs on 64 cores. A free dry run has to settle the first before any launch |

## Search on

Not in either part. The outside bot's search takes about a quarter of a second to a second a decision on 16 to 32 cores (its author's
figure), and only a match of some 180,000 hands showed its gain (8.7 ± 1.4). With our search on too, a useful reading
costs tens of dollars. Plain files first.

## What neither part can show

- How we do against strong people, or against a bot of another kind. This one is built by the same recipe as ours.
- How easy we are to exploit. The outside bot doesn't adapt. LBR6 and the attackers measure that.
- A gate. If it should count in one, its size and pass mark are written down first.

## Trade-offs

- File B instead of the biggest file: costs the reading perhaps 0.7 bb/100 of opponent strength (its author's numbers).
- The luck-corrected score stands beside the plain one and decides nothing: it was never validated for this bot.
- 100 big blinds, equal stacks, no antes, no rake. Nothing else is covered.
