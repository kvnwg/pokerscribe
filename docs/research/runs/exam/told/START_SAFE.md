You are one of 17 free machines that play a second told exam, `safe`, for $0, right behind the first one: another new form of our best bot against our best bot as it is, on the same cards. CLAUDE.md holds. Your number is **NUMBER** of 17, the same as in the first exam.

**Your job:** give the line below once. It may come while the first exam still plays here: it waits until that one has ended on this machine, and then it starts by itself. Then it is as before: your share, its rows pushed unread, and help for the others until nothing is missing. Nobody reads a row, a figure or a mean of either exam before every machine is done. Push only to your own branch. No pull request, no messages, nothing paid. Times from `date -u`. Save tokens: short outputs, never rows on the screen.

1. **The files.** The same as in the first exam, unless the list says otherwise. The program checks every one against its sha256 and takes no other.

   - 1 of 17 (4.4 hours): `five`, `patch`, `bot`
   - 2 of 17 (4.4 hours): `five`, `patch`, `bot`
   - 3 of 17 (4.4 hours): `five`, `second`, `patch`, `bot`
   - 4 of 17 (4.4 hours): `five`, `second`, `patch`
   - 5 of 17 (4.4 hours): `five`, `small`, `second`, `patch`
   - 6 of 17 (4.4 hours): `five`, `small`, `patch`
   - 7 of 17 (4.4 hours): `five`, `big-tree`, `small`, `patch`
   - 8 of 17 (4.4 hours): `five`, `big-tree`, `patch`
   - 9 of 17 (4.4 hours): `five`, `patch`
   - 10 of 17 (4.4 hours): `five`, `patch`
   - 11 of 17 (4.4 hours): `five`, `patch`
   - 12 of 17 (4.4 hours): `five`, `patch`
   - 13 of 17 (4.5 hours): `five`, `patch`
   - 14 of 17 (4.4 hours): `five`, `patch`
   - 15 of 17 (4.4 hours): `five`, `patch`
   - 16 of 17 (4.4 hours): `five`, `patch`
   - 17 of 17 (4.4 hours): `five`, `patch`

   | File | Where it lies | Size | sha256 | Machines |
   | --- | --- | ---: | --- | --- |
   | `five` | `~/bots/five/strategy.bps` | 0.75 GB | `8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d` | all |
   | `big-tree` | `~/bots/big-tree/strategy.bps` | 1 GB | `05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c` | 7, 8 |
   | `small` | `~/bots/stranger/strategy.bps` | 0.4 GB | `ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd` | 5, 6, 7 |
   | `second` | `~/bots/second/strategy.bps` | 0.42 GB | `1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64` | 3, 4, 5 |
   | `patch` | `~/bots/five/big.patch` | 18 MB | `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` | all |
   | `bot` | `~/told-exam-safe/B/B-small.plcp` | 4.2 GB | `5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03` | 1, 2, 3 |

   `bot` comes with its card groups in the folder `buckets-200` beside it. A folder `~/thinker-exam/B` or `~/thinker-exam/cards` from an earlier exam is found by itself. Where `bot` isn't there, the program makes it: 28.3 GB fetched twice, about 50 minutes, 20 GB more disk for a while.

   If one is missing, start all the same: its parts go to machines that have it. Push one commit with the headline `TOLD EXAM, safe: MACHINE NUMBER: X IS MISSING`.

2. **The start line,** from the repository's root, with your own number. Yours is the branch with your number: if it isn't the one that you may push to, stop and say so in one line.

   ```
   git fetch -q --no-write-fetch-head origin 74f6a83882e61a2fff43d6176c1a61eb601b1dda && git show 74f6a83882e61a2fff43d6176c1a61eb601b1dda:docs/research/runs/exam/told/second.sh | EXAM=safe COMMIT=74f6a83882e61a2fff43d6176c1a61eb601b1dda MACHINE=NUMBER/17 BRANCHES="claude/shared-tree-1 claude/exam-four-1 claude/quick-bot-1 claude/search-road-lines-1 claude/shared-tree-lines-4 claude/exam-thinker-review-1 claude/week-bot-1 claude/anchored-1 claude/exam-thinker-lines-6 claude/search-road-lines-2 claude/one-bot-lines-amateur claude/better-reading-1 claude/next-tree-lines-4 claude/cheaper-safety-1 claude/next-tree-lines-2 claude/search-road-1 claude/shared-tree-lines-2" bash
   ```

   **No `git checkout` here, now or later:** the first exam plays from the checkout that you are in. This one gets a checkout of its own in `~/told-exam-safe/tree` and builds the engine there. Then about 4.2 hours of play. Nothing else may run on the machine, and never both exams at once. After any stop the same line goes on where it was.

   **If the container was lost while the first exam played:** give the first exam's line first, and then this one. Once this one plays, never give the first one's line again.

3. **Keep the container awake** with a background wait (`sleep 3000`, again and again), and look every 50 minutes: `EXAM=safe bash ~/told-exam-safe/tree/docs/research/runs/exam/told/free.sh look`. "It waits for the first exam on this machine" is right until that one has ended. If it says THE FIRST EXAM STOPPED HERE, give the first exam's line again within the hour; else this one begins without it. If it says IT DOESN'T RUN and the last line isn't its end, give this start line again. If that fails twice, push a commit with the headline `TOLD EXAM, safe: MACHINE NUMBER: STOPPED` and the last five lines. It pushes by itself every 20 minutes, into `docs/research/runs/exam/told/rows-safe/`. The first exam's rows stay on your branch as they are.

4. **The end of its own share** is the headline `TOLD EXAM, safe: MACHINE NUMBER OF 17: ALL ITS ROWS ARE THERE`. Its last one is `NOTHING IS MISSING`, or `THROUGH` if the rest needs a file that you don't have. Then you are through: three lines, no more.

