# The queue: free machines take their next job by themselves (from 1 January 2027, $0)

**Like you're five:** we have seventeen borrowed computers. Until now each of them waited until the manager woke up and gave it the next job. Now there is one list on the wall. Whoever is done looks at the list and takes the next job with their number on it.

- **The list** is [`jobs.txt`](jobs.txt) on the manager's branch. Every machine reads it anew before every job, so a job that is added at night is played at night.
- **The program** is [`queue.sh`](queue.sh); how a line of the list is written stands at its head. It works in a folder of its own (`~/queue`) and never touches the machine's checkout.
- **A job** is a script at one exact commit, a small script from [`jobs/`](jobs) beside the list, or a whole kit that starts by itself and pushes its own rows.
- **A page before the flop** ([`../book/REAL.md`](../book/REAL.md)) may leave the machine that made it only as a locked copy and only with the owner's yes: [`jobs/page.sh`](jobs/page.sh) refuses without the line in `../book/STORED.md`. No key is sent: every machine makes it from the bytes of our own strategy file, which only our machines hold. Test: `tools/council/tests/test_page.py`.
- **Nobody reads rows here.** They go to the machine's own branch, unread (`rows/ID-N.tar.xz`), and are read once by whoever the job's plan names.
- **What goes wrong** is tried once more after the others. Then the machine's branch says `FAILED TWICE` and it goes on.
- **Test:** `tools/council/tests/test_queue.py`, a little repository with good jobs, a broken one, one that works the second time, a kit, a stop in the middle and the end of the list.

## For a machine: the start text

Your number is N, your branch is BRANCH (numbers and branches are those of the exam before). From the repository's root:

```
git fetch -q origin COMMIT && git show COMMIT:docs/research/runs/queue/queue.sh > ~/queue.sh && MACHINE=N BRANCH=BRANCH AFTER='tail -n 1 ~/pieces-exam/steps.txt | grep -q "ALL IS PUSHED"' bash ~/queue.sh
```

It comes back at once, waits until the exam is through on your machine (helping included), and then works off the list. Nothing else may run there.

Machine 18 is `claude/next-tree-lines-4`, which sat in no exam and played [`BRAKE.md`](../lean_on_several/BRAKE.md): the same line without `AFTER`, once its twelve blocks are there.

1. Keep a background wait open so that the container stays awake (`sleep 3000`, again and again) and look every 50 minutes: `bash ~/queue.sh look`. If it says IT DOESN'T RUN, give the start line again. If that fails twice, push a commit with the headline `QUEUE, MACHINE N: STOPPED` and the last five lines.
2. Don't look into rows, don't merge your branch into another one, no pull request, no messages, nothing paid.
3. You are through when it says THE QUEUE HAS ENDED: three lines, no more.

## For whoever makes a job

- **A script that stays in front** (best): it finds its files by their sha256, plays, and leaves everything in `$OUT`. It gets `N`, the machine's number, and `BRANCH`. Exit code 0 only if everything is there. Started again it begins anew.
- **A kit that starts detached:** the same start line must go on after a stop, `SCRIPT look` (called with the same X=Y words as the start) must say `It runs` at the start of a line while it does, and `ALL ITS ROWS ARE THERE` (or BLOCKS) once it is through. It pushes to `BRANCH` itself.
- Nothing may need an answer, a key or money. Every file is checked by its sha256, and a few practice hands with a known check number come before the first counted one.
