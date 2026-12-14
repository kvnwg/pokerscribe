# Session notes (judged run), for report.md

Launch commit: (git rev-parse --short HEAD at launch, see report)
Spot price kept at $1.445888 (Kevin, 11 Dec 2026). k200 has an extra file build_log.jsonl (2,930 bytes), uploaded with the tables.
Leftovers before build launch: no machines; bucket 135.58 GB, about $2.71/month.

## Build run
- 22:53:13 UTC launch (machine created)
- 22:57:26 reusing strategy-1024000000.bps (5881958696 bytes) from run six-lean-1
- 22:57:30 trainer started
- 22:57:34 uploaded s1b-r0s-job.json (63 B, 1.3 s); 22:57:37 s1b-r0s-sources.json (8968 B, 1.3 s); 22:58:15 s1b-r0s-pokerscribe_engine.abi3.so (3143288 B, 1.5 s) and s1b-r0s-bindings.json (540 B, 1.5 s): same second, batched
- about 22:58 "step":"leaf" running (resuming false), 16M deals, seed 1301831, 64 threads, 16 lanes
- 23:23 watch: RUNNING 30 min, crashes 0, machine 9.7 of 134.8 GB, $0.77, restarts 0. recover-build.log not present yet (recover not started).
- 23:54 watch: RUNNING 60 min, crashes 0, machine 9.8 GB, $1.56, leaf running (quiet, as expected). recover-build.log still absent.
- 00:24 watch: RUNNING 1 h 31, crashes 0, 9.8 GB, $2.34, leaf running. recover-build.log still absent.
- 01:16 watch: RUNNING 2 h 23, crashes 0, 9.9 GB, $3.67 (44%), leaf running. recover-build.log still absent.
- 01:46 watch: RUNNING 2 h 53, crashes 0, 9.9 GB, $4.44 (53%), leaf running. recover-build.log still absent.
- GAP: no watch between 01:46 and 15:47 UTC (the session's 30-min timer did not bring it back until 15:47; Mac likely asleep).
- From the logs: leaf done, seconds 15666.5 (4.35 h), cpu_seconds 894782.6; leaf-keep done; pfleaf done 27.0 s; pfleaf-keep done; pool 0 shards; event done. Trainer exited 0 at 03:23:01.
- 03:19:22 uploaded s1b-r0s-leaf.err (51185 B, 1.2 s) and s1b-r0s-leaf.json (542571 B, 1.2 s), batched. That leaf.json has no "kept" field (written before leaf-keep?).
- 03:48:38 uploaded r0s-kept-...leaf (117757797630 B, 1563.9 s)
- 04:16:00 uploaded r0s-kept-...leaf AGAIN (117757797630 B, 1641.8 s)  <- twice: a stop condition
- 04:16:01 "artifacts not all uploaded before the deadline; the disk keeps them"; run done. Machine TERMINATED about 04:18 (GCE max-run-duration, the cap).
- Bucket holds 7: the .leaf at 117757797630 (brief expected 117757797624, 6 bytes more; equals the record's bytes), bindings, job, leaf.err, leaf.json, engine .so, sources. MISSING: r0s-kept-...pfleaf, s1b-r0s-pfleaf.json, s1b-r0s-summary.json (and leaf.json with kept).
- 15:47 watch: TERMINATED 11 h 29, exit 0, crashes 0, cost about $9.30 (machine $7.78, IP $0.01, disk $0.48 at last report; disk keeps accruing while stopped). restarts 0.
- STOPPED here and asked Kevin. Nothing cleaned up, stopped, started or deleted.

## Recovery (manager's plan, Kevin approved, cap $0.50)
- Build VM never started again (stopped 04:17:44 UTC).
- 19:34:57 helper ps-s1b-r0s-helper created: c4a-standard-1, STANDARD, debian-12-arm64, 10 GB hyperdisk-balanced boot, max-run-duration 1h, termination action DELETE, storage-rw.
- Build boot disk (320 GB hyperdisk-balanced) detached from the build VM and attached to the helper with auto-delete off. Hyperdisk-balanced refuses a read-only attach in GCE, so attached read-write and mounted read-only in Linux (ro,noload -> ro,norecovery). Nothing on it ran.
- gcloud compute ssh generated a local key (~/.ssh/google_compute_engine) and added it to the project's SSH metadata (side effect, still there).
- On the disk: records agree with the files. leaf done 16000000 / 1301831 / 117757797630, kept sha256 90e1639f4f2d...; pfleaf done 20000 / 1301832 / 1360316597, kept sha256 c1d4ed4d0499... (= sha256 of the file on disk). summary complete true, shards 0/0. The brief's byte figures (…624, …604) were off by +6/-7; the records are what the play run checks.
- Also on the disk, not in the bucket: s1b-r0s-pfleaf.err (2112 B, sha256 308fd1677769...). Not in the plan's four.
- 19:36:41-43 uploaded from the helper: r0s-kept-...pfleaf (1360316597 B, 23 s), s1b-r0s-pfleaf.json (21206 B), s1b-r0s-summary.json (660204 B), s1b-r0s-leaf.json (542741 B, replaces the 03:19 copy without "kept").
- Verified: size and MD5 equal on disk and in the bucket for all four (pfleaf LdWE1T02XqQdk4LlNSX7Xw==, pfleaf.json xpz99xYoCcea2mrmkAL7FQ==, summary V8lzBS7DtTadISoiH9O2Uw==, leaf.json IQTEiJql9NZgBRn9pGL7ow==). sha256 on disk: pfleaf.json 929d7114..., summary c0dcb544..., leaf.json 7231a5d5....
- Bucket now holds 10 artifacts, 110.94 GiB.
- Manager: upload s1b-r0s-pfleaf.err too. The first helper had already deleted itself at its 1 h limit (about 20:35 UTC) before that answer; the build disk survived unattached (auto-delete off).
- 21:30:33 second helper, identical (c4a-standard-1, STANDARD, 1 h limit, DELETE, storage-rw); build disk attached auto-delete off, mounted ro,norecovery.
- 21:31:56 uploaded s1b-r0s-pfleaf.err: 2112 B, MD5 NnnHIYAzCLyOQCTc0mYUdQ== on disk and in the bucket; sha256 308fd1677769... (same as read on the first helper).
- All five recovered files confirmed in the bucket (size and MD5 = disk). Bucket: 11 artifacts in the build run's folder. Nothing in the bucket deleted.
- 21:32:33 helper deleted; build VM deleted; 21:32:41 build disk (320 GB) deleted. No instances or disks left in the project.
- SSH key: the project's ssh-keys metadata held one line, ours; removed the ssh-keys entry (project metadata now has no items). Local ~/.ssh/google_compute_engine{,.pub} left as they are.

## Costs (estimates from the tool's and Google's list prices; billing lags and was not read)
- Build run, running 22:53:13 to 04:17:44 UTC (5.41 h) at $1.5374/h (machine $1.4459, IP $0.0025, disk $0.0890): about $8.31. The tool's last report: machine $7.78, IP $0.01, disk $0.48.
- Build disk while the VM was stopped, 04:17:44 to 21:32:41 (17.25 h) at $0.089/h: about $1.54. Not covered by the cap (GCE's max-run-duration stops the machine, not the disk).
- Build run total: about $9.85 against its $8.40 cap ($1.45 over, all from the stopped disk).
- Recovery: two c4a-standard-1 helpers (about $0.045/h machine, $0.005/h IP, $0.001/h 10 GB disk), 1 h + 2 min: about $0.05. Uploads within us-central1, no egress charge. Against the $0.50 cap.
- Build run plus recovery: about $9.90.
- Play run cap now $15.80 (manager), so the judged run's caps total about $25.70 against Kevin's $26.
- Play run waits for the manager's fix PR; git pull first.

## Play run
- Pulled main: e8f7e623 "tools/cloud: upload each file once, small results first (judged build fix) (#246)"; only tools/cloud changed. Step 1 checks pass again (engine True python True for both configs).
- Cap: $26 - $9.90 = $16.10, limited to $15.80 (manager). BUDGET_USD=15.80 set in the play settings (example had 17.60). SPOT_PRICE_PER_HOUR kept at the file's $2.2508 (Kevin's figure of 5 Dec).
- Checks: settings 3 / BUDGET_USD=15.80 / same / three same; play folder empty; leftovers no machines (bucket 254.86 GB, about $5.10/month); check: all passed, CPUS_ALL_REGIONS 0 of 72 with room for 64, C4A 136, c4a-highmem-64 512 GB.
- Dry run: bundle 148 MB, 217 files; c4a-highmem-64 SPOT, 320 GB hyperdisk-balanced 4000/1000; $2.3423/h; cap buys about 6.7 h (>= 6.5); GCE stop after 6h44m43s. It also printed "would create bucket": a dry-run artifact (read-only gcloud calls return nothing in dry run, gce.py), the bucket exists; the build's dry run printed it too (filtered from my copy).
- 21:45:43 UTC launched at e8f7e623: ps-s1b-r0s-judged created.
- 21:49:55 supervisor up, 0 earlier sessions.
- 21:49:59 reusing strategy-1024000000.bps (5881958696 bytes) from run six-lean-1
- 21:50:03 reusing r0s-kept-strategy-1024000000.bps.leaf (117757797630 bytes) from run s1b-r0s-judged-build (to 21:53:15, about 3 min)
- 21:53:15 reusing r0s-kept-strategy-1024000000.bps.pfleaf (1360316597 bytes) from run s1b-r0s-judged-build
- 21:53:18 reusing s1b-r0s-leaf.json (542741 bytes); 21:53:19 reusing s1b-r0s-pfleaf.json (21206 bytes)
- 21:53:20 trainer started; job: started (fingerprint 9ba52cb55a49a8d5), sources done, bindings done, NO leaf/pfleaf line (linked), speed-record done, warm done (125000072923 bytes, 13.1 s), pool 3851 shards (about 21:55).
- 22:01 watch: RUNNING 15 min, crashes 0, progress 161 of 3,853, machine 37.3 of 539.8 GB, 626 artifacts, $0.60, restarts 0. b shards running. recover-play.log absent (recover not started).
- 22:16 watch: 514 of 3,853, t shards running (S phase started between 22:01 and 22:16), 95.9 GB, 2038 artifacts, $1.21, no attempts/warnings/failed uploads. recover absent.
- 22:32 watch: 720 of 3,853, 102.1 GB, 2858 artifacts, $1.81, about 4 h 01 left vs cap in 5 h 58. Clean.
- 22:48 watch: 953 of 3,853, 99.5 GB, 3802 artifacts, $2.43, about 3 h 24 left vs cap in 5 h 42. Clean.
- 23:03 watch: 1,167 of 3,853, 91.0 GB, 4646 artifacts, $3.03, about 3 h 17 left vs cap in 5 h 27. Clean.
- 23:18 watch: 1,382 of 3,853, 93.6 GB, 5518 artifacts, $3.63, about 2 h 42 left vs cap in 5 h 11. Clean.
- 23:33 watch: 1,598 of 3,853, 92.9 GB, 6366 artifacts, $4.22, about 2 h 32 left vs cap in 4 h 56. Clean.
- 23:49 watch: 1,806 of 3,853, 92.9 GB, 7210 artifacts, $4.82, about 2 h 21 left vs cap in 4 h 41. Clean.
- 00:04 watch: 2,010 of 3,853, 99.9 GB, 8030 artifacts, $5.42, about 2 h 12 left vs cap in 4 h 25. Clean.
- 00:28 watch (timer late by 9 min): 2,341 of 3,853, p shards running (S_pf phase started between 00:04 and 00:28), 95.1 GB, 9350 artifacts, $6.36, about 1 h 49 left vs cap in 4 h 01. Clean.
- 00:44 watch: 2,527 of 3,853, 97.5 GB, 10098 artifacts, $6.96, about 1 h 51 left vs cap in 3 h 46. Clean.
- 00:59 watch: 2,729 of 3,853, 91.0 GB, 10902 artifacts, $7.56, about 84 min left vs cap in 3 h 31. Trainer log fetch came back empty this once (watch's report 57 s old). Clean.
- 01:14 watch: 2,938 of 3,853, 92.5 GB, 11730 artifacts, $8.16, about 71 min left vs cap in 3 h 15. Log fetch fine again. Clean.
- 01:30 watch: 3,132 of 3,853, 96.0 GB, 12522 artifacts, $8.76, about 52 min left vs cap in 3 h 00. Clean.
- 01:45 watch: 3,330 of 3,853, 95.3 GB, 13310 artifacts, $9.36, about 38 min left vs cap in 2 h 45. Clean.
- 02:00 watch: 3,527 of 3,853, 96.8 GB, 14094 artifacts, $9.95, about 25 min left vs cap in 2 h 29. Clean.
- 02:16 watch: 3,713 of 3,853, 99.1 GB, 14834 artifacts, $10.55, about 11 min left. Clean.
- 02:30:41 trainer exited 0; "event":"done"; 02:30:48 run done. No "not all uploaded" line, no failed uploads, no attempt lines, no warnings, no r0s-kept upload, restarts 0. Machine TERMINATED about 02:31.
- 02:47 watch: TERMINATED, 3,853 of 3,853, 15410 artifacts. recover was never started (no preemption, so no effect).
- 02:48 artifacts --only 's1b-r0s-*': 15410 artifact(s), 0.1 GB.
- 02:48 download started (batches of 500). Very slow: 131 files in 10 min, then about 58/min. Cause: the Mac is on battery at 10%, discharging, load about 8 (throttled / sleeping).
- Because of that, final watch and cleanup ran before the download finished (the bucket holds every result; order changed, nothing else):
  - 03:06 final cost line: about $11.18 (machine $10.69, IP $0.01, disk $0.42 at the last report); cap $15.80 (71%).
  - 03:06:55 cleanup --yes: deleted ps-s1b-r0s-judged and its disk; kept the bucket.
  - 03:07:52 leftovers: only the bucket, 255.09 GB, about $5.10/month. No machine, no disk.
- 04:17 download at 894 of 15410 files; battery still 10%.

## Judged run total
- Build $9.85 + recovery $0.05 + play $11.18 = about $21.08 against Kevin's $26 (play cap $15.80).
