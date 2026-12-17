# Route L's final run: the independent review (safeguard 4)

A fresh session's review of the final reading and the leaf build (`LAUNCH_FINAL.md`, cap $30 to
about $38, one c4a-highcpu-64 Spot machine, 700 GB disk), for the manager's brief of 17 Dec 2026
(`../PLAN.md` section 9, safeguard 4). Reviewed at main `c79d8934` (#278).

Read: `../PLAN.md` sections 4, 6, 7, 9, 11 and 12; `tools/s1b_bp2/final.py`, `make_config.py`,
`tests/test_final.py`, `job.py` and `read.py` (both frozen); the four `final-l*.json`;
`cloud-s1b-bp2-final.env.example`; `LAUNCH_FINAL.md`; `dry_run_final/README.md`; the leaf build
(`engine/crates/search`: the `leaf` command, `leaf_job.rs`, `table_leaf.rs`); `tools/cloud`
(supervisor, control, settings); `docs/research/seeds.json`; `docs/research/MANAGER.md` for A0's
outcome. Nothing but this file was added or changed.

## Checks run here ($0)

| Check | Result |
| --- | --- |
| `python3 -m pytest -q tools/s1b_bp2/tests` | all 153 passed |
| `python3 -m pytest -q -rs tools/cloud/tests` | all passed |
| `cargo test --release -p search --lib -- leaf table_leaf` (in `engine/`) | 9 passed |
| `cargo test --release -p search --test merged_graph --test table_leaf` | 3 and 3 passed |
| The brief's step 1 sources check on the four configs | `engine True python True` for each |
| sha256 of `tools/s1b_bp2/job.py`, `read.py`, `tools/s1b_r0s/job.py`, `tools/s1b_b/job.py` and `tools/compare.py` against Route L's pinned values (`route-l.json`) | all equal: the frozen files are Route L's |
| `git diff` of `engine/` between Route L's commit (`66f9e0b`) and main | #276 only (cfr's focused traversal, off by default; search's `multi`, `six`, `seat6`); nothing the reading or the leaf build runs |

## Findings

B blocks the launch as briefed; S should be fixed before the launch; M is minor.

| Id | Where | What is wrong | Failure scenario | Suggested fix |
| --- | --- | --- | --- | --- |
| B1 | `LAUNCH_FINAL.md:37-53` and step 0 (`:117-123`); `tools/cloud/supervisor.py:1160-1172` | The cost table counts no preemption, and the text prices one at the boot plus "roughly 20 to 70 minutes" for the parts. A new machine restores every artifact that `ARTIFACT_PATTERNS` matches (`s1b-bp2-*`, `bp2-leafpart-*`, `bp2-kept-*`) before the job starts, **one `gcloud storage cp` per object, in sequence** (`_init_artifacts`). After the reading the run holds about 4,900 small `s1b-bp2-*` files (1,630 shards, three files each, as A0's 7,390 for 2,460), plus up to 473 parts. At the 1 to 3 seconds a gcloud start usually takes (not measured on this machine; `tools/cloud/control.py:1379-1380` batches 500 objects a call for exactly this reason), the small files alone take about 1.4 to 4 hours. A preemption during the build then costs roughly 2 to 5 hours ($3 to $8), not about one. The dry run's second machine could not show it: its bucket was a local folder (`rehearse_final.py`, `LocalStore`) holding 38 shards. | One preemption at hour 10 of the build: the next machine restores for 2 to 5 hours before the build goes on. With the $30 cap the run ends with parts missing (a relaunch, Kevin's, pays the restore again); with $37.75 it may not finish either. Step 0's question gives Kevin neither the cost of a preemption nor how many the cap covers. | Before step 0: time one `gcloud storage cp` of a small object (on the Mac, seconds, $0), or read the gaps between consecutive `restoring` lines in Route L's supervisor log if Route L has been preempted after a reading. Then restate step 0 with S1's no-preemption central and the cost of each preemption during the build. A code fix (restore the small artifacts with `GcsStore.get_files`, 500 a call, as `artifacts --download` does) changes the validated `tools/cloud` pipeline, so it needs its tests and a dry run: for after this launch, unless the manager prefers to wait for it. |
| S1 | `LAUNCH_FINAL.md:39-42`; `dry_run_final/README.md:134`; `MANAGER.md:53-55` | The table allots 1.55 hours to the boot, the builds and the reading ("A0 read 2,460 in about an hour"). A0's whole run, boot to done with its 2,460 shards, was 05:49 to 06:07 UTC, about $0.45: 18 minutes. F's tree is larger (1.44 times the nodes a turn start, a file 2.5 times Mark 3's), so a shard will take longer than A0's, but at twice A0's time the phase is still about 0.5 hour. | The central is overstated by about an hour ($1.6). Without a preemption the run is about 18.1 hours, $28.6: inside the $30 cap, the table's upload included. Step 0 tells Kevin the opposite (that the cap cuts the upload in the central case). With B1: $30 covers no preemption during the build, and about $37 covers one at B1's high end. | Restate step 0 with A0's measured time, the no-preemption central and B1's cost of a preemption. The existing $37.75 option then reads as "no preemption with margin, or about one during the build". |
| S2 | `make_config.py:304-309`; `final-l*.json` (`"reference": "R"`); `../PLAN.md:600-603`; `MANAGER.md:55` | Section 7 reads F against "Mark 3's 4,096M if A0 made it the base candidate, else R+". A0 ended "2,048M: a candidate pending a repeat", a case section 7 doesn't name. The configs take R+, which is the literal rule and is documented in `make_config.py`; the job itself doesn't check A0's outcome. | F passes against R+ and becomes S1b's base candidate while Mark 3's 2,048M is still a pending candidate. If 2,048M's repeat later passes, there are two candidates never compared, and which is S1b's base is unclear. | In step 0, ask Kevin to confirm R+ as this reading's base (one line). The report says F was read against R+ only. Route L's `d(s)` and A0's `d2` were played on the same decks (1,302,961 + i), so F minus 2,048M is available paired by deck from records in hand, as a reported figure, not a rule. |
| S3 | `make_config.py:333-338`; `tools/s1b_bp2/job.py:685-687` (arena shards start first, then lbr6); `tools/s1b_r0s/job.py:303-323` (the gate uses the prior until it has seen that kind) | The priors (compare 1.0, lbr6 1.2, arena 1.0 GB) rest on A0's private peaks on Mark 3 (0.15 to 0.46 GB). F's file is 2.5 times Mark 3's. No arena has run on Route L's tree at 200 buckets (Route L's readings have none), and the first wave, 30 arena and 34 lbr6 shards, starts on the priors alone. | Peaks scaling with the file (0.46 times 2.5, about 1.15 GB) fit. Peaks near 2 GB push 64 shards plus F's and R+'s pages past 128 GB: first the page cache thrashes (slow), then the kernel kills shards. A shard killed twice ends the run with exit 2 and no leaf build (`job.py:643-646`, `final.py:283-285`). | $0, before launch: from Route L's downloaded done records of M2 (compare on L2048) and M4 (lbr6 on L4096), the same tree, take the largest `memory.private` by kind, and raise any prior below 1.25 times it. Set the arena's prior to Route L's 2.5 GB: there are only 30 arena shards, so it costs minutes, and it bounds the kind nobody has measured. Regenerate the configs (their fingerprints change), so this goes before launch. |
| S4 | `LAUNCH_FINAL.md:356-357`, `:368-369`; `MANAGER.md:57-60` | Step 6 downloads every `s1b-bp2-*` file and expects "about 4,900 files and tens of MB; if it says GB, stop and ask Kevin". The 30 arena shards each write a `.rows` file of about 62 MB (A0's 60 were 3.7 GB), so the download is about 1.9 GB. (`MANAGER.md` calls A0's `.rows` exploiter rows; they are the arena's, `job.py:625-630`: lbr6 writes `.csv`.) | Every run that reads the arena stops at step 6 with a question to Kevin, as A0's did, and the Mac had little free space then. | Give the expected size (about 1.9 GB, 1.85 GB of it in 30 `.rows`) and decide now, as for A0: download all but `*.rows` (e.g. `--only` with `s1b-bp2-*.json`, `*.csv` and `*.out` in turn), the rows staying in the bucket, with a note that `read.py`'s arena figures need them fetched first. |
| M1 | `tools/s1b_bp2/final.py:43-44` against `:310-313`, `:421-424` and `:614-615` | The docstring says a table rebuilt from the parts "must come out as recorded", but the code records the new sha256 and keeps the old one as `replaced_sha256` in `s1b-bp2-leaf.json` only: not in the summary, not in steps 6 and 8, and with no WARNING line. | A preemption during the table's upload; the next machine rebuilds a table whose sha256 differs (it shouldn't: the dry run's rebuild matched, so a difference means a defect); the run ends "done" and nobody sees the two hashes. | Log a WARNING (the brief already stops on one) and add `replaced_sha256` to the summary's leaf keys and step 8's list; or refuse, as the docstring says. |
| M2 | `final.py:368-375`, `:431-432` | A stopped attempt (preemption, cap) records no `seconds` or `cpu_seconds`, so the leaf record's totals count only the attempts that finished. | After a preemption the recorded build time is the last machine's alone, understating the per-start cost the next plan scales from. The table's header has the parts' own summed seconds, which are right. | Record a stopped attempt's elapsed seconds (the watch knows its start), or have step 8 report the header's seconds and say the record's totals exclude stopped attempts. |
| M3 | `final.py:212`; `LAUNCH_FINAL.md:158` | `--which` prints with `sort_keys`, so `"stop"` comes after `"problems"`, but step 2 says the output "must end with `"problems": []`". | Read literally, a good launch stops at step 2. | "Must contain `"problems": []`". |
| M4 | `LAUNCH_FINAL.md:129`, `:135` | "The first must print nothing after the pull": `git checkout main` and `git pull --ff-only` print lines of their own. | An operator unsure whether "Already up to date." counts as output stops to ask. | "`git status --short` (the last part) must print nothing." |
| M5 | `LAUNCH_FINAL.md:20`, `:171-186`, `:191-208` | The brief says every command is one Terminal line, but step 3's two scripts are 15-line heredocs, indented two spaces inside a list in the file. | Copied from the raw file rather than a rendered view, Python gets indented lines (IndentationError) and `  EOF` doesn't end the heredoc (the shell waits for more input). | Say "copy from the rendered page", or make each a one-line `python3 -c`. |
| M6 | `dry_run_final/README.md:102-106`; `make_config.py:297-300` (`disk_gb` 640); `final.py:345` | The 707.9e9 bytes free at the build take the judged machine's 29.1 GB used on 320 GiB as a fixed amount, but part of it is file-system overhead (inode tables, the journal, and any root reserve, which `shutil.disk_usage` doesn't count as free) that grows with the disk. Scaled to 700 GiB, the free space may be some 20 GB less. | Still above 640e9, so the check should pass, and the 619.1e9 peak fits. Only if the overhead is larger than that would the job refuse after the reading (exit 2, about $2.5 spent, a relaunch on a larger disk). | Nothing needed. Optionally have step 5 note the first leaf attempt's `free_disk_bytes` (the job records it), so the real margin is known. |
| M7 | `final-l*.json` `sources.engine.digest` (`035374c1...`) against Route L's (`8a763ad5...`) | The engine isn't Route L's. The difference is #276 alone (above, "Checks"), and nothing the reading or the build runs changed (the blueprint player, lbr6, `table-match`, the bindings, `leaf_job.rs`, `table_leaf.rs` and the `leaf` command don't use the focused traversal). Neither the configs nor the brief say so, and step 1 checks the configs against the launch commit, not against Route L. | A reader of the report sees an engine digest different from Route L's and can't tell whether the reading's programs changed. | One sentence in the brief and the report. |
| M8 | `LAUNCH_FINAL.md:378-379` against `:56-63` | Step 7 says a cap stop ends with no `"event":"done"` line and `"complete": false`. In the case the brief itself predicts for $30 (the time limit during the table's upload), the job has ended normally: the done line is there, the summary says `complete` true, and step 6's fifth line prints the kept table's name from the record although the bucket has no table. | The operator reads the fifth line as success; only step 6's first line (no kept table listed) shows otherwise. | Make "the bucket lists `bp2-kept-*.leaf` with the recorded bytes" the test of a finished run in steps 6 and 7. |
| M9 | `LAUNCH_FINAL.md:355` | `gcloud storage du -s "gs://$B/..."` prints the size and then the URL, which names the bucket, against the brief's rule that no command prints it (Route L's `LAUNCH.md:504` has the same line). | The bucket's name lands in Kevin's terminal and in anything pasted from it. | Pipe it through `awk '{print $1}'`. |

## Checked and found right

1. **The rule.** `read.py:587-608` is section 7's: y and y' (first and repeat told apart by seed)
   each at least 2.5 SE, and De + 1.96 SE below Te for fcpa6 (10) and wide-T (20), De paired by
   deal against the base; `base_candidate` is F only if every condition holds. The leaf build runs
   only then (`final.py:283-285`); a shard failed twice refuses on this start and every later one
   (`job.py:643-646`, `:682-693`), so no build follows it; a reading is recorded once and never
   read again. Route L's reused records can't stand in for the final's: its readings are labelled
   by stage and the final's by its own label.
2. **Pins and refusals.** F's size and sha256 come from Route L's stage record and are checked
   before any hand, R+'s from the config; Route L's facts are compared at every start; the frozen
   job.py and read.py are Route L's; the seeds are the registered ones (y 1,302,922 + i, y'
   929 + i, fcpa6 936, wide-T 937, arena 938, the leaf build 957, shared with the free check's lab
   build and registered so).
3. **Money and the machine.** Each new machine's time limit comes from the cost so far
   (`control.py:292-296`); preemptions and the time limit delete the machine; a refusal (exit 2)
   refuses again at each restart and the supervisor gives up after three; parts go up as they are
   built (hard links in D) and restored parts count as uploaded, so none goes up twice or is built
   twice (the dry run checked this); the no-delete-role path ends with `cleanup`.
4. **The leaf tables.** 120,922 turn starts are checked at the started event and in the header
   (`final.py:412-413`, `:577-580`); f32 at 16 lanes; parts on disk are checked by fingerprint and
   checksum before reuse; the table is written to a hidden file and renamed; the merged graph's
   walk visits each decision point once; the engine tests above pass.
5. **Tests and tolerances.** No stochastic test or tolerance is involved; the bars are section
   7's, fixed in the frozen reader.
6. **The brief.** Apart from M9, commands read names into shell variables and print none; the
   stop points cover refusals, shard and build failures, stalls, memory and disk.

## Verdict

No code blocker: the rule, the pins and refusals, the build's checks and the machine's end are
right as written. **Launchable after** B1 and S1 (step 0 asked again with the no-preemption
central from A0's measured time and the cost of each preemption during the build, after one $0
timing of a gcloud call), S2 (Kevin confirms R+ as the base in the same question), S3 (the $0
memory check against Route L's records and the arena's prior; the configs regenerated if it
changes anything) and S4 (step 6's download decided in advance). The M items are wording and
record-keeping; they can go in with those edits or after.
