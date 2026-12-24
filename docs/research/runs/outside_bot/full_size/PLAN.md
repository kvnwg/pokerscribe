# Our two full-size files against the outside bot: one small paid run

**Status: done on 24 December 2026, $1.09. [The result](RESULTS.md): both our files are behind.** A first start stopped before a hand was
played ($0.16, `LAUNCH.md`). This is part 1 of [the plan](../PLAN_FULL_SIZE.md). Cap $5. Everything below was written before the run.

**The question.** Is our best plain file ahead of, level with or behind a strong six-player bot that somebody else
made?

**What runs.** One 64-core Spot machine (`c4a-highcpu-64`). It deletes itself at the end.

| | |
| --- | --- |
| Ours | R4 (4,096M rounds) and R+ (1,024M rounds), 200 card groups, search off |
| Theirs | Poker Sharingan's file B, 28.3 GB, search off. Its versions are in [the README](../README.md) |
| Matches | One of ours among five of theirs, and one of theirs among five of ours. 1,000,000 deals each, every deal played from all six seats |
| Again | The same two on fresh deals. So 4 matches a file, 8 in all |
| Seeds | 1,316,913 and 1,316,914, then 1,316,915 and 1,316,916. Both our files play the same deals |
| Order | R4's four matches first, then R+'s. If the cap comes early, R4 is whole |

## How it is read, written before the run

Every figure is from our side, in bb/100. Where theirs sits alone, ours is minus what it wins.

- **The plain score decides**: real results with all-in luck removed. The luck-corrected score (AIVAT) stands
  beside it and decides nothing, because it was never validated for this bot.
- **Both seatings are always shown**, in both tests.

| Word | When |
| --- | --- |
| **Ahead** | In both tests: both seatings are above 0, and their average is at least 2.5 standard errors above 0 |
| **Behind** | The same, below 0 |
| **Level** | Neither, and the 95% range of all four matches together lies between -1 and +1 |
| **Unclear** | Anything else. No word is given before all four matches are whole |

- With the expected error (± 0.31 a match), "ahead" needs about +0.55 in each test. "Level" doesn't mean equal.
  It means less than 1 apart, and the range is printed.
- If more than 1 in 100,000 of the outside bot's answers can't be used, the file isn't read.
- **Where we lose to them** is printed too, by position and by the street of a player's last decision. It costs
  nothing. No word belongs to it, nor to R4 against R+ on the same deals.
- **It is a reading, not a gate.** Nothing is adopted or refused on it.

## The outside program is locked up

The rented machine holds a key to our private store. Any program on it could ask for that key at one address.

- **Fixed versions.** Our own tools download the source, its packages and the weights. Another checksum stops the job.
- **Locked up, also while it is built.** It runs as a user without rights. Its network holds nothing but
  its own loopback. It sees the system's programs and its own folders, and none of our files or processes.
- **Checked from the inside, as that user, before anything of theirs runs.** The metadata address, the
  store, the internet and the machine's own services must be out of reach, and our files unreadable. If one isn't,
  the job stops there and every later start refuses. Tests take away one wall at a time and see the check fail.
- None of its code is in our repository.

## Time and cost

| | Expected | High |
| --- | --- | --- |
| Start the machine, build, download, check | 15 to 30 minutes | 40 minutes |
| Try out how many servers side by side | 2 minutes | 4 minutes |
| Play: 59 core-hours, from the speed on 4 cores | 1 hour | 1 hour 50 minutes |
| **Cost at about $1.50 an hour** | **about $2.30** | **$4** |

- **The one guess is the speed on 64 cores.** The outside bot's server has only 4 threads for its connections, so
  one server may not be enough. The job tries 1, 4, 8 and 16 servers side by side in the slower seating (five of
  theirs), keeps the fastest, times the other seating too, and prints how long each file will take and whether it
  fits the cap.
- **A Spot stop costs little.** Each match is saved in 40 parts of 1 to 3 minutes. A new machine plays only what
  is missing, after downloading the outside bot again.

## Trade-offs, and what it can't show

- File B, not its author's biggest file: perhaps 0.7 bb/100 weaker, by its author's numbers.
- 100 big blinds, equal stacks, no antes, no rake, no search. Nothing else is covered.
- It is built by the same recipe as ours and doesn't adapt. So it says nothing about strong people, or about how
  easy we are to exploit.
- **Free check (safeguard 2).** Nothing is trained or certified here. The lab-size matches in the README are the
  small version.

## The dry run

The whole job ran from nothing on 4 cores, for $0: the real outside bot with its 28.3 GB file, and two small lab
files in place of ours. 8 matches of 4,000 deals. It ended with [the reader's print](dry_run/reading.txt), which
says nothing about our real files.

- **The lock held.** Nothing it must not reach was reached, read or written, before the build and again before
  the start. The outside bot answered after 2 minutes 19 seconds.
- **A stop and a new machine lose nothing.** Stopped after 6 of 32 parts, then started with only the saved files, it
  played the other 26. The final print has the same figures as an earlier run that was never stopped.
- **The two programs agree.** 898,352 decisions of the outside bot: no refused question, no bad answer, no illegal
  move.
- **Speed on 4 cores:** about 100 deals a second with five of theirs, about 340 with one. That is 58 core-hours
  for the real run, close to the 59 above.
- **What it changed.** A cut connection restarted the 28 GB download from zero, so it now comes in 1 GiB pieces.
  The speed test plays one round first that doesn't count, and measures both seatings.

**Again on a bare machine (24 Dec 2026, $0), after the first start stopped for want of `rustc`.** The whole job ran in
an empty Debian 12 with only what the rented machine has: a C compiler, curl, Python 3.11, and Rust in
`/opt/pscloud/rust`, not on the PATH. It started as the machine's service does, with the real six arrangements (up to
16 servers with 8 threads each), and ended with the reader's print. Nothing else was missing. A stop there ended
cleanly. Network ports are enough for 64 cores: about 13,000 of 28,000 at 25 times this speed.

**Not tested here:** the rented machine itself (ARM, 64 cores), our full-size files, and the lock against a real
cloud metadata address. The job checks the lock again there before it runs anything of theirs, and measures the speed
before it plays.
