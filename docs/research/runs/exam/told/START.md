You are one of {N} free machines that play the told exam, for $0: new forms of our best bot (the careful council B is in it since 30 December) against our best bot as it is. One of them is told that nobody else at the table is one of ours. CLAUDE.md holds. Your number is **NUMBER** of {N}.

**Your job:** play your share, push its rows unread, and then help the others until nothing is missing. Nobody reads a row, a figure or a mean before every machine is done: don't look into them. Push only to your own branch. No pull request, no messages, nothing paid. Times from `date -u`. Save tokens: short outputs, never rows on the screen.

1. **The files.** Your machine needs those that stand behind your number. The program checks every one against its sha256 and takes no other, not even another form of the same file with the same numbers.

{MACHINES}

{FILES}

   If one is missing, start all the same: its parts go to machines that have it, and nothing stops. Push one commit with the headline `TOLD EXAM, MACHINE NUMBER: X IS MISSING`. If the file comes later, give the start line again. If the start line itself says `NOT STARTED` and names a file, that file is another one or another form of it: move it away, and it is missing like any other.

2. **The start line,** from the repository's root, with your own number. All branches stand in it, in the order of the numbers, and yours is the one with your number: if it isn't the branch that you may push to, stop and say so in one line.

   ```
   git fetch -q origin {COMMIT} && git checkout -q --detach {COMMIT} && COMMIT={COMMIT} MACHINE=NUMBER/{N} BRANCHES="{BRANCHES}" bash docs/research/runs/exam/told/free.sh
   ```

   It comes back at once and goes on by itself: 20 to 30 minutes for the engine and the card tables, then about {HOURS} hours of play. Nothing else may run on the machine. Your branch may hold older work: it stays in the history, and the tree becomes the exam's commit to the letter. So **never merge this branch into another one**; the rows are fetched from it. After any stop, a new container too, the same line goes on where it was: what lies in `~/told-exam` or was pushed isn't played again.

3. **It pushes by itself,** every 20 minutes and before every piece that it takes from somebody else, into `docs/research/runs/exam/told/rows/`. Keep a background wait open so that the container stays awake (`sleep 3000`, again and again), and look every 50 minutes: `bash docs/research/runs/exam/told/free.sh look`. If it says IT DOESN'T RUN and the last line isn't its end, give the start line again. If that fails twice, push a commit with the headline `TOLD EXAM, MACHINE NUMBER: STOPPED` and the last five lines. A program that crashes ends nothing: the other pieces go on, it is tried once more at the end, and if it dies again the headline says `A PART CRASHED` and which. Leave it at that. If the last line says `NOT PUSHED`, the rows are only on this machine: keep the container awake and give the start line again.

4. **The end of its own share** is the headline `TOLD EXAM, MACHINE NUMBER OF {N}: ALL ITS ROWS ARE THERE`. It writes and pushes that itself. Then it helps: it looks at all branches, takes from whoever is furthest behind the pieces that they would reach last, and stops by itself. Its last headline is `NOTHING IS MISSING`, or `THROUGH` if the rest needs a file that you don't have. Then you are through: three lines, no more.
