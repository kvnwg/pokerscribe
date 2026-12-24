# The same match with our full-size file (the plan)

Written on 23 December 2026 from the speeds measured in `README.md`.

**Status, 24 December 2026:** part 1 is played, for $1.09: our two files are behind (`full_size/RESULTS.md`). So part 2 isn't bought, by the
condition below.

**In short.** Part 1 plays our two full-size files against the outside bot's smallest file: about $2.30 on a rented machine.
Part 2 buys a bigger opponent, and only makes sense if part 1 is level or better.

## Part 1: our full-size files against the file we already have

| | |
| --- | --- |
| Ours | The base file (R4, 4,096M), and R+ on the same deals. 5.9 GB each, with 200 card groups. Search off |
| Theirs | File B, 28.3 GB, as in `README.md`. Search off |
| Why rented | Our files are in a private store, and no key to it leaves the owner's computer. So a free container can't get them |
| Machine | `c4a-highcpu-64`, Spot: 64 cores, 128 GB of memory (all three files need 40 GB), about $1.50 an hour with its disk |
| Matches | One of ours among five of theirs, and one of theirs among five of ours. 1,000,000 deals each, for each of our files |
| Repeat | Once on fresh deals, as every comparison |
| Error | About ± 0.31 bb/100 in each seating (± 0.23 luck-corrected) |
| Work | 59 core-hours for everything, from the speed measured here on 4 cores |
| Time | About 1 hour of play if 64 cores do 16 times what 4 did, and half an hour to build, download and check |
| Cost | **About $2.30. High case $4** (2.6 hours). **Proposed cap: $5** |

**What it tells us.** Whether our best plain file is ahead of, level with or behind a strong plain file made elsewhere, to
within about 0.6 bb/100. It also says how much of the lab file's gap was only its one hour of training.

**Before a launch.** The run's script is new, so a dry run is mandatory. It must also settle the one speed that is a guess:
nobody has run the two programs on 64 cores. If one server doesn't keep 64 cores busy, several run side by side, each with its own
share of the deals (`--first-deal`).

### Does the outside program work on the rented machine's processor (ARM)? Yes, and nothing has to change

- **Its source has nothing that only works on x86**: no processor instructions written by hand, no assembly, no parts switched by
  processor type. It asks the system for two things directly (`mmap` and `madvise`), and these are the same on ARM Linux.
- **Build flags:** `-C target-cpu=native`, the author's own advice, works on both.
- **Tried here, free.** Its server, built for ARM (`aarch64`, tuned for `neoverse-v2`, that machine's processor) without
  touching a line, ran in an emulator (qemu) with the real 28.3 GB file. It got the same questions as the normal build:

| Match, seed 1,316,912 | Decisions | ARM against x86 |
| --- | --- | --- |
| Two of theirs among four test bots, 10,200 hands | 24,480 | The same result to the last digit |
| Our lab file among five of theirs, 3,600 hands | 29,204 | The same result to the last digit |

  Search was off, as in this plan. With search on it was not tried on ARM. An emulator shows the answers, not the speed.

## Part 2: against its biggest file (rented, only if part 1 is level or better)

Theirs is then SHARINGAN-2: 169.9 GB, nine times the training rounds of file B, on a bigger tree. Its author has it about 0.5
bb/100 ahead of SHARINGAN-1, which is 0.16 ahead of file B. So it is a harder opponent, but not by much.

| | |
| --- | --- |
| Machine | `c4a-highmem-64`, Spot: 64 cores, 512 GB of memory, a 320 GB disk. $2.34 an hour with its disk, as in earlier runs |
| Set-up | Build both programs, download 170 GB, check it, read it into memory: about 1 hour (a guess from the download here) |
| Matches | Both seatings, 1,000,000 deals each, and the repeat: about half an hour if 64 cores do 16 times what 4 did |
| Cost | About $4. High case $6. **Proposed cap: $8** |
| Not checked | The speed on 64 cores (part 1 shows it), and this bigger file itself |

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
