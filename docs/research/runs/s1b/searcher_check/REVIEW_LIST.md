# For the reviews (safeguard 4)

| Review | Read | Verdict | Answered in |
| --- | --- | --- | --- |
| `REVIEW.md` (PR #310) | `5ae04f9`, the plan for R+ | not ready, 8 findings | `PLAN.md`, "The four safeguards" |
| `REVIEW_2.md` (PR #312) | `0529378`, the plan for R4 in two runs | ready after named fixes, 7 findings, no blocker | the same |

No third review is planned: the manager checks the second one's fixes. Where to look, finding by finding:

| # | Where | How to see it |
| --- | --- | --- |
| 1 | `cloud-s1b-sc-leaf.env.example` (`DELETE_WHEN_FINISHED=false`); `LAUNCH.md`, "`leaf`" | `python3 review_2/self_delete.py`, the `false` rows; `tools/cloud/control.py`, `recover` |
| 2 | `PLAN.md`, "In short" and "What a gain on R+ says about R4" | `python3 ways.py` |
| 3 | `leaf_build.values`, `prepare.table_checks`, `prepare.sources` | `python3 review_2/stop_blind_spots.py` (the review's own, unchanged): one `table ready`, five `STOP`. The lanes: `dry_run/lanes.txt` |
| 4 | `strength-r4.json`, `exploiters-r4.json`, `strength-rplus.json`; `read.followed`, `rule`'s `next` | `python3 run_cost.py strength-r4.json exploiters-r4.json strength-rplus.json` |
| 5 | `PLAN.md`, "Cost" | |
| 6 | `PLAN.md`, "What each size can see"; `prepare.result` | |
| 7 | `run_cost.py`; `prepare.settings`; `LAUNCH.md`, the table under "`leaf`" | |

**Code that changed beyond the findings' own wording**, all of it to serve finding 4 and the choice between the ways:

- `tools/s1b_sc/job.py`: a phase names its base, and only the exploiters' phase has the anchor. (B)'s phase plays 14 of the
  judged run's shards of S again.
- `tools/s1b_sc/read.py`: `judged_units`, the first review's version put back; `followed`, which reads two runs as one; the
  rule's text for a gain without exploiter readings. No bar, step or size changed.
- `tools/s1b_sc/make_config.py`: four phases; the lab's sizes are a field of `lab.json`.
- `lab.sh` and `dry_run/old_shards.py`: both ways end to end on lab files.
