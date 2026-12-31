# A book for 50 blinds: the free check (30 December 2026, rule written at 07:18 UTC, before the first counted hand)

**Like you're five:** before we pay $1.70 for a book about playing with 50 chips, we print a cheap one ourselves, for nothing. It is as well practised as our real book, only its card pictures are a bit blurry. Then the cheap book and our real book sit in the same chair, with the same cards, and everybody has 50 chips. If the cheap one wins clearly, the paid one is worth asking for. If the cheap one already wins nearly everything there is, we say so, and nobody has to pay.

**ANSWER (15:08 UTC): GO. All four rows hold, so the free book `free50` is good enough for the shelf, and it costs nothing.** With the thinking on it is +1.53 ± 0.56 bb/100 ahead of our real file among strangers at 50 blinds and +1.79 ± 0.68 at the weak tables, and both attackers take far less from it. $0.

**THE SECOND ANSWER (20:12 UTC): THE PAID FILE ISN'T ASKED FOR.** The rule wanted 0.5 bb/100 *and* two errors. The finer file is **+0.60 ± 0.61** ahead once both think: one error. So `free50` is the book for the shelf, and nothing is bought ("What the paid file would add").

| Row | Asked | Counted | |
| --- | --- | --- | --- |
| **1. Strangers** | at least +1.0, and 2.5 errors | **+3.79 ± 0.17** (22.9 errors) | holds |
| **2. Strangers, both thinking** | the same | **+1.53 ± 0.56** (2.7 errors) | holds, **narrowly** |
| **3. The weak kinds** | none clearly more than 2 behind | without the thinking all ahead; with it `formula` -1.36 ± 1.10, `amateur` +2.16 ± 1.25, `learned` +4.55 ± 1.16 | holds |
| **4. The attackers** | fcpa6 at most +5, wide-T at most +20 | **-23.25 ± 1.07 and -61.19 ± 7.16** | holds, by far |

**What the GO doesn't say:** nothing is adopted by it. An exam of the whole bot at 50 blinds comes first, and it can still say no: at `formula` the thinking bot was behind twice, here and in the lab. The council wasn't in it, and all strangers come from our own trainer.

**The three files lie on this one machine and nowhere else** (15:13 UTC). If the machine is lost, the same trainings take hours again (four for `free50`) and come out a little different.

| File | Size | sha256 | Its card groups |
| --- | ---: | --- | --- |
| `free50` | 160 MB | `1d3d23992a4aa7f3f8dea47c2a3cef22f436337a7a478506d422dc598c5ecf15` | 90: `abstraction-build build --buckets 90 --seed 1 --threads 4 --out k90` |
| `mwi50` | 111 MB | `ab1534adffb0598254e38181d5bcfcec67d059f3ff5b098f42ac602083ff6d7a` | 60: `abstraction-build build --buckets 60 --seed 1317477 --threads 4 --out k60s` |
| `odd50` | 25 MB | `e045c3bb11f59a7e8ffe6b7c87c3d3992b0af6da83ffa421f6f7f2b5a6e0eb40` | the same 60 as `mwi50` |

The groups' checksums, to hold a rebuild against (flop, turn, river): 90 groups `b430b532f485afb2`, `96e8a30b6be36e1d`, `14adcc0243666b3c`; 60 groups `b0bd6856fd6d3dae`, `4607df3430264891`, `04fb668148ce95dc`.

**Locked copies: asked for, not made (31 December, 00:48 UTC).** They would go into the owner's private storage, where this session may read but not write. Since 00:46 UTC the project's record holds a yes of the owner that names these three files (`docs/research/MANAGER.md`, "Approved and waiting"). Another session wrote it down. I tried to read his answer where he gave it, and the service refused: this session isn't on one of his trusted devices. Writing into his private storage is a step outside this repository, so I take it only on his own word in this session's chat. I wrote here before that the record would be enough; that was wrong of me. The files, their sha256s above and the locking program's needs are ready; it takes a few minutes then.

## What came out

