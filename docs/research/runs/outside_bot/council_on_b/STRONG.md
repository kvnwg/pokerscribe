# Does the safer council on the outside bot's file lose anything to strong players who aren't its copies?

24 December 2026, $0, one free machine. **It holds: nothing lost that we can see.** The rule below was pushed before the first hand and read once, when all was played.

| 1,200 sessions of 300 hands among five of our lab file | bb/100 |
| --- | --- |
| Plain B | +6.25 |
| **The safer council on B, minus plain B** | **+0.28 ± 0.28** |
| Minus two errors (asked for: above -1) | **-0.28** |

- No illegal move. The spread of a session was 10.
- **The council does leave B's play at this table.** Only 358 of the 1,200 sessions were exactly the same, so in 7 of 10 something changed. It is ahead in 412 and behind in 430.
  So its gate does take our file's players for weak ones now and then, or something near it. It just doesn't cost anything here: a loss of more than about 0.3 bb/100 is unlikely.
- It is no gain either: +0.28 is one error.

## The plan, as written before

The council plays another move than the file's when it takes everybody still in for a weak player. On the outside bot's file B that could go wrong: our own files
play another tree, so the council could take a strong stranger for a weak one. Tonight's exam seats this version, and nobody has measured this yet.

- **Two arms on the same cards**, one seat of six, among five of our lab file (452.8 million rounds, 10 card groups), sessions of 300 hands:
  plain B, and the council on B with the exam's options, `kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5`.
- **1,200 sessions** on seed 1,316,684, stream 1 (tuning). 3,000 were asked for, or as many as fit in 75 minutes. 132 trial sessions on 1,316,682 took 3.5 to 8.4 seconds each: the
  machine waits for the disk, because B's file is larger than its memory. At the best setting 1,200 fit.
- **The rule, read once at the end:** it holds if the council minus plain B, minus two errors, is above -1 bb/100 (bar 3 of the council's own plan). An illegal move stops
  the reading.
- **What to expect:** the 132 trial sessions had a spread of 9 bb/100, and in 36 of them nothing at all changed. That gives an error of about 0.3. If the exam's small run is
  nearer with 14, it is 0.4. If the council truly loses nothing, it then holds 96 or 69 times in 100. If it loses 0.2, 83 or 50.
- **What it can't show:** our lab file is one stranger, and far weaker than R4. The program doesn't tell how often the council left B's move.

`strong.sh` plays it, `strong_read.py` reads it, `strong.jsonl` are the raw lines.
