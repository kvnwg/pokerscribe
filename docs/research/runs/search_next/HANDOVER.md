# Search: where it stands, for whoever takes it up next

24 December 2026, 19:45 UTC. Everything so far cost $0 and used lab files, and nothing is adopted. ± is one standard error, bb/100. **R4 with search on the river sits today's exam. Its result there stands above every page here.**

## Settled

| Question | Answer | Page |
| --- | --- | --- |
| Which settings does search need? | 20% blind guess, and 32,768 rounds in pots of three. The other repairs weren't needed or didn't pass | `README.md` |
| Does search on the river win on our lab files? | Yes: +1.8 ± 0.3 among strangers, +2.2 ± 0.5 among five of the outside bot | `river/RESULTS.md`, `river/AMONG_B.md` |
| Does it on the outside bot's file? | No. It wins among copies only. Even a perfect guess of the others' hands would win 0.2 to 1.3 at the two tables that decide. **Leave it off** | `river/truth/RESULTS.md` |
| Council and river search in one bot? | **Not shown.** At `amateur` a loss of 1 against the council alone isn't ruled out | `both/RESULTS.md` |
| Big pots too? | They win a lot at tables of players who call too much, nothing among strong files. The setting is under a ban until four points are shown on R4 | `river/BAN.md` |

## Open, the most useful first

| Question | How to answer it | Size (estimated) |
| --- | --- | --- |
| **1. Is river search worth anything on R4, and how much would a better guess add?** Do this before anything else below | `river/truth/run.sh` with R4 as `LAB`. The command is at the end of `river/truth/RESULTS.md` | 1 hour, 4 cores, a machine with R4's file. **Since 25 December the base file is `big-tree`. Read on 26 December (`river/truth/BIG_TREE_RESULTS.md`): yes. Today's river search is 1.0 to 2.3 ahead of the plain file at all five tables, 1.04 ± 0.26 among five of the outside bot. The others' true hands would bring 2.5 to 6.3, so a better guess is worth 1 to 5 more** |
| 2. Does a better guess of the others' hands win something? (step 2 of the truth test) | **Answered on 24 December: three readings tried, all fail by far.** The best wins back 0.13 of the 0.9 to 1.6 asked for | `river/better/RESULTS.md` |
| 3. Both together, once more | Only if 1 says yes. Read the plain difference, not my shortcut (`both/RESULTS.md`, last section). The code isn't in main: commit `2cb995e5` on `claude/council-river-1` | 3 to 4 hours, six machines |
| 4. May search on R4's flop use R+'s leaf tables? | `old_tables/run.sh`, never started | a night, one machine |
| 5. Which street brings search's gain, in chips? | `streets/run.sh`, never started. On paper: flop 43%, river 37%, turn 20% (`streets/PAPER.md`) | ten machines |
| 6. Does longer training leave the river less to repair? | `river/LONGER.md`. The training was stopped at 129 of 204.8 million and isn't kept. Question 1 answers it for R4 itself, so it may be dropped | 4 hours, one machine |

## Good to know

- **The truth test is the cheapest instrument for anything about river play.** It needs 20 to 80 times fewer hands than a match for the same error. Try ideas there first.
- **A win among copies of the file says nothing about strangers.** That fooled us once.
- **Paper promises about twice what the chips give.**
- **Give the scripts that were never started new seeds first.** `match/run.sh` (1,316,661), `old_tables/run.sh` (1,316,662) and `streets/run.sh` (1,316,663) name tuning seeds that the bigger tree's check has used since. Used
  here: 1,316,660, 669, 678, 681 to 683 and 685. Used elsewhere: 672 to 676. Search the whole repo before you take one.
- **Read once, by the rule written before.** It cost us "both together", which would have passed on the plainer figure. It was still right.