| Everybody has 50 blinds, five strangers | Ahead of `five`, bb/100 | Among `mwi50` | Among `odd50` |
| --- | ---: | ---: | ---: |
| **`free50`**, 161 million rounds | **+3.79 ± 0.17** | +3.34 ± 0.24 | +4.25 ± 0.23 |
| `half`, 80.5 million | +3.67 ± 0.17 | +3.10 ± 0.24 | +4.24 ± 0.23 |
| `quarter`, 40.25 million | +3.55 ± 0.17 | +2.84 ± 0.24 | +4.26 ± 0.23 |

- **Row 1 holds:** at least 1.0 ahead and 2.5 errors were asked. Its low end is over 1.0 as well.
- **Practice is a small part of it, so my warning in the plan was too dark.** Four times the practice bring 0.24 ± 0.11 here, so the threefold practice of the lab's 50-file was worth about 0.2 of its +4.82. I had expected a lead of 2 to 3.
- **The figure with the thinking on stands below,** and it is the one for the whole bot.
- **The paid run's own check would pass a file with a quarter of the practice** (the fresh reader's finding 3): `quarter` is 21 errors ahead of `five`.

**The same with the thinking on** (read once at 13:39 UTC). Row 2 holds, narrowly:

| Everybody has 50 blinds, five strangers | bb/100 |
| --- | ---: |
| **`free50` ahead of `five`, both thinking** | **+1.53 ± 0.56** |
| Among `mwi50` / among `odd50` | +0.87 ± 0.85 / +2.18 ± 0.73 |
| The thinking adds to `free50` | +2.54 ± 0.31 |
| The thinking adds to `five` | +4.81 ± 0.46 |

- **The thinking closes about 60% of the hole here,** from 3.79 to 1.53. In the lab it closed a quarter (4.82 to 3.58 ± 0.84). The two figures with the thinking lie two errors apart, so one of them may simply be luck.
- **It is 2.7 errors where 2.5 were asked.** Its low end (less 2.5 errors) is +0.1, so "ahead" is fairly sure and "at least 1.0 ahead" is not.
- **What a book for 50 blinds is worth to the whole bot is more likely 1.5 than 3.6.** Practice explains only about 0.2 of the difference. The rest is luck, or the thinking helps our real file more than it helped the lab's small one. This count can't tell the two apart.

**The weak tables, without the thinking** (read once at 13:08 UTC). Row 3 asks that no kind is clearly more than 2 behind. All three are ahead:

| Ahead of `five`, bb/100 | All three | `formula` | `amateur` | `learned` |
| --- | ---: | ---: | ---: | ---: |
| **`free50`** | **+4.34 ± 0.22** | +2.28 ± 0.36 | +3.30 ± 0.39 | +7.45 ± 0.39 |
| `quarter` | +4.27 ± 0.23 | +2.68 ± 0.37 | +2.41 ± 0.40 | +7.71 ± 0.40 |

The lab had +4.20 ± 0.40 there.

**The weak tables with the thinking on** (read once at 14:39 UTC). Row 3 holds: at no kind is it clearly more than 2 behind.

| `free50` ahead of `five`, both thinking | bb/100 | The lab had |
| --- | ---: | ---: |
| All three | **+1.79 ± 0.68** | +0.96 ± 0.69 |
| **`formula`** | **-1.36 ± 1.10** | -1.69 ± 1.19 |
| `amateur` | +2.16 ± 1.25 | +1.18 ± 1.21 |
| `learned` | +4.55 ± 1.16 | +3.38 ± 1.19 |

- **WATCH `formula`:** twice now a file for 50 blinds has been behind there once both think, here and in the lab with other files. Neither figure is clear alone. It is the most likely thing to stop such a file in an exam.

**The ordinary attacker, fcpa6** (100,000 deals, read once at 14:29 UTC). At most 5 more was allowed, and it wins far less:

| fcpa6 with 50 blinds wins, bb/100 | |
| --- | ---: |
| From `free50` | 21.63 ± 0.79 |
| From `five` | 44.88 ± 0.89 |
| **More from `free50`** | **-23.25 ± 1.07** |

**The attacker with every bet size, wide-T** (8,000 deals, read once at 15:08 UTC). At most 20 more was allowed: it wins 108.15 ± 6.56 from `free50` and 169.34 ± 8.75 from `five`, so **61.19 ± 7.16 less**.

