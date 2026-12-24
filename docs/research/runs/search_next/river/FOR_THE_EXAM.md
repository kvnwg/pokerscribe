# R4 with search on the river: what the exam needs to seat it

24 December 2026. $0, a free machine with 4 cores, lab files. **It takes its seat only if tonight's match says it passes** (`PLAN.md`; the answer will stand
here).

## The name

```
search6:{r4}&map=1&streets=river&iters=400/300/1000&min=32&multi=off&blind=0.2
```

- The options line for `settings.json`, `versions`, `r4-river`: **`streets=river&iters=400/300/1000&min=32&multi=off&blind=0.2`**
- **`blind=0.2` has to be let in.** The kit's list (`RIVER_OPTIONS` in `tools/exam/make_config.py`) doesn't know it yet: `"blind": r"0\.\d+"`. It is the
  repair of the card reading: without it search is far too sure of itself at weak tables (`../README.md`, check B).
- Leave `cache` alone. Its default holds 1,024 solves for all threads together, which 64 threads need, and river solves are small.
- **If the version for big pots wins tonight**, the line is
  `streets=river&iters=400/300/1000&min=32&blind=0.2&multi=average&miters=6976/33984/32768&mmin=4096&mkeys=bucket`, and the kit must let in `multi=average`, `miters`,
  `mmin` and `mkeys`. Never `mfocus=on`: attackers can't read it.
- It needs no leaf tables, and it doesn't ask for them.

## Speed and memory

Lab file, 300 hands a session, one agent for 4 threads:

| | Core seconds a session, the hands included | Own memory |
| --- | --- | --- |
| The plain file, one at the table | 0.85 | 1.9 GB |
| **`river`, one at the table** | **3.9** | 2.35 GB |
| `river` with big pots, one at the table | 4.1 | 2.4 GB |
| Five plain files at the table | 3.0 | 1.9 GB |
| **Five `river` at the table** | **15.0** | 2.4 GB |
| Five with big pots | 19.1 | 2.2 GB |

- So search costs **1 core second in 100 hands** for one seat, as the kit's plan has it. A solve works on real hands and not on card groups, so R4's will take as long.
- **The longest solve of 1,200 took 0.9 seconds** on one core. Half of them take under 0.12 seconds, 99 of 100 under 0.75. No clock is set, so play repeats exactly.
- Rivers of three: 60 solves, half under 0.26 seconds, the longest 0.39.

## The attackers can read it

They ask it what it does with every hand, and one solve answers for all of them. Tried with five of them at the table: no illegal move, nothing unsolved.

| Attacker | Core seconds a deal, plain file | `river` | `river` with big pots | Deals of a test | On 64 cores at the lab's speed |
| --- | --- | --- | --- | --- | --- |
| `fcpa6` | 0.012 | **0.26** | 0.27 | 100,000 | **7 minutes** |
| `wide-t` | 0.52 | **0.81** | 0.84 | 22,000 | **5 minutes** |

- So 12 minutes a test, 24 for both. The kit's plan has set aside 8.
- BR6 can't run on search. That stays so.
- Whether `fcpa6` and `wide-t` win more from it than from the plain file: measured on the lab file after the match. The first 400 deals say -14 ± 11 for `fcpa6`, so
  nothing alarming.

## How many sessions

The kit guessed that its results lie 52 bb/100 a session from R4's. **In the lab it is 23** among strangers, and 17 to 22 at the weak tables. It differs from the file on one street
only. So the planned 2,000 sessions a strong file give an error of 0.5 instead of 1.2, and the chances in the kit's plan get better. For the usual 0.22 it would take 11,000 sessions a file, 12 core hours each.

## What R4's own river has to repair

R4 has 200 card groups and longer training, so its river gives up less than a lab file's. This counts it on R4 itself, for free, before the exam, on any machine that has the file:

```bash
search quality --agent "search6:R4.bps?tables=CARDS&read=never-all-in+near-all-in&map=1&streets=river&iters=400/300/1000&min=32&multi=off&blind=0.2" \
  --checks a --kinds river2 --spots 400 --table copies --seeds 1317336,1317336,1317336 --threads 4 --out copies-river2.json
python3 docs/research/runs/search_next/streets/paper.py .
```

- A minute or two on 4 cores with a lab file. It prints the paper gain in bb/100. The lab files say +3.6. In chips about half of it was real for search on all streets (`../streets/PAPER.md`); tonight's match
  says how much of it is for the river alone.
- If R4 says under about 1, the exam can't see it with 2,000 sessions.
