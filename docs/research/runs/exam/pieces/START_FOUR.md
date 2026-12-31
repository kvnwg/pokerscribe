You are one of 17 free machines that play the pieces' exam, for $0: our best bot with every piece that has passed its own test, against our best bot as it is. CLAUDE.md holds. Your number is **NUMBER** of 17.

**Your job:** play your share, push its rows unread, and then help the others until nothing is missing. Nobody reads a row, a figure or a mean before every machine is done: don't look into them. Push only to your own branch. No pull request, no messages, nothing paid. Times from `date -u`. Save tokens: short outputs, never rows on the screen.

1. **The files.** Your machine needs those that stand behind your number. The program checks every one against its sha256 and takes no other, not even another form of the same file with the same numbers.

   - 1 of 17 (6.0 hours): `five`, `patch`, `bot`, `near`, `elder`, `other`, `coarse`
   - 2 of 17 (6.1 hours): `five`, `second`, `patch`, `bot`, `near`, `elder`, `other`, `coarse`
   - 3 of 17 (6.1 hours): `five`, `small`, `second`, `patch`, `near`, `elder`, `other`, `coarse`
   - 4 of 17 (6.1 hours): `five`, `small`, `patch`, `near`, `elder`, `other`, `coarse`
   - 5 of 17 (5.9 hours): `five`, `small`, `patch`, `near`, `elder`, `other`, `coarse`
   - 6 of 17 (6.2 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 7 of 17 (6.2 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 8 of 17 (6.2 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 9 of 17 (6.0 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 10 of 17 (6.0 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 11 of 17 (6.2 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 12 of 17 (5.9 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 13 of 17 (5.9 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 14 of 17 (6.0 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 15 of 17 (6.1 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 16 of 17 (6.2 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`
   - 17 of 17 (6.2 hours): `five`, `patch`, `near`, `elder`, `other`, `coarse`

   | File | Where it lies | Size | sha256 | Machines |
   | --- | --- | ---: | --- | --- |
   | `five` | `~/bots/five/strategy.bps` | 0.75 GB | `8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d` | all |
   | `small` | `~/bots/stranger/strategy.bps` | 0.4 GB | `ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd` | 3, 4, 5 |
   | `second` | `~/bots/second/strategy.bps` | 0.42 GB | `1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64` | 2, 3 |
   | `patch` | `~/bots/five/big.patch` | 18 MB | `53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b` | all |
   | `bot` | `~/pieces-exam/B/B-small.plcp` | 4.2 GB | `5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03` | 1, 2 |
   | `near` | `~/bots/near/strategy.bps` | 0.23 GB | `6553e8b360dfb674a0fe019c60f9fe3634ec10a98ce3d149fbf0e708b14c7cb3` | all |
   | `elder` | `~/bots/elder/strategy.bps` | 0.18 GB | `83112ee50b1b970311e49048d2976e182406d04ba4098a1490696bb9e4d39c3a` | all |
   | `other` | `~/bots/other/strategy.bps` | 0.05 GB | `c6b5b8c682fc57dd1550cd9119ddf3fc95cde37bfeaac6141751d6f6f732432b` | all |
   | `coarse` | `~/bots/coarse/strategy.bps` | 0.12 GB | `2b9a8acfe312dd856d0a15c2550d8666623b7ccfb82a164a6f2558e04411344c` | all |

   `bot` comes with its card groups in the folder `buckets-200` beside it. A folder `~/thinker-exam/B` or `~/thinker-exam/cards` from an earlier exam is found by itself. Where `bot` isn't there, the program makes it: 28.3 GB fetched twice, about 50 minutes, 20 GB more disk for a while.

   If one is missing, start all the same: its parts go to machines that have it, and nothing stops. Push one commit with the headline `PIECES' EXAM, MACHINE NUMBER: X IS MISSING`. If the file comes later, give the start line again. If the start line itself says `NOT STARTED` and names a file, that file is another one or another form of it: move it away, and it is missing like any other.

2. **The start line,** from the repository's root, with your own number. All branches stand in it, in the order of the numbers, and yours is the one with your number: if it isn't the branch that you may push to, stop and say so in one line.

   ```
   git fetch -q origin 5f581d9482a14d02984ba8d39b590460c39dcae1 && git checkout -q --detach 5f581d9482a14d02984ba8d39b590460c39dcae1 && COMMIT=5f581d9482a14d02984ba8d39b590460c39dcae1 MACHINE=NUMBER/17 BRANCHES="claude/exam-four-1 claude/shared-tree-1 claude/cheaper-safety-1 claude/next-tree-lines-2 claude/big-pots-1 claude/exam-thinker-lines-6 claude/one-bot-lines-amateur claude/better-reading-1 claude/exam-thinker-review-1 claude/quick-bot-1 claude/search-road-lines-1 claude/search-road-lines-2 claude/week-bot-1 claude/anchored-1 claude/shared-tree-lines-2 claude/shared-tree-lines-4 claude/search-road-1" bash docs/research/runs/exam/pieces/free.sh
   ```

   It comes back at once and goes on by itself: 20 to 30 minutes for the engine and the card tables, then about 6.0 hours of play. Nothing else may run on the machine. Your branch may hold older work: it stays in the history, and the tree becomes the exam's commit to the letter. So **never merge this branch into another one**; the rows are fetched from it. After any stop, a new container too, the same line goes on where it was: what lies in `~/pieces-exam` or was pushed isn't played again.

3. **It pushes by itself,** every 20 minutes and before every piece that it takes from somebody else, into `docs/research/runs/exam/pieces/rows/`. Keep a background wait open so that the container stays awake (`sleep 3000`, again and again), and look every 50 minutes: `bash docs/research/runs/exam/pieces/free.sh look`. If it says IT DOESN'T RUN and the last line isn't its end, give the start line again. If that fails twice, push a commit with the headline `PIECES' EXAM, MACHINE NUMBER: STOPPED` and the last five lines. A program that crashes ends nothing: the other pieces go on, it is tried once more at the end, and if it dies again the headline says `A PART CRASHED` and which. Leave it at that. If the last line says `NOT PUSHED`, the rows are only on this machine: keep the container awake and give the start line again.

4. **The end of its own share** is the headline `PIECES' EXAM, MACHINE NUMBER OF 17: ALL ITS ROWS ARE THERE`. It writes and pushes that itself. Then it helps: it looks at all branches, takes from whoever is furthest behind the pieces that they would reach last, and stops by itself. Its last headline is `NOTHING IS MISSING`, or `THROUGH` if the rest needs a file that you don't have. Then you are through: three lines, no more.