- **So our real file is twice as easy to take money from at 50 blinds as a file that practised there.** Both play without the thinking here, as always with this attacker.

### What the paid file would add: too little to see

Everybody has **100** blinds here, because only there both kinds of file exist: `five` (200 card groups) and its smaller brother `five60` (60 groups, about a quarter of the practice). Among five of `lean` and five of `third`, both counts complete at 20:11 UTC and read once:

| `five` ahead of `five60`, bb/100 | Both tables | Among `lean` | Among `third` |
| --- | ---: | ---: | ---: |
| Without the thinking | **+1.54 ± 0.23** | +1.75 ± 0.34 | +1.33 ± 0.32 |
| **With the thinking on** | **+0.60 ± 0.61** | +0.24 ± 0.97 | +0.96 ± 0.74 |

- **By the second rule: no.** 0.60 is over the 0.5 that was asked, but it is one error from nothing and two were asked.
- **It is a ceiling.** `five60` lacks more than `free50` does (60 groups instead of 90, a quarter of the practice instead of four fifths). What the paid file would really add at 50 blinds is less than whatever is true here, so probably less than 0.6.
- **The thinking closes more than half of the gap again** (it adds 5.44 ± 0.43 to the small file and 4.50 ± 0.41 to `five`). The same happened with `four-flopturn` on 29 December.
- **What it doesn't say: that the paid file adds nothing.** The error came out at 0.61 where I had expected 0.4, so only a lead of 1.2 or more could have reached two errors. A true lead between 0.5 and 1 isn't ruled out. By the rule the count isn't made longer.

Figures: `results/strangers.txt` (read once at 12:18 UTC), `results/weak.txt`, `results/think.txt`, `results/think-weak.txt`, `results/fcpa6.txt`, `results/wide-t.txt`, `results/at100.txt`, `results/think100.txt`.

## The rule: GO or NO

**GO only if all of this holds. Everybody at the table has 50 big blinds. `free50` is the free file, `five` our real one, in the same chair on the same cards.**

| | What is asked |
| --- | --- |
| **1. Among strangers** | `free50` is at least 1.0 bb/100 ahead, and the lead is at least 2.5 of its errors |
| **2. The same with the thinking on** | The same two numbers again |
| **3. At the weak tables** | At none of `formula`, `amateur`, `learned` is it clearly more than 2 behind (the lead plus 2 is under -2.5 errors), without the thinking and with it |
| **4. The attackers** | fcpa6 wins at most 5 bb/100 more from it than from `five`, wide-T at most 20 |

**Anything else is NO.** Rows 1, 3 and 4 are the plan's (part 4). **Row 2 is new and makes it stricter:** CLAUDE.md asks that a small free pair wins with the thinking on before a full-size training is proposed, because the lead of `four-flopturn` vanished there on 29 December.

Every figure is read once, when all its rows are there (`check.py` refuses earlier), and no count is made longer because of what it says. "At least 1.0 ahead" is the figure itself. Whether even its low end (less 2.5 errors) is over 1.0 is told beside it and decides nothing.

## The second rule: is the paid file bought? *(decided by the manager, written here at 10:47 UTC, before any number of it was played)*

**A GO above means: `free50` is good enough for the shelf. It costs nothing.** It doesn't say yet that the paid file is better than the free one. A fresh reader found that gap (`../REVIEW.md`, finding 1): `four-flopturn` was such a pair at 100 blinds, 1.25 ahead alone and level with the thinking.

**So question (b) decides now. The owner is asked for the paid file only if `five` is ahead of `five60` at 100 blinds, with the thinking on, by at least 0.5 bb/100 AND by at least 2 errors. Else `free50` goes on the shelf and nothing is bought.**

- `think100` gets 480 numbers a table and file for that, not 120. The first 120 are the ones planned, on the same cards. Expected error: about 0.4.
- **A no is surer than a yes.** `five60` lacks more than `free50` does: it has 60 card groups where `free50` has 90, and a quarter of the practice of its big brother where `free50` has four fifths. So the figure is a ceiling. If the ceiling is low, there is nothing to buy. If it is high, a part of it is bought and nobody knows which.

