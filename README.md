# S1b (b) cloud run: lab_n files, encrypted, temporary

lab_n.bps, lab_n.bps.leaf and the k10 tables (flop.abs, turn.abs, river.abs) for the S1b.0 (b)
cloud run (PR #199, docs/research/runs/s1b/b_lab/cloud/CLOUD.md), encrypted with AES-256-CBC
(`openssl enc -aes-256-cbc -md sha256 -salt`) and split into parts under 100 MB. The key is not on
GitHub. LAUNCH.md, step 2, joins, decrypts and checks them (files.sha256 on main). This branch is
deleted once the run is merged.
