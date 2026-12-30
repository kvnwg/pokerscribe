# What planning ahead gives a clever cheat

**Status, 30 December 2026, 17:20 UTC: STOPPED UNREAD.** With all 1,326 hands asked, one session of 100 deals takes about seven minutes on this machine: too slow for today. The question goes on, by the manager's order, with a sample of his hands on the real files, on fourteen free machines: `docs/research/runs/council/rest/planning_cheat_real/`. One cell of eighteen was played here (400 deals, the perfect cheat); nobody has read it and it isn't used. The kit below was tried from start to push and isn't started. The plan and the rule were written at 16:38 UTC, before the first counted hand.

**The question.** Somebody pretends to be a bad player until our council opens, and then plays as well as he can. B that plans ahead (`ahead=12:2`) stays in more hands and makes bigger pots. Does that make the trick pay more?

## How it is measured

Everything as in [fifth_cheat.md](fifth_cheat.md): the same three cheats (perfect, wild, clever), the same attacker `trap-all`, the same tables (one of ours among four of the other file, one among four plain files of ours, five of ours), **the same deals** (seeds 1,321,761, 1,321,762 and 1,321,766; 12 sessions of 100 deals at each table with one of ours, 8 at five of ours). So B's strikes are the ones already played, and only the new form is played. B's figures are therefore known before; the new form's aren't.

- **g:** what he wins a hand with the council open less what he wins from our plain file there, account set aside.
- **An evening:** g times the share of the hands in which he strikes, by the account's own rule ([price.py](fifth_cheat/price.py)): 10.5% at B's price.
- **He knows our moves with planning, too:** `trap-all` asks the council itself what it plays with each hand.

## The rule (the manager's for the fifth plan, unchanged)

1. **One of ours at the table:** an evening gives him at most **5 bb/100, upper end included** (1.96 errors), and at most **2 more than from B** at 0.19, by the middle figure. For each of the six boxes.
2. **Five of ours:** at most **2 more than from B**, one error included.
3. **If it fails only by its price:** the lowest `pays=` of 0.21, 0.23, 0.25, 0.28, 0.30, 0.38, 0.45 at which it holds, by count from the same rows. Then what that price costs at the weak tables, played on the shares' own cards. It goes on at that price if it is still ahead of B by 10 bb/100 and 2.5 errors in the mean of the folk and the exam's three.
4. It is read once, when all strikes are played. No first look this time: the last page needed one only because it had started too small.

## The same on the real files, on free machines (written 17:12 UTC, before any counted hand)

Here the lab's answer takes about four hours: a council that plans ahead thinks about one second a hand. Six free machines with the real files give a better one in 90 minutes. It is the told cheat's kit with one switch: `five`, one of ours among four of `small` and among four of `second`, the three cheats, B and B with `ahead=12:2`, 100 deals a session, new seeds (1,321,770 and 1,321,771; its small check beside weak players 1,321,772 and 1,321,773).

`COMMIT=81862d31e487aad431f1ebde9c75ae3003d39dfc MACHINE=1/6 STRANGERS="small second" BRANCH=claude/my-own bash docs/research/runs/council/rest/planning_cheat/free.sh`

- **Needs** the four files of the told cheat's kit (`five`, `small`, `second` in their small forms; not `big-tree`), 4 cores, 15 GB. `MINUTES=70` by itself. Packs come unread to `planning_cheat/rows/` on the machine's branch. Tried from start to push on lab files (practice cards).
- **Rule 1 and 3 above hold for its six boxes too,** with B's share of 10.5%. It is read once, when all six are whole: `python3 planning_cheat/read.py real FOLDER EVENINGS`. **The real files decide**; the lab's strikes on this machine go on and stand beside, with five of ours (rule 2), which the kit doesn't play.
- **What it can tell:** about 40 sessions, 2,000 deals a box: "more" to about ± 1 bb/100 an evening, the upper end about 2 above the middle.

**What this can't say:** one of ours among weak players (the kit's check there is a warning at most), the whole bot with its thinking. Those are the exam's, on free machines.
