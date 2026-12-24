# Technical appendix

For whoever checks or builds this. Win rates are bb/100 with one standard error (SE). **M** measured in this audit, **R** read in the project's records and not re-derived, **E** estimated.

**Names.**

- R+ is the 1,024M-iteration six-max file, R4 the 4,096M file from the same training. L4096 is the 4,096M file with merged limps. These three are full size.
- S_3 and S_4 are lab files (10 card groups, 512M iterations) of today's tree. M_3 and M_4 are the same with merged limps.
- Sb-1200 is today's tree on a second, differently sorted set of 10 card groups (20 minutes of the fast trainer). It's as strong as S-3600: -0.3 ± 0.7 and +1.5 ± 0.7 in the two seatings.
- S-2400 and S-3600 are lab files of today's tree from the fast trainer (10 card groups, 19 minutes and 1 hour). K-3600 is the same with all 200 card groups, trained for 1 hour on 4 threads: the free stand-in for a full-size file. There are two of them, from different seeds.
- "Copies" play the same file as the bot. "Strangers" are strong files that sort the cards into other groups.
- "Base-600" is a lab file from the fast trainer (500 processor seconds). It beats my first lab file (2M iterations) easily.
- B0 is the frozen rule bot. BR6 is a best response trained inside a file's own game. LBR6 is the local best responder: "fcpa6" bets only the pot or all in, "wide-T" uses many bet sizes.

## 1. How this was done

- I read the research documents, the plan and the experiment log end to end, and the code behind each claim.
- Six reviewers worked separately on training, search, statistics, process, research papers, and architecture and tests. Each was asked to attack its own best idea. Two more reviewers then attacked the draft: one checked 149 claims against the files, the other tried to break the plan.
- I re-derived the judged search run from its raw rows and ran 32 numbered experiments (X1 to X32).
- Everything ran at $0, on this machine and six free cloud sessions. No held-out table was used. Nothing in the project's code was changed.

**Limits.** The experiments use lab files, often one training run each, on shared machines. Every opponent was written inside the project, learned from old recordings, or written by me.

## 2. The main numbers and where they come from

