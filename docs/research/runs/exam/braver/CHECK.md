# The braver exam, checked from outside before it is played

First finding, 30 December 2026. The rest follows on this page. Read at `claude/braver-exam-1`, 4f102a235 and c677ac5f9.

**PROBLEM: the bigger stranger can sit there in two forms, and then the night has no verdict.** Easy to cure before the start.

- The start text and `settings.json` name `second` as `d6ae6db9...`, 5.9 GB. The exams before (`C`, `D`, `five`) all sat its small form, `1bfd3fde...`, 0.4 GB (`git grep -n 1bfd3fde -- docs`).
- The kit takes both without a word (`ready` in `../thinker/kit/kit.py`: `right = [sha256] + small_forms(name)`). The reader takes only one of them in all rows.
- Tried with practice rows and three machines of nine, machine 2 with the small form, 1 and 3 with the big one. All three push `ALL ITS ROWS ARE THERE`, and second shares too. Then `braver.py collect` stops: `alone-second-1... was played with something else than the pieces before it. Nothing is mixed`. If no part is shared by the two, `read` says it instead: `No verdict ... second: rows of 1bfd3fde and d6ae6db9`.
- Machines 1 to 4 can meet it (2 to 4 in their own share, 1 in its second share). Their hours at that stranger would have to be played again.

**Cure:** one form, named in `settings.json` before the words are chosen, and the right size in the start text. The small one is what the machines of the last exams had. The kit should then take no other for this exam.
