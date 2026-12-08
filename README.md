# S_pf trade-offs: lab_t files, encrypted, temporary

lab_t.bps and the k10 tables (flop.abs, turn.abs, river.abs) for the S_pf trade-off runs
(branch claude/s1b-pf-tradeoffs, docs/research/runs/s1b/b_lab/pf/tradeoffs/), encrypted with
AES-256-CBC (`openssl enc -aes-256-cbc -md sha256 -salt`) and split into parts under 100 MB, the
scheme of s1b-b-lab-n-files. The key is not on GitHub. setup_tr.sh on that branch joins,
decrypts and checks them (the sha256s in run_tr.py's FILES). chunks.sha256 checks the parts,
enc.sha256 the joined files. This branch is deleted once the runs are merged.