## The files

| File | What it is |
| --- | --- |
| `free50` | `five`'s tree with 50 blinds, word for word, 90 card groups instead of 200, 161 million rounds: as much practice a place as `five` had. About 3 and a half hours on 4 cores |
| `half`, `quarter` | The same training after 80.5 and 40.25 million rounds |
| `five` | Our real file, trained with 100 blinds, 200 card groups |
| `mwi50`, `odd50` | **The strangers,** trained with 50 blinds: other trees, one with other bet sizes than ours, and card groups of their own (60), 30 million rounds each |

The program is the one of a paid training (`trainer --config`), so this is also a try of the tree at 50 blinds in full length. The attackers play against the files without the thinking, as always.

## What is counted

| Step | Table | Size | Cards |
| --- | --- | --- | ---: |
| `strangers` | five of `mwi50`, five of `odd50` | 20,000 sessions of 300 hands each | 1,320,791 |
| `weak` | `formula`, `amateur`, `learned` (tuning players 1,316,672 to 674) | 8,000 sessions each | 792 |
| `think` | The strangers, our best bot's thinking over each file, counted at its forks | 240 numbers of 100 hands a table and file | 793 |
| `think-weak` | The weak kinds in the same way | 120 numbers a kind and file | 794 |
| `fcpa6`, `wide-t` | fcpa6 and wide-T with 50 blinds, against each file on the same deals | 100,000 and 8,000 deals | 795 |

Expected errors: 0.2 among strangers, 0.5 with the thinking on; at a weak kind 0.4 and 1.2; fcpa6 1, wide-T 7. **At a weak kind the thinking's row only finds a big loss,** as in the lab.

**The order:** `strangers` (the first word), `weak`, `think`, fcpa6, `think-weak`, wide-T.

## The two questions beside it

**(a) How much of the lab's +3.58 is practice and not depth?** This one decides nothing. The lab's 50-file had about three times the practice a place of its 100-file. Here both have the same, so the lead of `free50` is depth alone, less what 90 card groups lose against 200. And `quarter`, `half` and `free50` in one chair say what a doubling of practice is worth at 50 blinds.

**(b) What would the paid file add to the free one?** This one decides whether anything is bought (the second rule). It has 200 card groups instead of 90 and a quarter more practice. Nobody can measure that without buying it, but there is a ceiling: at **100** blinds both kinds of file exist. `five60` is `five`'s tree with 60 card groups and only about a quarter of the practice a place, trained on this machine on 26 December. How far it is behind `five` there, without the thinking and with it, is more than the paid file can add here, because it lacks more in both.

| Step | Table | Size | Cards |
| --- | --- | --- | ---: |
| `at100` | `five60` and `five`, everybody with 100 blinds, among five of `lean` and five of `third` (60 card groups of their own) | 20,000 sessions each | 796 |
| `think100` | The same with the thinking | 480 numbers a table and file | 797 |

After that, only if there is time: the whole bot on a shelf of both books (`shelf:`, `claude/stack-sizes-1`) at 50 blinds, cards 798. Its size is written here before it starts.

**What may hide something**

- **One training of `free50`.** The luck of one was 0.1 to 0.4 in the lab, at most about 1.
- **Our strangers are smaller than `five`,** and all three trees come from our own trainer. No outsider plays with 50 blinds.
- **The weak kinds were made for about 100 blinds.**
- **The council isn't in it,** only the file and the thinking.

**Seeds:** block `stack-training`, 1,320,781 to 800. Trainings: 783 `free50`, 784 `mwi50`, 787 `odd50`. Practice that never counts: 788. The paid trainings keep 781, 782, 785 and 786, the dry run 789 and 790. 799 and 800 are held.

```text
L=folder BIN=target/release K60S=card-groups bash train.sh
L=folder BIN=target/release FIVE=five.bps K200=card-groups K60S=card-groups LAB100=folder python3 check.py play strangers weak think fcpa6 think-weak wide-t at100 think100
L=folder python3 check.py read strangers
```

The engine is the one of `claude/stack-sizes-1` at 5102bc799.
