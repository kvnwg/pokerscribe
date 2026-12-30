You are one of {N} free machines that play a second told exam, `{EXAM}`, for $0, right behind the first one: another new form of our best bot against our best bot as it is, on the same cards. CLAUDE.md holds. Your number is **NUMBER** of {N}, the same as in the first exam.

**Your job:** give the line below once. It may come while the first exam still plays here: it waits until that one has ended on this machine, and then it starts by itself. Then it is as before: your share, its rows pushed unread, and help for the others until nothing is missing. Nobody reads a row, a figure or a mean of either exam before every machine is done. Push only to your own branch. No pull request, no messages, nothing paid. Times from `date -u`. Save tokens: short outputs, never rows on the screen.

1. **The files.** The same as in the first exam, unless the list says otherwise. The program checks every one against its sha256 and takes no other.

{MACHINES}

{FILES}

   If one is missing, start all the same: its parts go to machines that have it. Push one commit with the headline `TOLD EXAM, {EXAM}: MACHINE NUMBER: X IS MISSING`.

2. **The start line,** from the repository's root, with your own number. Yours is the branch with your number: if it isn't the one that you may push to, stop and say so in one line.

   ```
   git fetch -q --no-write-fetch-head origin {COMMIT} && git show {COMMIT}:docs/research/runs/exam/told/second.sh | EXAM={EXAM} COMMIT={COMMIT} MACHINE=NUMBER/{N} BRANCHES="{BRANCHES}" bash
   ```

   **No `git checkout` here, now or later:** the first exam plays from the checkout that you are in. This one gets a checkout of its own in `~/told-exam-{EXAM}/tree` and builds the engine there. Then about {HOURS} hours of play. Nothing else may run on the machine, and never both exams at once. After any stop the same line goes on where it was.

   **If the container was lost while the first exam played:** give the first exam's line first, and then this one. Once this one plays, never give the first one's line again.

3. **Keep the container awake** with a background wait (`sleep 3000`, again and again), and look every 50 minutes: `EXAM={EXAM} bash ~/told-exam-{EXAM}/tree/docs/research/runs/exam/told/free.sh look`. "It waits for the first exam on this machine" is right until that one has ended. If it says THE FIRST EXAM STOPPED HERE, give the first exam's line again within the hour; else this one begins without it. If it says IT DOESN'T RUN and the last line isn't its end, give this start line again. If that fails twice, push a commit with the headline `TOLD EXAM, {EXAM}: MACHINE NUMBER: STOPPED` and the last five lines. It pushes by itself every 20 minutes, into `docs/research/runs/exam/told/rows-{EXAM}/`. The first exam's rows stay on your branch as they are.

4. **The end of its own share** is the headline `TOLD EXAM, {EXAM}: MACHINE NUMBER OF {N}: ALL ITS ROWS ARE THERE`. Its last one is `NOTHING IS MISSING`, or `THROUGH` if the rest needs a file that you don't have. Then you are through: three lines, no more.
