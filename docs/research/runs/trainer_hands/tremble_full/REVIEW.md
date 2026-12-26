# The independent review of this kit (25 December 2026, 11:10 UTC)

A fresh session read the plan and the code, given nothing else, and changed nothing. **Its word: launch after the fixes, if the free check says yes.** It looked first for anything that wastes the money, then for anything that makes the result misleading.

| Its finding | What came of it |
| --- | --- |
| 1. If the training runs into its time limit, the last small results go up after two big uploads and can miss the cap (minute 222 to 233 of 221 to 231) | **Done.** All training ends at minute 170, not 175. Then the last results are up by about minute 215 even at 65 MB/s. `LAUNCH.md` says: no `cleanup` before `result` has said its last word |
| 2. A match takes 2 to 2.3 GB, not 0.8. So only about 32 of 64 processes fit, and the matches take twice as long | **Done.** Each process plays on two threads: 32 of them fill the 64 cores. The result is the same to the last digit (checked on 6,000 deals), and the memory is priced as measured |
| 3. The hand was only checked after 12 minutes of training, and the machine would have tried three times more: $2.75 | **Done.** The trainer is killed at its first line, before it trains |
| 4. `LAUNCH.md` didn't ask for the owner's yes | **Done**, with the sentence that he has to hear |
| 5. The free check's page on this branch is an old copy | **Done:** `LAUNCH.md` asks for that branch on main too |
| 6. The plain form's price may grow with training, and the free check reads one length only (suspected) | **On the page** (part 4). And `result` asks for the manager's word if the file gets clearly worse among `big-tree` from the first file to the last. A free lab looks at it too (`grows/README.md`) |
| 7. A file cut short was still "for the exam", however short | **Done:** under 90% of the rounds `result` says `NO EXAM before the manager has seen this` |
| 8. Step 0's example could be copied as it stood, with the wrong hand | **Done:** `FORM` and `CHANCE` stand there now, and step 2 prints the hand that it launches with |
| 9. GitHub doesn't run this kit's tests, and two of them broke after step 0 | **Done:** they don't break any more, and `LAUNCH.md`, step 1, runs them by hand |
| 10. One speed was the floor for two different clocks | **Done:** 160,000 for the first stretch, which has no saves in it, and 140,000 for the later ones |
| 11. Times and prices that didn't add up | **Done** |
| 12. The stops fire only at about -2.0 and -1.25, and the curve against R4 was played on other deals | **On the page** (part 2) |

**What it checked and found right:** the training's settings equal those of `big-tree`'s launch but for the seed and the hand; no extra random number is drawn without the hand; the hand is set again after every restart; seats and signs in the stops and in `result`; all three files play the same deals; the seeds overlap nothing; the disk fits narrowly (498.4 of 500 GB); the cap, the budget stop and the restarts.

**What changed after it, unseen by it:** the fixes above. They have tests, and the dry run was done again with them (`dry_run/README.md`).
