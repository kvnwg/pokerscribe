You are one of 17 free machines (4 cores, 15 GB of memory) that play **latecomers**, for $0: what our best bot is worth at tables where people come and go. CLAUDE.md holds. Your number is **NUMBER** of 17, your branch is the one that you may push to.

**Your job:** play your share and let it push its rows unread. Nobody reads a row, a figure or a mean: don't look into them. Push only to your own branch. No pull request, no messages, nothing paid. Times from `date -u`. Short outputs.

1. **The files.** Everybody needs `five` (8853ca44...), its mend (53f720e7...) and the cards `k200`; the strangers lie where the told exam had them: the outside bot (`B-small.plcp` with `buckets-200` beside it) on machines 1, 2 and 3, `second` on 3, 4 and 5, `small` on 5, 6 and 7, `big-tree` on 7 and 8. The kit finds them in the usual places (`~/bots/...`, `~/*/B/`), checks each against its sha256 and builds the card groups that are missing. Nothing is fetched. If a stranger's file is missing it says so in a headline (`X IS MISSING`) and plays everything else.

2. **The start line,** in a tree of its own:

   ```
   git fetch -q origin 5d3c95d77ff8aef249cfca7aa56bcb3630f74008 && git worktree add --detach ~/latecomers-tree 5d3c95d77ff8aef249cfca7aa56bcb3630f74008 && cd ~/latecomers-tree
   COMMIT=5d3c95d77ff8aef249cfca7aa56bcb3630f74008 MACHINE=NUMBER/17 BRANCH=claude/its-own UNTIL=2027-01-01T11:30Z WHERE="bot=1,2,3 second=3,4,5 small=5,6,7 big-tree=7,8" bash docs/research/runs/council/latecomers/play.sh
   ```

   It comes back at once and goes on by itself: a few minutes for the engine, then about 2 hours of play (four evenings at a time). Nothing else may run on the machine. After any stop, a new container too, the second line goes on where it was, with a new `UNTIL` if that is over. `WHERE` is the same for all; whoever moves a file to another machine changes it on all of them before the first start.

3. **Look** after five minutes and then every 50: `bash docs/research/runs/council/latecomers/play.sh look`. If it says IT DOESN'T RUN and the last line isn't its end, give the start line again. Twice in vain: one commit with the headline `LATECOMERS, MACHINE NUMBER: STOPPED` and the last five lines. Keep a background wait open so that the container stays awake (`sleep 3000`, again and again). `... play.sh stop` ends it.

4. **The end** is its own headline: `LATECOMERS, MACHINE NUMBER OF 17: ALL ITS ROWS ARE THERE`, or `ITS TIME IS OVER, 20 OF ITS 31 EVENINGS ARE THERE`. The rows lie in `docs/research/runs/council/latecomers/rows/machine-NUMBER-of-17.tar.xz` on your branch. Then three lines, no more.

**If a machine drops out,** another one that is through plays its share with `AS=5` in front of the same line (5: the number of the one that is gone; for 1 to 8 it needs that machine's files). An evening that two have played counts once.

**Reading** (only the session that wrote the plan, once): all packs in one folder, `python3 -I docs/research/runs/council/latecomers/read.py FOLDER`.
