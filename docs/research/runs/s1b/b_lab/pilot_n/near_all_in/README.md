# (b)'s registered timing pilot on the unpurified lab file, near-all-in (4 Dec 2026)

S1b asked for this on 4 Dec at 02:40 UTC, after the manager adopted #192's misread fix for agents
built from now. Both arms read `lab_n.bps` (sha256 `f9d4ea25...97b`) with
`read=never-all-in+near-all-in`, and S uses its leaf tables `lab_n.bps.leaf` (`3948899e...75d`).

Everything ran on the build from main at #192's merge, 4add526. That is `search` (`--locked`,
`c5a85f73...b1e`), its bindings (`cf5f9304...404`, PYTHONPATH only) and its tools. Nothing else
ran on the machine. See `runpilot.sh reg 4add526` and `steps.jsonl`. Before this pilot the build
passed the equivalence check against `../n_alone/` (`../equivalence_4add526/`).

- tables: `compare.py S 120 --base R`, seed 1,301,544, one `--jobs 1` process a table, four at
  a time;
- arena: S at one seat among five R, 50 deals, seed 1,301,545, `--threads 4`;
- LBR6-wide-T against S, 20 deals, seed 1,301,539, `--threads 4`.

`summary.json` is `../n_alone/summary.py`'s reading. This is a pilot: never pooled. S1b's
PREREG_N.md (#190) takes the sizes from it.
