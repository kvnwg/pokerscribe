# What planning ahead gives a clever cheat

**Status, 30 December 2026, 16:38 UTC: the plan and the rule, before the first counted hand.** Planning ahead goes on ([PLANNING_BUILD.md](PLANNING_BUILD.md): +33.1 ± 2.5 more than B at the lab's weak tables), so this question, parked by the manager until then, is open. $0, lab files, this machine.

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

**What this can't say:** the real file, one of ours among weak players, the whole bot with its thinking. Those are the exam's, on free machines.
