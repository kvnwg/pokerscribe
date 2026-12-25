# The outside bot's file B, made small

25 December 2026, $0. **B now takes 4.2 GB instead of 28.3, and not one answer changed.** All 2,375,883,342 stored entries are the same, and the small file holds nothing more. It plays every hand the same.
**The council on B is 6 times faster on this machine, and 15 times with 6 GB of free memory, as on a small laptop.**

- **Same name in our programs:** `plcp:FILE?tables=DIR`. The reader sees from the first bytes which kind of file it is. The bot's own file still works.
- **Nothing is adopted here, and nothing of B is in this repository.** The programs are ours. The tests use a small file that we make up.

## Is it exactly the same?

| Proof | What was compared | Compared | Different |
| --- | --- | --- | --- |
| **Every entry** | All entries of the old file asked in the new one: number of moves and every chance | 2,375,883,342 | **0** |
| Nothing more | Everything the new file holds, looked up in the old one | 44,898,297 betting lines | **0** |
| Against the bot's server, its own menu | 15,000 random hands | 238,132 decisions | **0** |
| The same, any bet | 40,000 random hands | 573,546 decisions | **0** |
| Four real matches where the server plays | The reader answers beside it, from the small file | 1,320,136 decisions | **0** |
| Sessions at the exam's three weak tables | Old file against new, 2,000 each | 6,000 sessions | **0** |
| Council sessions: the same three, and strong strangers | Old against new, 60 each | 240 sessions | **0** |
| Attackers | fcpa6 1,000 deals, wide-T 100, deal by deal | 1,100 deals | **0** |

- "The same" against the server means every chance to the last digit it sends, and the same move.
- **Entries that no line explains: 0.** The rest table exists in the format and is tested, but B doesn't need it.
- **One curiosity.** Two entries belong to two betting lines each by pure chance: their 64-bit keys came out equal. The old file gives an answer there, so the new one gives the same.
- **The attackers' sums** are compared on one thread. With four threads the last digit of a sum moves from run to run, with either file, because the threads add in any order.
- **Not repeated:** the 36,000 sessions of `AS_BASE.md`, part 1. They lie on seeds of the exam's judging range. The sessions above use 1,316,672, a tuning seed this file has already played.

Files: `small/proof/`. The programs: `small/prove.sh`, `small/same.py`, `outside-small check`.

## Why it gets so small

**The old file keeps a number of 8 bytes for every entry, just to find it.** That is 19 of its 28 GB. The number is a mix of the betting line (who bet what so far) and the card group.
We can walk through the bot's own game and list every betting line there is. So we store each line once, and not once per card group.

| Part | Size |
| --- | --- |
| The chances. The last one of each entry is left out, because they always add up to 255 | 3.17 GB |
| Which card groups a line has | 0.54 GB |
| The list of the 44.9 million lines, with a small directory in front | 0.52 GB |
| **Together** | **4.22 GB** |

An average line has 53 of its 200 card groups filled. The layout, byte by byte, is at the top of `engine/crates/outside/src/plcp/small.rs`.

## How fast is it?

One free machine (4 cores, 16 GB), nothing else running. "6 GB free": another program held the rest of the memory.

**Whole programs**, in seconds, 4 threads:

| | Original, 16 GB | **Small, 16 GB** | Original, 6 GB free | **Small, 6 GB free** |
| --- | --- | --- | --- | --- |
| **The council, 8 sessions of 300 hands**, nothing read before | 129 | **20** | 276 | **18** |
| The same again, right after | 85 | **14** | 237 | **15** |
| wide-T, 40 deals, nothing read before | 56 | **6.7** | 67 | **6.9** |
| The same again | 8.7 | **6.7** | 57 | **6.8** |
| B alone, 2,000 sessions, nothing read before | 15.3 | **3.0** | 15.2 | **2.7** |
| The same again | 1.3 | 1.0 | 1.1 | 0.8 |

- **The small file fits into the memory, the original doesn't.** That is the whole gain. After the first run the disk no longer matters, and the small laptop is as fast as the big machine.
- **On a machine with more than 30 GB of memory** the gain should be small, because there both files lie in memory. Not measured.

**One question: all 1,326 hands at a new situation**, in microseconds, one thread, mean of 300 situations:

| | Before the flop | Flop | Turn | River |
| --- | --- | --- | --- | --- |
| In memory, original | 70 | 168 | 272 | 277 |
| **In memory, small** | **9** | **76** | **104** | **79** |
| From disk, original | 8,400 | 22,500 | 31,900 | 33,200 |
| **From disk, small** | **4** | **89** | **462** | **967** |
| From disk, 6 GB free, original | 9,100 | 19,900 | 27,700 | 29,500 |
| **From disk, 6 GB free, small** | **6** | **106** | **571** | **861** |

- "From disk" starts with nothing in memory. The small file has to fetch only a few places, and neighbours in a hand lie close together. The rows of `READER.md` "partly from disk" had much in memory already.
- The original reads slower here in memory than in `READER.md` on the turn and river (272 and 277 against 164 and 170). Such figures move between runs; I didn't look for the cause.