| Claim | Figure | Kind | Source |
| --- | --- | --- | --- |
| **Search in two-player pots (S_off) over R+**, one seat among five R+ | **+8.04 ± 2.00** (24,000 deals) | M, the paid test of 23 December, read by its registered reader | `runs/s1b/searcher_check` (the result isn't in the repository yet) |
| Search in bigger pots too (S_fix) over R+, the same | +10.36 ± 2.18; S_fix minus S_off +2.32 ± 1.02 | M | same |
| S_off over R+, seven bot tables | +4.82 ± 0.75; nits +7.7, tags +6.1, lags +5.4, maniacs +9.7, fish247 +2.8, mixed +2.3, stations -0.2 | M | same |
| S_off against B0, seven bot tables | -9.81 ± 1.29; stations -57.8; the other six -1.8 | M | same |
| The version of 13 December (S, with the big-pot fault) minus S_off, seven bot tables | +3.90 ± 1.07, though S loses about 25 among copies (lab) | M | same |
| S over R+, seven bot tables | +8.72 ± 1.23 over deals, ± 1.73 over new bot tables | M, re-derived | `runs/s1b/r0_search`, 210,000 hands |
| S against B0, same run | -5.91 ± 1.55; at the stations table -51.25 ± 7.13; the other six +1.64 | M, re-derived | same |
| R+ against B0 | -14.63 ± 1.13, of which -12.87 ± 0.95 in hands that first differ before the flop | M | same, `DIAGNOSIS.md` |
| R4 over R+, seven tables | +1.93 ± 0.39, repeat +1.55 ± 0.39. Over new bot tables the error is ± 1.57 | R, M | `experiments.md`, 23 December; statistics review |
| R4 over R+ among copies | +1.46 ± 0.17 | R | same |
| Share of R4's gain from the stations table | 79% and 95% | M | statistics review |
| L4096 over Mark 3's 4,096M, seven bot tables | +4.61 ± 0.45; attackers +9.27 ± 3.38 and +11.89 ± 8.64 more, so it failed | R | `experiments.md`, 17 December |
| Merged limps among strong files | +0.73 ± 0.17 (lab, one reading) | R | `experiments.md`, 14 December |
| Reading odd bet sizes better | +21.8 ± 0.74 at the seven tables, +0.22 ± 0.29 among copies | R | `experiments.md`, 3 December |
| Search with the big-pot fault, among copies of its file | -35.2 ± 11.8 and -24.9 ± 7.4 | R | `runs/s1b/multiway_fix` |
| Playing only the likeliest move | +2.49 ± 0.25 among copies, but BR6 wins 254 more | R | `experiments.md`, 4 December |
| BR6 against Mark 3's file | +4.67, +5.29, +6.09, +5.56 | R | same |
| LBR6-wide-T against Mark 3's file | about +320; 126 of it from odd bet sizes, 70% of those before the flop | R | same |
| Error from bet sizes and from card groups, turn and river only | 0.12 and 0.26 | R | `experiments.md`, 4 December |
| The same from 198 spots: card groups, bet menu, reading bets that aren't on the menu | 0.38 ± 0.09, 0.50 ± 0.14, 0.97 ± 0.26. Of the last, 0.75 is a bet read as all-in that isn't | R | the spot bank's first result, 23 December, not merged yet |
| Rented machine busy | 14.0% of 655 hours | M | process review; I re-added the rows |
| Chance that S1b passes a searcher truly 3 better everywhere | 0.14% (a plain file that far ahead: 78%) | E, from measured SEs; I checked the arithmetic | statistics review |

## 3. Reading opponents: every version

**The common frame.** Each opponent has a weight on a list of possible players, updated from every public action and every shown card. The start is half "our own file", half "one of the others". If any opponent still in the hand is less than 95% likely to be one of the others, the file plays: that is the gate. Otherwise each possible move is played out many times, with cards that fit what the opponents did, and the best average wins. "Hedge .3" means that 30% of the score is the move's value against our own file.

**Version 1: 300 invented weak players.** Gain over the file alone on the same deals.

| Table | 2M lab file, no hedge | S_3 or S_4 at 512M, hedge .3 | S_3 or S_4, no hedge |
| --- | --- | --- | --- |
| stations | +833 ± 81 | +663 ± 23 | +737 ± 23 |
| fish247 | +197 ± 24 | +122 ± 7 | +168 ± 8 |
| mixed | +155 ± 33 | +103 ± 8 | +106 ± 9 |
| nits | +104 ± 10 | +39 ± 4 | +48 ± 5 |
| maniacs | +62 ± 32 | +54 ± 9 | +37 ± 11 |
| tags | +50 ± 16 | +37 ± 6 | +43 ± 6 |
| lags | +42 ± 24 | +57 ± 7 | +57 ± 8 |
| recs (loose amateurs, my own bots) | +296 ± 63 | +83 ± 18 | +97 ± 19 |
| recmix (two kinds of them) | +252 ± 43 | +47 ± 14 | +76 ± 15 |
| A sensible tight bot | +6 ± 7 | +32 ± 3 | +28 ± 3 |
| Five unlike players, real shares | +52 ± 22 | -1 ± 7 | **-22 ± 7** |
| Five average players, real shares | -23 ± 23 | **-38 ± 8** | **-91 ± 9** |
| Five copies of the file | 0.0 | 0.0 | 0.0 |
| Five of another training (with limps) | | -5.3 ± 2.7 | -4.9 ± 2.7 |

**Versions 2 to 4, each trusting one kind of model.**

| Table | Our file, bent to fit the player (512M) | 16 types learned from real hands (base-600) | 16 single real people (base-600) |
| --- | --- | --- | --- |
| Five average players, real shares | -141 ± 6 | -28 ± 15 | -303 ± 54 |
| Five unlike players, real shares | -78 ± 5 | -45 ± 13 | -235 ± 47 |
| recs | -31 ± 8 | -47 ± 33 | -216 ± 127 |
| recmix | -57 ± 7 | -83 ± 28 | -254 ± 109 |
| mixed | -4 ± 5 | +66 ± 17 | -98 ± 61 |
| stations | +212 ± 10 | +405 ± 49 | |
| A sensible tight bot | -23 ± 1 | -13 ± 7 | -151 ± 28 |
| Learned types, other files | | +126 ± 16 and +112 ± 17 | |
| Single real people, other files | | +19 ± 16 and +26 ± 12 | +90 ± 22 and +106 ± 17 |

**Told exactly who sits where** (no gate, no guessing): +159 ± 27 and +166 ± 24 at tables of single real people. At the average table, +106 ± 18 or +142 ± 18, depending on who plays our later moves. So the play-outs work, and the model of the opponent is the weak part.

**Where the wrong models lose.** Mostly in hands that our file would fold and the reader doesn't: their true worth was -141 ± 6 at the average table, against +68 for all its other changes.

**B0's moves behind the same gate** (S_3 at 512M, same deals). Gain over the file: five unlike +30 ± 7, average +12 ± 8, recs +168 ± 18, mixed +10 ± 7. Never behind B0 itself by more than 3.4 ± 2.6. Against players learned from real hands: +1 ± 15, no lead. One B0 among five of our full-size file reads -5.6 ± 3.2 (R), so a gate that opens by mistake costs little. A floor, not a step forward.

**A player who changes.** Five players act like stations for 150 hands, then play the lab's strong file (version 1, 2M base): whole session +583 ± 116, the 50 hands after the change -231 ± 168, the next 50 +130 ± 177. The recovery isn't shown.

### The council

The file plays. Another move is made only if **every** kind of model says it gains, each after taking off one standard error, and after the hedge. The kinds: G, 300 invented players; T, tables learned from real hands (16 types); D, 16 doubles of single real people; R, 200 hand-written amateurs. "Own kind left out" means the council doesn't hold the kind of model that the table's players come from. "Priced" is a quieter measure: every changed move is priced by 60 play-outs against the true players.

**On two lab files at 512M iterations** (S_3 and S_4, fresh seeds, 240 seconds a table on 4 threads, 9,000 to 39,000 hands a cell):

| Table | Left out | S_3: played, priced | S_4: played, priced | All kinds in, S_3 / S_4 |
| --- | --- | --- | --- | --- |
| Single real people, bigger stakes | D | +12.9 ± 4.0, +9.4 ± 1.0 | +3.2 ± 3.7, +8.1 ± 0.8 | +10.7 ± 3.7 / +6.0 ± 3.1 |
| Single real people, small stakes | D | +7.5 ± 3.8, +9.8 ± 1.0 | +9.1 ± 3.6, +10.9 ± 0.8 | +11.4 ± 3.5 / +11.5 ± 3.4 |
| Learned types (S_3 bigger stakes, S_4 small) | T | +15.4 ± 6.8, +20.6 ± 2.4 | +19.3 ± 7.1, +24.6 ± 2.5 | +18.9 ± 6.6 / +24.3 ± 6.0 |
| Five average players, real shares | R | +22.8 ± 6.5, +18.2 ± 2.2 | +20.3 ± 5.9, +17.9 ± 2.5 | +19.4 ± 5.0 / +23.6 ± 4.9 |
| Five unlike players, real shares | R | +13.1 ± 6.4, +14.8 ± 2.8 | +10.2 ± 6.0, +14.5 ± 2.6 | +28.8 ± 4.8 / +15.8 ± 4.4 |
| recs | R | +58.2 ± 14.5, +47.7 ± 7.8 | +23.0 ± 10.6, +38.7 ± 6.0 | +93.6 ± 13.0 / +53.4 ± 10.5 |
| recmix | R | +8.2 ± 13.4, +31.2 ± 5.6 | +42.0 ± 11.7, +27.5 ± 5.4 | +25.2 ± 11.0 / +74.7 ± 11.2 |
| stations | G | +65.0 ± 11.1, +51.8 ± 5.3 | +54.7 ± 10.3, +49.6 ± 5.4 | +37.3 ± 8.4 / +41.2 ± 7.9 |
| mixed | G | +17.9 ± 5.6, +22.1 ± 2.1 | +29.0 ± 6.5, +29.7 ± 2.7 | +18.4 ± 4.7 / +24.3 ± 5.6 |
| nits | G | +18.6 ± 2.0, +18.4 ± 1.1 | +22.1 ± 2.2, +20.7 ± 1.3 | +15.0 ± 2.0 / +17.3 ± 2.0 |
| A sensible tight bot | none of its kind in it | +11.6 ± 2.2 | +17.8 ± 2.1 | |
| Five of another training, with limps (same card groups, so no real strangers) | none of its kind in it | +7.1 ± 2.2 | +6.9 ± 2.3 | |
| Five copies of the file | | 0.00, no move changed in 35,410 hands | 0.00, none in 38,345 hands | |

It changes 2% to 9% of its own moves. The errors treat hands as independent; an agent with a memory needs the session as the unit (below).

**On a weaker file** (base-600, before the runs above) the signs were the same at all ten tables, with one played reading below zero inside its error (recs -39 ± 48, priced +69 ± 20).

**At players learned from the professionals** (4 types pooled over 13 people, all cards known in the recordings, no kind in the council knows them; another lab file, 6,463 hands): +10.8 ± 6.4, priced +11.0 ± 2.0. On unseen sessions those types foretell the professionals with 0.82 bits a hand, against 1.13 for our file. They are averages that never adapt, so they're weaker than the people themselves.

**All seven practice tables** (S_3, own kind left out): the four not in the table above read tags +18.4 ± 4.0, lags +16.7 ± 8.5, maniacs +22.2 ± 9.6, fish247 +19.4 ± 5.1. The average over the seven is +25.5 ± 2.7 played and +24.8 ± 1.1 priced, or +20.3 ± 0.9 priced without the stations. B0's lead over our full-size file at the same seven is 14.6.

**On a lab file with another tree** (M_3, 512M iterations, own kind left out), played and priced: average players +12.6 ± 7.9, +23.0 ± 3.2; five unlike +11.5 ± 7.6, +18.3 ± 3.1; doubles at bigger stakes +10.9 ± 3.5, +14.4 ± 1.4; at small stakes +15.5 ± 5.1, +14.6 ± 1.1; stations +45.5 ± 13.4, +46.7 ± 5.5; mixed +23.6 ± 5.6, +28.3 ± 2.6; the sensible tight bot +21.4 ± 3.1. The average is +20.1 ± 2.6 played, against +21.5 ± 2.4 on S_3 at the same tables. So the gains of a better tree and of the council add up.

**What the gain is made of (X25 to X27).** The same program with parts taken away, on the same deals. "Alone" plays the hands out with our own file as the only picture of everyone, behind the same gate. "No memory" throws away what the session taught before each choice. Priced gain over the file, bb/100; own kind left out:

| Table | Base file | Council | No memory | No memory, no gate | Alone |
| --- | --- | --- | --- | --- | --- |
| Doubles, small stakes | S-3600, 10 groups | +9.8 ± 1.2 | +7.7 ± 1.1 | +11.3 ± 1.4 | +12.0 ± 2.5 |
| | 200 groups | +10.9 ± 0.9 | +8.3 ± 1.0 | | +15.1 ± 2.0 |
| | 200 groups, second file | +11.6 ± 1.5 | | +10.8 ± 1.6 | |
| Doubles, bigger stakes | S-3600 | +8.2 ± 1.3 | +5.3 ± 1.2 | | +15.2 ± 2.5 |
| | 200 groups, second file | +7.9 ± 1.3 | | +8.2 ± 1.5 | |
| Average players | S-3600 | +14.7 ± 2.9 | +19.0 ± 3.3 | +21.0 ± 3.1 | **-121.1 ± 9.5** |
| | 200 groups | +23.9 ± 2.9 | +22.6 ± 3.1 | | **-112.2 ± 7.2** |
| | 200 groups, second file | +13.6 ± 3.1 | | +11.8 ± 2.8 | |
| Five unlike | S-3600 | +19.9 ± 4.1 | | +20.4 ± 4.0 | **-123.1 ± 10.5** |
| | S_4 | +12.9 ± 2.5 | | | **-64.9 ± 7.1** |
| Stations | S-3600 | +38.4 ± 7.6 | +40.3 ± 7.2 | +38.0 ± 4.1 | +138.7 ± 19.6 |
| | 200 groups | +43.7 ± 4.8 | +33.1 ± 4.8 | | +135.0 ± 15.4 |
| recs | S_4 | +50.7 ± 8.7 | | | +5.6 ± 13.0 |
| mixed | S_4 | +24.7 ± 2.6 | | | +16.3 ± 5.9 |
| nits | S_4 | +18.9 ± 1.4 | | | -11.8 ± 3.6 |
| tags | S_4 | +20.6 ± 1.9 | | | -12.6 ± 3.5 |
| Sensible tight bot (played) | S-3600 | +18.4 ± 4.3 | +17.1 ± 4.4 | | -12.8 ± 12.5 |
| | 200 groups | +9.1 ± 3.2 | +6.4 ± 3.3 | | **-38.6 ± 10.2** |
| Five copies of the base | both | 0.0 | | +8.4 ± 1.0 | +85.6 ± 3.3 and +87.8 ± 2.2 (no gate) |

- **Played, not priced, on the two files with 200 card groups** (session as the unit): doubles at small stakes +3.5 ± 3.2 and +3.8 ± 5.7, at bigger stakes +3.0 ± 5.9, average players +21.3 ± 6.3 and +19.8 ± 8.7, stations +37.9 ± 8.2. At the tables of doubles the played figures are 3.5 ± 1.6 lower than the priced ones over all files (elsewhere the two agree: -0.1 ± 1.3). That may be luck, but it's why the plan counts on +5 to +10 and not more.
- "Alone" loses mostly before the flop (-89 at the average table) and on the flop (-34): it calls and raises where the file folds. Mixing 20% or 50% of a blind guess into its reading made that worse (-226 and -397).
- The 200-group base is a file of today's tree at full card size, trained one hour with the fast trainer on 4 threads. A second one here beat a 10-group file of 19 minutes by +5.6 ± 0.7 and +7.2 ± 0.7 in the two seatings.

**The combined player (X29, base S-2400; not recommended).** It trusts our own file as the picture of the others until the evidence speaks against it, and the council after that. It was ahead at all twelve tables: average players +11.9 ± 3.9, five unlike +3.9 ± 10.1, doubles +12.7 ± 6.0 and +5.3 ± 5.0, the sensible tight bot +12.1 ± 2.2, stations +41.4 ± 8.4, recs +69.1 ± 17.0, mixed +30.8 ± 5.6, nits +21.0 ± 2.2, two files with other trees +10.3 ± 4.4 and +26.3 ± 6.0, copies +78.2 ± 10.4. But what it adds to the council among strong files is knowledge of our own file, and among strangers it read -4.5 ± 14.9.

**Strong opponents.** Gain over the plain file, session as the unit. Only the last two rows are real strangers:

| Five of these | Base | Council | No memory, no gate | Alone, no gate |
| --- | --- | --- | --- | --- |
| Copies of the base | 10 and 200 groups | 0.0 | +8.4 ± 1.0 (priced) | +80.8 ± 7.0 to +93.3 ± 7.6 |
| A better trained relative (S_3 at 512M against a base at 64M) | 10 groups | -0.07 ± 0.09. In sessions of 3,000 hands it changed no move in 65,497 hands | | |
| Another tree, the same card groups (M_4) | S_4 | +6.9 ± 2.3 and +3.3 ± 2.2 | | +67.3 ± 8.9 |
| The same, playing only its likeliest move (M_3) | S_3 | +4.5 ± 1.6 | | |
| Another trainer, the same card groups (V-820) | S_4 | 0.0 | | +71.5 ± 7.8 |
| **Other card groups** (S-2400, 10 groups) | K-3600, 200 groups | **+1.2 ± 1.2**, 0.15% of moves changed | **+5.6 ± 3.8** | **-0.9 ± 18.5** |
| **10 other card groups, equally strong** (Sb-1200) | S-3600, 10 groups | **+0.6 ± 0.6**, 0.26% of moves changed | **+8.9 ± 6.5** | +31.5 ± 15.7, too noisy to read |

**Short sessions** (a 10-group base, own kind left out, new players every 50, 100 or 300 hands), priced: doubles at small stakes +3.7 ± 0.5, +5.0 ± 0.6 and about +10; average players +16.1 ± 2.4, +13.8 ± 2.4 and +18; stations +35.0 ± 4.0 at 50 hands.

**Players who change** (150 hands as themselves, then five copies of our file; S_3). Gain after the change, session as the unit: stations +19.4 ± 7.9, average players +10.6 ± 10.9, doubles +9.5 ± 4.2. On a file with 200 card groups: doubles +0.5 ± 2.6, average players +5.2 ± 6.7. So the council didn't lose to this bait. A file that thinks it knows the others' cards wins from copies of itself, so I don't read more into the plus sign.

**The quick thinking step in both seatings (X28).** After the flop, own menu, 200 play-outs a move, moves weighted by the file's chance times e to the power of the value in big blinds. Same deals and dice for every arm.

| Base file and place | Deals | One thinker among five plain, minus plain | One plain among five thinkers, minus a thinker there |
| --- | --- | --- | --- |
| S_3, 10 groups, every street | 111,733 | +31.6 ± 2.9 | -33.6 ± 3.6 |
| S_3, after the flop only | 172,151 | +31.5 ± 2.0 | -32.4 ± 2.4 |
| 200 groups, every street | 33,317 | +33.5 ± 5.5 | -35.5 ± 6.5 |
| 200 groups, after the flop only | 34,184 | +32.8 ± 5.0 | -40.6 ± 5.8 |
| S_3, more bet sizes allowed | 23,567 | +49.4 ± 7.9 | -45.9 ± 14.0 |
| S_3, firmer (heat 0.3) | 46,708 | +32.7 ± 5.7 | -28.1 ± 7.4 |
| S_3, softer (heat 3) | 44,226 | +22.6 ± 3.5 | -21.1 ± 3.8 |
| S_3 among five M_3: another tree, the same card groups | 106,865 | +22.7 ± 3.3 | -21.6 ± 3.9 |
| **200 groups among five S-2400: other card groups**, every street | 35,807 | **-10.9 ± 5.2** | -6.2 ± 6.8 |
| The same, after the flop only | 58,695 | **-4.4 ± 3.4** | -9.9 ± 5.1 |
| The reverse: 10 groups among five K-3600, after the flop only | 45,564 | +6.6 ± 4.0 | +0.9 ± 5.4 |
| **S-3600 among five Sb-1200: 10 groups against 10 other groups, equally strong**, after the flop only | 88,494 | **+4.0 ± 2.6** | -7.2 ± 3.9 |
| S-3600 among five of another trainer and seed, the same card groups | 90,750 | +18.9 ± 2.7 | -22.8 ± 4.3 |

**No leak:** 7,685 of its decisions were repeated with every hidden card and every later board card dealt again. None changed.

**How many play-outs, and is it easier to attack (X30, base S_4)?** 50 play-outs a move do as well as 200 or 800: +28.9 ± 1.5 and +27.8 ± 4.5 in the first seating. An attacker who thinks the same way, knows the file and may use more bet sizes wins +43.5 ± 2.2 from five plain files and +13.1 ± 2.6 from five thinkers. So thinking makes the bot harder to attack for someone who knows its file. A cleverer attacker, who knows that the others think, is untested.

**Against strangers it fails (X31).** With all 200 card groups, among five files that use 10 groups and come from their own training, the thinker reads -10.9 ± 5.2 and -4.4 ± 3.4 on two sets of deals, or -6.4 ± 2.9 together. The plain 200-group file beats those opponents by 5.6 to 7.2, and five thinkers beat one of them by 7.7 ± 3.8. So the thinking added nothing.

**Why it had to fail.** The project measured what card groups cost our file on the turn and river: 0.26, and 0.38 ± 0.09 in a newer sample (R). A thinker can't repair more than that in its own play, so a gain of 30 can only come from knowing the others' mistakes. I should have seen that before the test. With 10 groups there is more to repair (a 200-group file is worth about 6 more), and there the thinker does keep a little: +4.0 ± 2.6 and +6.6 ± 4.0. Still, most of its +32 goes as soon as the others sort their cards differently.

## 4. The model of real people

**Source.** The public HandHQ hands from 2009 (phh-dataset, MIT licence, anonymous). A sample of 397,319 hands gave 103,798 six-player hands, 29,763 of them with shown cards.

**Learned types.** Eight types a set, each a table of "chance of each action, given the spot and how good the hand is". Hidden cards are handled by expectation-maximisation: guess the cards from the current types, refit, repeat. 51 seconds on three threads for 34,595 hands.

**Doubles.** A small neural network that gets the spot, the hand and the player's own style numbers, so one network can copy 245 single people. About two minutes on two threads.

**Score on players never used in the fit** (bits a player-hand, less is better, each model at its best noise level):

| Model | Small stakes, 6,599 player-hands | Against the learned types |
| --- | --- | --- |
| Doubles of single people | other test set | .088 to .106 less (SE .004) |
| Learned types | 1.397 | 0 |
| 300 invented players | 1.527 | +.130 ± .009 |
| Our file (base-600) | 1.597 | +.200 ± .011 |
| The simulator's formula | 1.625 | +.228 ± .011 |
| Hand-written amateurs | 1.692 | +.295 ± .011 |

The first version of the doubles leaked a player's own action into the style numbers. I found it, fixed it, and used none of its results.

**Not to be reused: `random_style`** (programs x12, x15 and x24). It draws the simulator's formula players from almost the same ranges as the held-out `wildcard` bots. It made the row "the simulator's formula" above and the first prototype of the reader, by one of the specialists. The council doesn't use it: its 300 invented players come from another generator, `random_gen`, with a form and ranges of its own. No held-out table was played. Anything that will be judged at the held-out tables must draw its players elsewhere, as the new exam does (`engine/crates/exam`).

**Attacks on the learned types** by the second reviewer: a fit started from "no idea", a fit that never folds strong hands, and a fit with other hand classes. All three gave the same tables or the same gain (+138 ± 12, +134 ± 13, +127 ± 18). What stays unknown is the size: equally good fits give a perfect reader anything from +156 to +308.

**Matching shares isn't enough.** My first stand-ins for real people were hand-category bots fitted to the shares below. They match how often people act, but they predict real hands worst of all.

| Share of decisions, % | Raise / call / fold before the flop | Bet when checked to | Facing a bet: fold / call / raise |
| --- | --- | --- | --- |
| Real players (2009, tables of 2 to 10) | 14 / 14 / 69 | 36 | 53 / 37 / 10 |
| Station, nit, tag, lag, maniac, fish247, mixed | | 2, 3, 7, 20, 61, 2, 20 | raise: 0.2, 0.0, 3.2, 1.5, 0.5, 0.0, 0.3 |
| Our lab file | 15 / 11 / 72 | 45 | 49 / 37 / 14.5 |
| My "average" player | 14 / 15 / 66 | 32 | 46 / 45 / 10 |
| My "five unlike" table | 14 / 12 / 70 | 37 | 38 / 48 / 14 |

**The Pluribus test.** 10,000 public hands of Pluribus with professionals, replayed as observations only.

| Model | Bits a player-hand | Pluribus called "not our file", share of hands | The 13 professionals |
| --- | --- | --- | --- |
| Our file (base-600) | 1.431 | | |
| Learned types, bigger stakes | 1.437 | 17% | 34% |
| Learned types, small stakes | 1.463 | 10% | 23% |
| 300 invented players | 1.616 | 1.4% | 3.1% |
| Hand-written amateurs | 1.708 | 0.1% | 0.2% |
| The simulator's formula | 1.718 | 0.5% | 0.6% |

(58,940 player-hands, 300-hand sessions, the gate at 95%.) Our file is the best description of strong players, and the gate with invented players rarely mistakes them. A gate that holds learned people does: in sessions of 3,000 hands it calls the professionals "not our file" on 33% to 52% of hands, and Pluribus on 5% to 8%. **So the gate alone doesn't keep a reader away from strong strangers.** That job falls to the rule that all models must agree.

**Limits.** 2009 hands, not today's players. Cards are seen mostly at showdowns. The models treat bet size as saying nothing about the cards. The players don't adapt.

## 5. The new exam in detail

**Tiers.**

| Tier | What runs | Cost (E) | What it decides |
| --- | --- | --- | --- |
| 0. Sanity, every build | Legal moves, an agent against itself scores exactly 0, spot bank, solve quality and card-reading checks for a searcher | $0, minutes | Fix or go on |
| 1. Shared screen, all candidates together | Files: 1M deals each way against the pool of strong files, 260,000 hands on new weak tables. Searchers: 6,000 deals and 52,000 hands | $1 to $2 for eight files, $1.30 to $2.60 for a searcher | Drops the worse half. Adopts nothing |
| 2. Confirm, two finalists at most, fresh deals | Files: 3M deals a pool and seating (SE 0.17), 1.05M hands on new tables (0.39), fcpa6 100,000 deals, wide-T 22,000, BR6 when the game is unchanged. Searchers: 24,000 deals (SE 1.24 with AIVAT once validated), 210,000 hands | File $2 to $4. Searcher $8 to $32 | Adoption |
| 3. Milestone | Held-out tables, B0, wide-H, ABR6, BR6, Slumbot, decision speed, the outside bot | $5 to $30 | Reports |

**Rule at tier 2, written before use.**

1. **Win somewhere:** z above 3.3 at the last look, on new weak tables or among strong files (0.05% false passes each, 0.1% together, looks included). A win among strong files must also show, z at least 2, against strangers: files with other card groups, or the outside bot.
2. **Lose nowhere:** the lower 97.5% bound above -2 at every single kind of weak player, and above -0.75 among strong files, against today's best **and** against one fixed file (R+). For searchers -3 and -3, which their sizes can support.
3. **No easier to exploit:** excess + 1.96 SE under 10 (fcpa6) and 20 (wide-T) against R+, and BR6's excess over R+ under 5 when the game is unchanged. BR6 can't run on search or on an agent with memory. There, ABR6 replaces it once it has passed its Mark 3 check.
4. **No separate repeat.** The looks are played in two halves on two machines that must agree within 3 SE.
5. **An agent with memory** plays sessions of 300 hands, with a new table every session. The session is the unit for the error. Seat replays and AIVAT aren't used for it until they are validated.
6. **The seven old tables** are played and reported for two more cycles.

**Why strangers must sort cards differently (X28, X31).** A quick thinking step that takes our file for everyone's strategy won 33 ± 4 among copies, in both seatings. Files from other trainings didn't expose it: a wider version won 67 ± 9 and 71 ± 8 from them, against 81 ± 7 from copies, because they share its card groups. Files with other card groups did: -6.4 ± 2.9 on 94,502 deals with a 200-group base, and +4.0 ± 2.6 on 88,494 with two equally strong 10-group files. R+, R4 and L4096 all use the same tables, so a pool made of them has the same blind spot. A file on a second set of card tables costs one training, about $3 with the fast trainer (E).

**Practice and exam data stay apart.** Three separate seed ranges: tuning, judging, sealed. At least three kinds of weak players: the simulator's formula, hand-written amateurs, and players learned from recorded hands. **The players in an agent's own models and the players in the exam never come from the same fit or the same files.** All seven numbers of every held-out bot lie inside the range of the tuning bots, so the held-out tables test odd bet sizes, not a new kind of player.

**Early stops on attackers.** Bars at 3, 10, 25, 50 and 100% of the deals: z 3.62, 3.19, 2.80, 2.48, 2.06. Resampling the lab's own deals gave 2.2 to 2.8% false passes (target 2.5%).

**Chance to pass** (E, true effects set to the measured ones; I had seen these cases, so it shows the rule is sensible, not proven):

| Case | Base gate today | Proposed |
| --- | --- | --- |
| No better, no worse | 0.00004 | 0.001 |
| +1 everywhere, a file | 0.37 | 1.00 |
| +2.5 among copies, truly no easier to exploit | 0.00 | 0.98 |
| Playing only the likeliest move | 0.00 | 0.00 |
| Searcher with the big-pot fault | 1.00 | 0.00 |
| +2 at the tables, -1.5 among copies | 0.99 | 0.00 |
| +10 at stations only | 0.86 | 0.07 |
| Searcher, +3 everywhere | 0.44 | 0.50 |
| Searcher, +1 everywhere | | 0.02 |

**S1b as registered** (E): the chance to pass everything at a true edge of +2, +3, +5, +8 everywhere is 0.00001, 0.0014, 0.27, 0.79 for a searcher, and 0.33, 0.78, 0.80, 0.80 for a plain file. From where the agent really stands against B0 at bot tables (-14.9 ± 3.5), a gain under about +16 can't pass.

**The four proposals of 22 December.** Varied opponents: yes. Both seatings: yes. One fixed reference file: yes. fcpa6 as a mere diagnostic: no, because without its veto the "only the likeliest move" version would have passed.

## 6. Search

**What the played move gives up on the river, three players** (M, lab file as reader, 15 real spots at the stations table, share of the pot a round against a best reply to a converged solve):

| Player | % of the pot | Big blinds a round | Seconds |
| --- | --- | --- | --- |
| The lab file | 25.1 ± 5.7 | 2.56 ± 0.73 | 0 |
| S (judged on 13 December) | 61.5 ± 17.4 | 3.61 ± 0.49 | 0.05 |
| S_fix, 4,096 iterations (the paid test's setting) | 12.6 ± 5.3 | 0.61 ± 0.15 | 0.05 |
| S_fix, 32,768 iterations | 3.6 ± 1.1 | 0.25 ± 0.07 | 0.4 |
| Reference | 0.9 ± 0.2 | 0.06 ± 0.01 | 5 to 14 |

Fifteen spots are few: this ranks the settings, it doesn't size the gain. The repair is worth about +3 at stations and +1 over seven tables (E). On the turn with three or more, more iterations won't fix it.

**How it reads opponents' cards** (M, lab reader). Score: the weight on the real hand against a blind guess, in bits; negative is worse than blind. Flop, turn, river:

| Table | As it reads now | With 20% blind guess mixed in |
| --- | --- | --- |
| copies | +1.15, +1.47, +1.77 | +1.05, +1.34, +1.61 |
| nits | +0.95, +0.76, +0.07 | +1.03, +0.94, +0.65 |
| tags | +0.86, +0.54, -0.21 | +0.97, +0.81, +0.51 |
| lags | -0.05, -0.57, -1.20 | +0.45, +0.27, +0.06 |
| fish247 | -0.80, -1.24, -1.72 | +0.01, -0.13, -0.29 |
| mixed | -0.94, -1.32, -1.86 | +0.05, -0.05, -0.22 |
| stations | -1.42, -1.87, -2.28 | -0.28, -0.40, -0.50 |
| maniacs | -1.71, -2.13, -2.39 | -0.36, -0.43, -0.47 |

**Limps are read as raises** of 2.5 big blinds (`table_play.rs`, about line 906). In two-player pots at the stations table, the real hand is missing from the solve in 10, 20 and 31% of cases (flop, turn, river).

**The paid test of 23 December** (base R+, 24,000 deals among copies and 35,000 at the bot tables, all 1,377 parts whole, 14 of 14 replays identical, about $7.70): section 2. Decision times on the rented machine: half under 0.2 s, 95% under 11.3 s, 99% under 34.4 s, the slowest 48.5 s. The big-pot search of S_fix takes 2.2 s in the middle and 5.0 s at worst. The registered outcome: "S_off gains; it goes forward only once LBR6 (wide-t and fcpa6) on S_off is read".

**Until the evening of 23 December, search had met no strong stranger with six players.** This test, like the lab's before it (+10.0 ± 5.5 and +10.5 ± 6.5, V128), seats it among copies of its own base. The project's plan says itself that this flatters search. The quick thinking step shows by how much it can. One reason to expect less of a drop here: the thinking step plays a best reply to our own file, while search solves for a strategy that's hard to beat, given its guess of everyone's cards. The guess is still wrong for strangers. The one stranger search has met is Slumbot, with two players: +12.5 ± 8.4 (R), with no match of the plain file beside it.

**The test that settles it (X32, $0).** S_off against its base file at one seat, on the same deals, among five strangers (files with 200 groups, and with 10 other groups) and among five copies. All are lab files, and the base has 10 card groups, because search's tables for 200 groups don't fit a free machine. Written down before the start: the plain figure decides, AIVAT is only shown beside it. "It carries over" if the gain among strangers is at least 2 SE above 0. "Mostly knowledge of its own file" if it's under 2 SE and at least 2 joint SE below the gain among copies. Anything else is "not settled". A coarse base has more to repair than a full-size one, so a gain here is an upper hint for full size.

**X32's answer (23 December, evening): it carries over.** Among strangers search gains **+4.33 ± 1.69** on its base file (34,000 deals, z +2.6), among copies +5.57 ± 2.55 (15,000 deals), so the gap is +1.2 ± 3.1. AIVAT says +4.23 ± 1.18 and +6.79 ± 1.80. By kind of stranger: 200 groups +7.3 ± 2.6; 10 other groups +7.6 ± 4.0, -0.0 ± 4.2 and -1.1 ± 3.5. The tables, the raw lines and the limits are in `programs/x32/README.md`. Phase 6 stays on.

**Quick play-outs in single places** (X7, on my weak 2M lab file, all against files with the same card groups): every decision +114.9 ± 18.6 among copies and +69.4 ± 20.6 against another training; after the flop +32.4 ± 4.6; only pots of three or more after the flop +6.7 ± 1.5 and +6.7 ± 1.7. After X31 none of these counts as strength.

**Not used as support:** another project's six-player bot went from -15.0 to about +9 after two repairs. Their fault was in two-player flops solved by sampling, and ours is in bigger pots.

## 7. The faster trainer

**What changes.** Today's trainer updates the one hand that a player was dealt. The new one samples the other five hands, the board and the others' actions, and then updates every hand that the player could hold, exactly. The game, the rules and the file format stay the same.

**Early in training** (the full 200-group tree, one thread, one seat among five):

| Equal strength to | Today's trainer | New trainer | Factor |
| --- | --- | --- | --- |
| 0.8M iterations | about 170 s | 2 to 2.5 s | 70 to 80 |
| 3.2M iterations | about 740 s | 14 to 20 s | 37 to 54 |

Those are against the older memory layout; the newer one is 1.92 times faster. When a trained attacker is the judge, the factor falls to 15 to 21.

**Late in training** (10 card groups, 4 threads each, against S_4 on the newer layout, 200,000 deals both ways a pair):

| Time | New trainer minus the 512M file (half the difference of the two seatings, SE .11) |
| --- | --- |
| 300 s | -.80 |
| 900 s | +.07 |
| 1,800 s | +.43 |
| 3,600 s | +.62 |

The 512M file took 19,813 s. The lines cross at 820 s (712 to 969), so **the factor is 24.2** in time and 23.5 in processor use. Against the 256M file it's 25.4. If the new trainer were really .3 worse at every point, the factor would be 14.3, and at .5 worse 8.7. The project's own evaluator agrees: +1.32 ± .44 at 3,600 s. The line I fixed before the test was "at least 4: build it".

**Attackers agree** (M, one run each). A file from the new trainer after 820 s, against the 512M file that took 19,813 s on the same number of threads:

| Test | Against the new file | Against today's | Difference |
| --- | --- | --- | --- |
| Head to head, 400,000 deals each way | | | +0.06 ± 0.32 |
| A best response, trained 1,500 processor seconds against each | wins 3.17 ± 0.40 | 3.13 ± 0.40 | +0.04 |
| fcpa6, 100,000 deals | 36.8 ± 1.0 | 35.6 ± 1.0 | +1.3 ± 1.0 |
| wide-T, 6,000 deals | 330 ± 8 | 320 ± 8 | +10.0 ± 6.3 |

No test shows a clear gap. But both attackers lean against the new file, about 2.1 SE together, so step 1.4 of the roadmap checks it at full size.

**The repeat (23 December, evening): it holds.** Two new training seeds against another old file gave 22.7 and 22.6 in processor use. All three together: **22.9 (lowest 22.6, highest 23.5)**, and 24.5 in time. This is the number to quote. Attackers over three seeds: fcpa6 +0.2 ± 0.7, wide-T +7.4 ± 4.6 from the new file, so wide-T still leans, by 1.6 SE. `../trainer_repeat/RESULTS.md`.

**A hint at full card size** (M). A file with all 200 card groups, trained for one hour on 4 free cores, is about as hard to attack as the project's full-size file: fcpa6 wins 41.6 ± 1.1 from it and wide-T 342 ± 12, against 42 and about 320 (R). These attackers hardly notice how long a file was trained, so this isn't proof of equal strength.

**Right on exact games.** In two-player Leduc after 100,000 and 1M iterations, the distance from perfect play was .156 and .043 for today's trainer, and .053 and .019 for the new one.

**What building it takes** (E): about 1,100 lines plus 600 lines of tests, 2 to 3 days, $2 to $5. On today's tree it saves only a few dollars. It pays through the free lab and through bigger trees.

**Smaller speed-ups for any trainer** (E): look up card groups only when a player acts (1.1 to 1.2 times), pay out only the player being trained (1.05), undo moves instead of copying them (1.05). All can be checked bit for bit.

**Also worth knowing:** "linear weighting" stops at 280M iterations, so 93% of the 4,096M run was plain averaging. 86.7% of the file's situations were never visited, and 33.5M of the visited ones have no average. Neither is a proven problem.

## 8. Bigger and better trees

**The idea.** A move that isn't in the tree is one the bot can't make, and one it must round off when somebody else makes it. That's where the attackers win most. The project dropped bigger trees because today's trainer needs too long to fill them.

**The test (X21, X22).** Today's tree and a bigger one trained side by side with the fast trainer, with the same time and threads (10 card groups, about 3,800 to 6,700 processor seconds a file, one run each). Then both files met the same tests on the same deals. Sizes are slots at 200 card groups; today's tree has 2.94 billion.

| Tree | What it adds | Size | Bigger tree minus today's, among strong files | fcpa6 wins, minus today's | wide-T wins, minus today's |
| --- | --- | --- | --- | --- | --- |
| M | Limps from every seat | 2.49 | +1.2 ± 0.2 | +6.4 ± 1.1 | -11.9 ± 7.8 |
| MW | Limps, and a pot-size raise in pots of three or more | 3.46 | +0.7 ± 0.2 | +1.8 ± 1.1 | -21.2 ± 5.4 (R) |
| MWI | MW, and raises that grow with the limpers | 2.81 | +0.2 ± 0.2 | +0.0 ± 1.1 | -28.2 ± 5.2 (R) |
| L2W | Limps only from the last seats, and the pot-size raise | 1.18 | +0.1 ± 0.2 | +0.0 ± 1.0 | +0.4 ± 6.3 |
| Vre | Three more re-raise sizes before the flop | 3.19 | +0.2 ± 0.2 | +0.2 ± 1.0 | -87.9 ± 8.0 |
| L2Wre | L2W and the re-raise sizes | 3.8 | +0.2 ± 0.2 | -0.8 ± 1.1 | -77.7 ± 8.0 |
| MWIre | MWI and the re-raise sizes | 6.41 | -0.2 ± 0.2 | -0.4 ± 1.1 | -59.7 ± 7.8 |

"Among strong files" is half the difference between one bigger-tree file among five of today's and the reverse. For the attackers, below zero is better for us.

**At weaker tables, bigger tree minus today's** (300,000 hands a table, same deals):

| Tree | Average, real shares | Five unlike | recs | recmix | stations | mixed |
| --- | --- | --- | --- | --- | --- | --- |
| M | +7.2 ± 2.2 | +8.2 ± 2.2 | +16.5 ± 3.8 | +14.9 ± 3.2 | +10.0 ± 3.5 | -0.3 ± 1.7 |
| MW | +10.4 ± 2.2 | +10.9 ± 2.3 | +9.8 ± 4.0 | +7.5 ± 3.3 | +4.8 ± 3.6 | +1.6 ± 1.8 |
| MWI | +6.1 ± 2.0 | +7.4 ± 2.0 | -0.2 ± 4.0 | +4.0 ± 3.2 | +9.3 ± 3.5 | -2.4 ± 1.6 |
| L2W | -4.0 ± 1.6 | -0.6 ± 1.6 | -22.9 ± 3.3 | -10.8 ± 2.7 | +0.8 ± 3.0 | +0.2 ± 1.4 |
| Vre | -2.3 ± 1.6 | -3.4 ± 1.6 | -22.2 ± 3.3 | -9.2 ± 2.6 | -11.0 ± 3.2 | +0.2 ± 1.5 |
| L2Wre | -3.5 ± 1.9 | -3.0 ± 1.9 | -50.8 ± 3.7 | -28.1 ± 3.0 | -11.2 ± 3.5 | -2.8 ± 1.7 |
| MWIre | +3.6 ± 2.2 | +2.4 ± 2.2 | -23.1 ± 4.1 | -4.0 ± 3.3 | +3.0 ± 3.7 | -1.8 ± 1.9 |

**How much is training luck?** Three files of today's tree from the same recipe differ on the same deals by 4 (standard deviation) at recs, 3 at stations, 1 to 1.5 at the two average tables, and under 0.5 at the other two. So a difference from one training each carries that much more error than the table shows.

**A second training of Vre and today's tree gave the same picture:** +0.5 ± 0.2 among strong files; -0.1, -3.7, -24.8, -12.7, -12.5 and -2.2 at the six weaker tables in the table's order (errors 1.6 to 3.4); and wide-T wins 83 less, against 88 the first time.

**Does the gap at loose tables close with training?** Partly. For Vre at a third of the training time it was -3.4, -6.8, -24.6, -17.7, -9.5 and -1.7, in the table's order. The project's own ladder with today's trainer shows the same over the seven bot tables: -7.5 at 64M iterations, -1.3 ± 0.4 at 1,024M, -1.0 ± 0.5 at 2,048M (R).

**What the project's lab says** (R, 64M iterations, two runs an arm, today's trainer): against S, wide-T wins 13.7 ± 5.3 less from M, 21.2 ± 5.4 less from MW and 28.2 ± 5.2 less from MWI. The extra win of fcpa6 in pots of three or more is +6.9 ± 0.6 for M, +2.1 ± 0.6 for MW and +0.7 ± 0.6 for MWI. One warning from there: the trees with the extra raise read 1.4 ± 0.7 lower at the seven bot tables. At 512M, limps among strong files read +0.73 ± 0.17.

**What the sizes mean at 200 card groups.** Today's file is 5.9 GB, and training needs 35.5 GB. MWI is 2.81 times that: about 17 GB and 100 GB. MW is 3.46 times: 20 GB and 122 GB. Search's leaf tables grow the same way, from 118 GB to about 330 or 410 GB, and half of that in single precision.

**The choice (23 December, evening): MWI.** Four free machines, one training of S, MW and MWI on each, with real strangers this time. MWI minus today's tree: +0.09 ± 0.12 among strangers, +3.66 ± 0.33 over ten weaker tables (+1.4 ± 0.4 at the four learned from recorded hands), fcpa6 -0.42 ± 0.50, wide-T -13.4 ± 3.4. MW is 0.50 ± 0.08 behind MWI among strangers. The rule, written beforehand, picks MWI. The table above, from one training each and among relatives, had MW ahead: relatives flattered it. `../tree_choice/RESULTS.md`.

**An outside check.** Poker Sharingan reports that its menu with 12.2 billion situations beat its small one by only 0.16 ± 0.13 (self-reported). So a bigger tree is worth little against strong players there too.

**Two finalists: MW and MWI.** Neither is clearly worse than today's tree anywhere. MWI is smaller, gives fcpa6 nothing extra and is clearly better at three of six weaker tables; the project's own limp review leads with it too. MW reads higher among strong files (+0.7 against +0.2) and at five of six weaker tables, but the two were trained once each, so that isn't settled. Three trainings of each decide it (roadmap, step 4.2).

## 9. Training against weak players

**Design.** The same trainer. In a share of the hands, every other seat is a weak bot instead of a copy of the learner. V has the bots, E hasn't, with equal computing time.

| Arm | Bots | V minus E at the seven bot tables | recs | recmix | One V among five E | fcpa6 wins, V and E |
| --- | --- | --- | --- | --- | --- | --- |
| T10 | 10%, the simulator's formula | +45.1 ± 3.5 | +8 ± 14 | 0 ± 12 | -6.1 ± 0.8 | 53 and 25 |
| T25 | 25% | +77.0 ± 3.9 | -12 ± 15 | -56 ± 13 | -20.0 ± 1.0 | |
| T50 | 50% | +203.9 ± 5.2 | -153 ± 17 | -192 ± 16 | -121.8 ± 1.7 | 144 and 37 |
| R50 | 50%, with separate adversaries (the published method) | +230.7 ± 5.9 | -282 ± 22 | -301 ± 19 | -95.7 ± 1.4 | 261 and 28 |
| W10 | 10%, hand-category players | +35 ± 5 at stations, +3 ± 3 at mixed | +119 ± 5 | +70 ± 4 | -4.0 ± 1.1 | |

**With players learned from real hands instead of bots:**

| Share | At learned types of other files, small / bigger stakes | At single real people | One among five E |
| --- | --- | --- | --- |
| 10% | +19 ± 3 / +14 ± 3 | +5.6 ± 1.9 / +3.3 ± 1.9 | -5.6 ± 1.1 |
| 25% | +64 ± 3 / +57 ± 3 | +7.3 ± 2.4 / +8.4 ± 2.2 | -18.4 ± 1.3 |
| 50% | +130 ± 4 / +128 ± 4 | +22.3 ± 3.3 / +21.0 ± 3.0 | -78.7 ± 1.9 |
| 100% | +225 ± 6 / +253 ± 6 | +64.1 ± 4.5 / +48.3 ± 4.2 | -299.6 ± 3.1 |

**The toy version** (three-player Leduc, exact, chips a hand; the literature review) shows the same trade: a quarter of whole weak tables wins +0.31 instead of +0.14 from weak players, loses 0.005 among strong ones, and a best responder wins 0.08 instead of 0.03.

## 10. The alternatives, one by one

| Idea | Why it should work | Fits this project? | Complexity | Computing | Possible gain (E unless marked) | Main risk | Cheapest deciding test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A bigger tree, trained by the fast trainer | Moves the bot can't make or can't read are where attackers win most. More of them bring the trained game closer to the real one | Yes. The tree is a setting | Medium, the trainer is the work | About an hour a tree in the lab, $3 to $15 at full size | Section 8 | Needs more training and more memory, also for search | Section 8 |
| Council of opponent models | Against fixed opponents, a move that gains under the right model gains. Needing several different models to agree guards against a wrong one | Yes. It works without memory between hands | Medium, about 800 lines plus tests | About 15 ms a decision | +6 to +59 at weaker tables (M, lab, section 3), +7 to +42 on the full-size file (M) | All models share a blind spot. Someone who knows it can exploit it | The full-size file at tables whose kind was left out, $1 to $3 |
| Robust response in training | Restricted Nash response gives the best trade between winning from a model and staying safe (two players) | Yes, about 500 lines | Low | One training | Gains at weak tables what it loses among strong players (M, section 9) | Easier to exploit | Done: dropped |
| Search in two-player pots | It solves the rest of the hand with exact cards, for a play nobody can beat | Yes, it's built | None for the test | About 20 free hours on 4 cores each | +8.0 ± 2.0 among copies, +4.8 ± 0.7 at the bot tables (M, full size). Among strangers +4.3 ± 1.7 (M, lab) | Its gain at full size among strangers isn't measured yet | Done: X32, it carries over |
| Repair of search in big pots | Today's setting stops far too early | Yes, a setting | Low | 0.4 to 3 s a decision | About +3 at stations, +1 over seven tables, +0.1 among copies | The turn with three or more can't be solved this way | 20 real spots, then a lab match |
| Quick play-outs with our own file as the only model | One step of improvement, with exact cards | Yes | Low | A few ms a decision | **None against strangers** (M, lab): +33 among copies, -6 among strangers, -112 to -143 at average tables | It exploits an opponent who isn't there | Done: dropped |
| Self-play with a network (VRPO, MMPO, Solly) | No card groups or fixed bet menu. Two 2026 papers reach or pass Slumbot from scratch | Partly. Our own ladder failed three-player Leduc | High | $180 to $420 a run at two-player scale, on graphics cards | Unknown with six players | No six-player result anywhere | Three-player Leduc, then a small three-player hold'em, at equal dollars |
| Learned values at the leaves (DeepStack, ReBeL) | Better than fixed play-outs at the end of a search | No | High | Thousands of accelerators in the papers | Unknown | Two-player results only | Not worth one now |
| Several robust files, chosen during play | Four such files nearly doubled the win rate of an equilibrium bot (two-player limit) | Later, if training gets cheap | Medium | One run a file | Unknown | The files overlap | After the council's entry test |
| Other training variants (sampling schemes, predictive updates) | Faster on paper | Mostly already used, or worse with many players | Low | | Under 2 | Wasted time | None needed |
| More training on today's tree | Closer to equilibrium | Nearly used up | None | $12 for 4 times more | +0.65 among strong files | Wasted time | Already answered |
| More card groups | Better reading of hands | Error 0.26 to 0.38 on the turn and river | Low | More memory | Under 1 | Wasted time | Already answered |

Main sources: restricted Nash response (Johanson 2007), data biased response (Johanson 2009), Bard's thesis (2016, chapter 6), implicit modelling (Bard 2013), SPARTA (2019), update equivalence (2023), VRPO (NeurIPS 2026), MMPO (2026, preprint), Solly (NeurIPS 2026), Poker Sharingan (2026, self-reported).

## 11. Process

| Measure | Figure |
| --- | --- |
| Rented machines since 26 November | $173, 91.5 hours, busy 14.0% of the time (2.9% since 13 December) |
| Free lab runs since 2 December | About 4,300 core hours, or $67 of rented time |
| Merged code since 5 December | 9% used by the best agent or its exam, 64% used by nothing yet (my labels) |
| Time from pushing code to green checks | 14 minutes, now 43 |

**What to do about it.** One session a task, handed over by a one-page file. Don't wake an old session: start a fresh one from its file.

## 12. Where the records and the code disagree

| Record | Code |
| --- | --- |
| `runs/s1b/launch/PLAN.md:71`: the faulty search setting must not launch | `tools/s1b_launch/make_config.py:70` still writes it, with no guard |
| `ROADMAP.md:217` and `:2077`: each table gets its own cards, "fixed", with a test | No such setting or test. `tools/compare.py:225` seeds by deal only and pools tables as independent; `tools/battery.py:168` does the same |
| `ROADMAP.md:1684`: the simulator's bots in the arena, "Continues" | Not started |
| `experiments.md`, S0-min 6: new versions get a leaderboard row | Five rows, last changed 2 December |
| `experiments.md`: the 15 December lab launch at 08:10 | The launch log shows about 14:29 |
| `tools/simulate.py:836`: strength is the share of random hands beaten | It's the hand's absolute rank to the power 2.2 |
| `ROADMAP.md` 4.0: opponent reading comes to the owner if strategy is over half of the loss to the bots | Read once, on 3 December: 0.44. The read-rule fix of the same day removed much of the other half. I found no second reading |
| `DATASET.md`: the recorded hands have no stack sizes | Four of the six sites do |

## 13. The roadmap, step by step

Costs and times are estimates. Every paid job has its own cap and deletes its own machine.

**Phase 0. Decide and tidy (24 to 26 December, $0)**

| Step | Needs | Done when |
| --- | --- | --- |
| 0.1 The owner's decisions | | Answers written into `MANAGER.md` |
| 0.2 Read the limp runs that are already going. The paid search test is read (section 2) | | Their registered readings, nothing else |
| 0.3 Park the paused projects | 0.1 | Each leaves a one-page file: where it stands, and what result would restart it. Its session is closed |
| 0.4 Two bug fixes: refuse the faulty search setting, put the table into `compare.py`'s hand seed | 0.1 | A regression test for each. Old runs still replay with the old seed option |

**Phase 1. The faster trainer (26 December to 1 January, $2 to $5)**

| Step | Needs | Done when |
| --- | --- | --- |
| 1.1 The trainer in the real code, with checkpoints, the same file format and a fingerprint that leaves out the time | 0.1 | Kuhn and Leduc reach the known answers. The same seed on one thread gives the same file twice |
| 1.2 The small speed-ups that change nothing (section 7) | 1.1 | Bit-for-bit equal to the version without them |
| 1.3 One full-size run of today's tree on 64 cores, with one minute at 1, 8, 32 and 64 cores first | 1.1 | It ties the 1,024M file (within 2 SE of 0, both seatings) with at least 4 times less computing |
| 1.4 fcpa6, wide-T and BR6 on that file | 1.3 | None wins more than its limit over R+ |

Give up if 1.3 shows under 2 times. Between 2 and 4 times, use it for the lab only.

**Phase 2. New exam and test job (26 December to 2 January, $8 to $18)**

| Step | Needs | Done when |
| --- | --- | --- |
| 2.1 The weak bots in the fast engine, one list of agent names, a place for memory between hands, B0's hands played once and stored | 0.1 | 1,000 pinned bot decisions match Python. The 4,096M reading repeats within 2.5 joint SE |
| 2.2 A table generator with three kinds of players and three seed ranges. Learned players come from recorded files that no agent's model uses | 2.1, decision 8 | Their action shares are printed beside the real ones. No range is copied from the held-out bots |
| 2.3 The pool of strong files: Mark 3, Route L, and at least two **strangers**, trained by the fast trainer on other card tables (about $3 each) | 1.3 | Two strangers within 2 of R+ in strength. Today's thinking step fails against them |
| 2.4 The standing test job: any file in, one scorecard and one ledger line out, with early stopping | 2.1, 2.2 | It repeats a known reading exactly on the same seeds. Under 30 minutes and $2 |
| 2.5 A trial on R+, the 2,048M file, R4 and L4096, plus the known bad versions: only the likeliest move, search with the big-pot fault, today's thinking step | 2.4 | The known bad ones fail, the known good ones pass. It decides nothing about those files |
| 2.6 The outside bot (Poker Sharingan, open licence, smallest file 28 GB) as one more strong opponent | 2.1 | 10,000 hands without an illegal move. Give up after 3 days |

**Phase 3. Two entry tests (23 to 30 December, $1 to $3).** Both passed on 23 December: the council in `../council_full_size/RESULTS.md` (about $2.50), search in section 6 (X32)

| Step | Needs | Done when |
| --- | --- | --- |
| 3.1 The audit's program, unchanged, on R4 on a rented machine: the 13 tables of section 3 with each table's own kind left out, 20,000 hands or more a table, sessions of 300 hands. Two versions side by side: the council as it is, and the one without memory or gate | 0.1 | A table of results with the session as the unit |
| 3.2 Strong opponents: K-3600 (or another file with other card groups), Route L's file, R4 playing only its likeliest move, B0, and the types learned from the professionals. Sessions of 300 and 3,000 hands | 3.1 | The lower 95% bound is above -3 at each |
| 3.3 Players who change: 150 hands of weak play, then the file | 3.1 | The loss after the change is smaller than the gain before it |
| 3.4 Does search beat strangers? X32, section 6: **yes, +4.3 ± 1.7 (lab)**, $0 | Files on other card tables: done | A gain of at least 2 SE from strangers. Otherwise phase 6 is off |

Go on if no table is clearly lost (z below -2), and the average priced gain at single real people is above +4. Stop if one kind is clearly lost twice, on fresh seeds. If the version without memory is within 2 SE of the other, build that one: it's simpler, it keeps no notes on anyone, and the attackers can play it as a fixed strategy.

**Phase 4. Choose the tree, train once (2 to 8 January, $5 to $25)**

| Step | Needs | Done when |
| --- | --- | --- |
| 4.1 The size of each tree, and of the search tables it would need, at 200 card groups | | Every candidate fits a machine we can rent |
| 4.2 The two finalists of section 8, MW and MWI, and today's tree: three free lab trainings each, about an hour a file. Matches among strong files both ways, the weaker tables, fcpa6 and wide-T. **Done on 23 December with four trainings each: MWI**, section 8 | 1.1, 2.4 | One is ahead by 2 SE among strong files or at the weaker tables, and isn't easier to attack. If they tie, take MWI: it's smaller |
| 4.3 One full-size training of the winner, stopped at four checkpoints fixed in advance | 1.4, 4.2 | It passes the new exam |

**Phase 5. The council in the real code (2 to 9 January, $5 to $15)**

| Step | Needs | Done when |
| --- | --- | --- |
| 5.1 Tested code: the models, the agreement rule, a time limit, and its move for every hand at once so the attackers can play it. The gate and the memory only if 3.1 shows that they pay | 2.1, 3 | It plays the prototype's exact moves on 1,000 stored spots. Dealing every hidden card again never changes a move |
| 5.2 Settings chosen on the tuning seeds only | 2.2, 5.1 | Written down before the exam is run |
| 5.3 The stranger test: a fresh session writes a new kind of player without seeing the council | 5.2 | A gain, and no table clearly lost |
| 5.4 The new exam, with sessions of 300 hands | 2.4, 5.3 | It passes question 2 at every kind of player and question 1 as a searcher |

What could still go wrong: all its models share a blind spot (none of them reads anything into bet size), an opponent who knows how it works, and few hands a player in real use.

**Phase 6. Search on the new base (8 to 15 January, $20 to $45, only if step 3.4 passed)**

| Step | Needs | Done when |
| --- | --- | --- |
| 6.1 Quality checks as a standing free test: 20 real spots of each kind, and the card-reading score at every tuning table | | They fail today's known faults |
| 6.2 Four repairs, one at a time: 32,768 to 200,000 iterations in big pots, opponents read by the plain file with a blind share, limps read as limps, turn solves cut at the river card | 6.1 | Each one improves the check it targets |
| 6.3 A lab match: repaired search and the plain file, at three weaker tables, at the average table, and among strangers | 6.2 | The winner is ahead by 2 SE. Otherwise leave big pots to the plain file |
| 6.4 The search tables for the chosen base, then one paid test in the new exam | 4.3, 6.3 | It passes the exam's rule. The base doesn't change after this step starts |

**Phase 7. Put it together (15 to 23 January, $30 to $60).** The best base, search in the pots where it helps, the council on top. Tier 2 of the exam once, then the held-out tables once as a report. If one question fails, ship the best single part.

**Side bet (after 15 January, $0).** Three-player Leduc with the new self-play methods. Stop if it doesn't beat the table solver at equal computing.

**How to tell that the plan is failing**

- The usual time from question to full-size answer is over 36 hours after two weeks.
- The weekly budget buys no decision: halve it.
- Three trees in a row fail the exam: stop, and give the time to the council and to search.

## 14. Where the raw results are

The programs are in `programs/`, the raw outputs in `results.tar.xz` (`RESULTS.txt` lists them), and every program exactly as it was run in `sources_as_run.tar.xz`. `README.md` says how to run them.

| Experiments | Question | Answer in |
| --- | --- | --- |
| X1, X17, X19, X20 | Does practice against weak bots, amateurs or learned people help? | Section 9 |
| X2 to X6, X8, X9, X11, X14 | The opponent reader with one list of players: does it gain, stay quiet among copies, survive a change of style? | Section 3 |
| X7 | Quick play-outs | Section 6 |
| X25 to X27 | What the council's gain is made of, on two files with 200 card groups and two with 10 | Section 3 |
| X32 | Search among strangers and among copies | Section 6: it carries over |
| X28, X30, X31 | A quick thinking step: both seatings, a leak test, an attacker, and strangers with other card groups | Sections 3 and 5 |
| X29 | Council and thinking step combined | Section 3 |
| X10, X12, X13 | Players matched to real shares, B0 and our files at those tables | Sections 3 and 4 |
| X15 | B0's moves behind the gate | Section 3 |
| X16 | Our own file bent to fit the player | Section 3 |
| X18 | Learning real people from recorded hands | Section 4 |
| X20 (council), X24 | The council, and its hard tests | Section 3 |
| X21, X22 | Bigger trees with the fast trainer | Section 8 |
| X23 | The gate over 10,000 recorded Pluribus hands | Section 4 |
| Fast trainer, early and late | How much less computing it needs | Section 7 |
