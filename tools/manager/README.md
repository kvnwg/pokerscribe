# The manager's own programs

The manager session steers the helper sessions, merges their work and keeps the clock. It runs in a cloud container, and a container can be replaced without a word: on 26 December 2026, 11:19 UTC, everything outside the repository was gone, these programs included, and it took 20 minutes to write them again. So they live here now.

They read and write only this repository, through `git` and `gh api`. What they remember (what was seen, what has rung) lies outside the repository, in `~/.pokerscribe-manager` (`MANAGER_STATE` names another folder).

| Program | What it does |
| --- | --- |
| `watch.sh` | Every 3 minutes: a new pull request, a failed check, work that is ready with nobody on it (`tools/waiting.py --short`), and the clock's rings (`rings.txt` in the state folder, one `HH:MM text` a line, UTC). It ends as soon as one of them comes, which wakes the manager, or after 105 minutes |
| `branchwatch.sh SECONDS` | Looks at every `claude/` branch. It ends when a helper has written a headline that matters (a question, a request, READY, PASSED, FAILED, an answer). Rows committed unread are only listed |
| `merger.sh PR...` | Squash-merges each pull request once every check of its newest commit is green. It stops at a failed check or a conflict |
| `join.sh FROM TO [PATHS]` | Joins what a helper's branch changed between two commits into the checkout, three ways, and names the clashes |

**After a container was replaced:** start `watch.sh` and `branchwatch.sh 60` in the background with a time limit of two hours, and start each again whenever it ends. Write the day's rings into `rings.txt`. Then look at `docs/research/MANAGER.md`.