Files: `small/speed/`. The program: `small/speed.sh`.

## The converter

```bash
cd engine && cargo build --release -p outside
outside-small make  B-local-2e10.plcp        B-small.plcp data/buckets-200 4     # from a file
outside-small make "|any command that prints it"  B-small.plcp data/buckets-200 4     # from a stream: the command runs twice
outside-small check B-local-2e10.plcp        B-small.plcp 4                      # every entry, one by one
```

| | Measured on a free machine (4 cores, 15 GB), other work beside it |
| --- | --- |
| Time | 34 minutes. The full check: 39 minutes |
| Most memory | **9.4 GB**, 9.5 the second time. The check: 7.3 GB |
| Disk | Only the new file, 4.2 GB. Nothing else is written |
| The result | sha256 `5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03`, 4,221,849,608 bytes |

**It always gives the same file.** Made a second time, with 3 threads instead of 4, and straight from the download with the one command `small/get.sh`: **byte for byte the same**. That took 48 minutes for everything,
9.5 GB of memory, and no disk but the result. The file was downloaded twice, once for each pass. The download page asked three times to slow down (error 429); the command waited and went on.

It works in two passes. The first keeps a short mark for every key and walks through the bot's game to guess the lines. The second places every entry exactly: a guess with no real entry falls out (1,047,315 did), and an entry without a line would go to the rest table.

## On a Mac

**An Apple Silicon Mac with 8 GB of memory can use the small file, but it can't make it.** Making it takes 9.5 GB of memory. The Mac would have to put much of that on its disk, which has no room for it. So another machine makes it, and the Mac only downloads the result.

| Way | Memory | Free disk | Time | |
| --- | --- | --- | --- | --- |
| **1. Another machine makes it, the Mac downloads it** | Little | **6 GB**: 4.2 for the file, 0.3 for the card groups, the rest to spare | 6 minutes at 100 Mbit/s | **Take this one** |
| 2. The Mac makes it from the download | 11 GB free | 5 GB | 48 minutes here; it downloads 28.3 GB twice, so 75 minutes more at 100 Mbit/s | Only with 16 GB of memory or more |

**What to free up:** with 3 to 5 GB free today, about 1 to 3 GB more. Removing `engine/target` (`cargo clean` in `engine/`) may be enough; it is built again when needed.

**Step 1, on a rented machine that runs anyway** (nothing is rented for this). It needs 11 GB of free memory, 5 GB of disk and about 50 minutes, measured here on 4 cores. More cores help only a part of it. It puts five things into one folder: the small file, the card groups, `LICENSE`, `NOTICE` and `CHANGED.txt`, which says what was changed.

```bash
bash docs/research/runs/outside_bot/small/get.sh /data/b-small && gcloud storage cp -r /data/b-small gs://BUCKET/outside/
```

**Step 2, on the Mac.** `BUCKET` is the project's own bucket. Not run anywhere yet:

```bash
mkdir -p ~/outside && gcloud storage cp -r gs://BUCKET/outside/b-small ~/outside/ && echo "5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03  $HOME/outside/b-small/B-small.plcp" | shasum -a 256 -c
```

- **The check:** the line must end in `OK`. Then every byte is the file that passed the proofs above. If the download breaks off, the same command starts it again.
- **What it costs:** the bucket about $0.10 a month. The download at most about $0.55 (Google's price for data that leaves its cloud, from memory).
- **Its name on the Mac:** `plcp:$HOME/outside/b-small/B-small.plcp?tables=$HOME/outside/b-small/buckets-200`.
- **How fast:** the columns "6 GB free" in the first speed table are the nearest to such a Mac. It wasn't tried on a Mac. Its disk is probably faster than this machine's.

**Way 2 is one command too:** `bash docs/research/runs/outside_bot/small/get.sh ~/outside/b-small`. It streams the download, so the 28.3 GB never lie on the disk, and it checks the result by itself.

## Whose work it is, and what they publish

The strategy is the work of Marko Kraemer's project Poker Sharingan, under the Apache License 2.0. It allows changed copies, if the licence and the notice go along and the changes are named. `get.sh` puts all three beside the file.

| What they publish | Size | Trained for |
| --- | --- | --- |
| **B, the one we use** | 28.3 GB | 20 billion rounds |
| SHARINGAN-1 | 124.7 GB | 20 billion |
| C, an earlier stage of SHARINGAN-2 | 141.7 GB | 47.7 billion |
| A | 186.9 GB | 20 billion |
| **SHARINGAN-2, their strongest** | 169.9 GB | 183 billion |
| The card groups, the same for all | 0.28 GB | |

- **Only finished strategies. No state of a training**, so nobody can train them further from what is published. Their trainer can go on only from a file with its regrets, and they publish none.
- **SHARINGAN-2** is the subject of `BIGGEST.md`: a plan, nothing bought.
