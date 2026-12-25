# The outside bot's file B against single real people, alone and with the safer council ($0)

**This page was written on 25 December 2026, before the first counted hand.** It decides nothing and adopts nothing. It is there for the owner's choice of what we field.

**The question.** What does B win from single real people, alone and with today's safer council? The same was read for a lab file of ours (`../../../council/folk/README.md`): alone +11.2 ± 2.2 bb/100, with the safer council +30.1 ± 2.2.
B0, the old rule engine, wins +45.7 ± 2.2 at the same tables. But that lab file knows limps from the small blind only, and real people limp a lot. B knows limps from every seat. So B is the fair one to ask.

## What is played

| | |
| --- | --- |
| **Tables** | `folk play`, seed 1,317,844, sessions 0 to 999, 300 hands each: the very same tables as B0's and the lab file's. Five invented people at each, made from real ones (`engine/crates/folk`). Only the tuning people. The sealed ones stay shut |
| **B alone** | `plcp:B?tables=DIR` |
| **B with the safer council** | `council:plcp:B?tables=DIR&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5`, the frozen words (`../../../council/FROZEN_PAYS.md`) |
| **`tag`** | A simple tight player, as a check: it must win **+27.2 ± 1.8**, as before. If not, the tables aren't the same and nothing here counts |

All three play in the same seat, on the same cards, against the same five people.

**Read once, when all 1,000 sessions have played:** what each wins, and the council's gain by session, with one standard error. The size is fixed.

**Tried on the timing seed 1,317,845, never counted:** 8 sessions took 20 seconds, so 1,000 take about 42 minutes. The short words of the council (`salt=1&home=seat&pays=0.06&credit=7.5`) play the same as the long ones, no session differs.

## What it can't show

- **What B wins from people who know it.** These people don't adapt to anybody.
- **Other tables.** These are the tuning people. The sealed ones will judge the council's next version, once.

## The build

`claude/outside-small-1` (it reads the small copy of B, `../../SMALL.md`) with `claude/gifted-hypatia-gvgjrh` at d5c49f3a merged in, which brings `folk`. Nothing in either was changed: `folk play` takes its agents by the names of `search::agents`, and `plcp:` and `council:plcp:` are among them. It is never pushed.

```bash
folk play --agent "plcp:B?tables=DIR,council:plcp:B?tables=DIR&map=1&...,tag" --seed 1317844 --sessions 1000 --hands 300 --threads 4
```
