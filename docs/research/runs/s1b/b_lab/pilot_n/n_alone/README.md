# (b)'s timing pilot on the unpurified lab file, N alone (4 Dec 2026)

S1b asked for it on 4 Dec at 01:52 UTC, after Kevin took P off S1b's default (#190). The lab R0
is the unpurified 64M lab file `lab_n.bps` (sha256 `f9d4ea25...97b`), read with
`read=never-all-in`. Its leaf tables are `lab_n.bps.leaf` (`3948899e...75d`, `search leaf
--lanes 16 --deals 20000`). Everything ran on the 92c2147 search binary (`7c2042ac...f89`) and
92c2147's tools, with f3421cc's bindings, and nothing else on the machine (`pilot.sh`,
`steps.jsonl`).

- tables: `compare.py S 120 --base R`, seed 1,301,541, one `--jobs 1` process a table, four at
  a time (`table-*.out`, `.json`, `.time`);
- arena: S at one seat among five R, 50 deals, seed 1,301,542, `--threads 4` (`arena.*`);
- LBR6-wide-T against S, 20 deals, seed 1,301,543, `--threads 4` (`lbr6.*`).

`summary.json` is `summary.py`'s reading. A pilot: never pooled. PREREG_N.md (#190) records it as
the reference for the equivalence check of the build at #192's merge. The registered pilot, with
`read=never-all-in+near-all-in` on both arms, goes beside it in `../near_all_in/`.
