# (b)'s fourth cloud launch: the fix, checked at $0

The fourth launch (`../cloud/CLOUD.md`, "The fourth launch") runs every command with
`RAYON_NUM_THREADS=1` and `MALLOC_ARENA_MAX=2` (`../cloud/job-4.json`, `env`). Before it, the
worker ran shards and the equivalence's pieces in its container with the fix set (the manager,
5 Dec 06:26 UTC: "First check at $0 in your container that a shard's output under the fix is
bit-for-bit the same as the reference/equivalence pieces"), and measured each one's CPU, clock
time and peak memory for the machine's size.

- `fixcheck.py`: runs names through the job's own commands (`tools/s1b_b/job.py`,
  `Job.shard_task` and `Job.piece_task`, from 06f1a3e) with the container's paths: 4add526's
  `search` and bindings (the build the cloud makes), the k10 tables, compare.py from 4add526.
  T shards and tags run under Python 3.11, as the machine does. It measures with `wait4` (CPU,
  `ru_maxrss`) and writes `measured.jsonl` before it compares, then `results.jsonl`.
- `make_job4.py`: writes `../cloud/job-4.json` from `job.json` (see its docstring).
- `compare_a00.py`: a-00's comparison (below).
- `results.jsonl`, `measured.jsonl`: one line a run (the command included).

What it compares:

- **es-008, es-009 and t-maniacs-00 against the third launch's own files** (s1b-b-lab-n-3,
  run without the fix, rayon's global pool of 64 threads; Kevin's download, sha256s checked).
  The digest is the job's (`piece_digest`: every JSON value but clock, path and order fields; CSV and rows
  whole; compare.py's two lines). `raw_same` compares the raw CSV or rows file byte for byte,
  and `json_differing` lists the report's fields that differ at all (clock fields only).
- **The four equivalence pieces against `job.json`'s digests** (the container's references).
- **a-00 against the container's own a-00 without the fix** (the third launch never reached A;
  the container's driver, `run_rest.sh`, played it from 08:49 to 09:54 UTC on 5 Dec, after the
  fix check's): `compare_a00.py`, the same digest, the rows byte for byte and the report's
  differing fields by name. No value of the result is printed.

| Run | Same | CPU | Peak |
| --- | --- | --- | --- |
| t-maniacs-00 (3.11) | yes, the cloud's | 253.2 s | 1.562 GB |
| es-008 | yes, the cloud's; CSV byte for byte, JSON differs in clock fields only | about 3,780 to 3,930 s | about 1.99 GB, two minutes before its end |
| es-009 | yes, the cloud's; CSV byte for byte, JSON differs in clock fields only | 4,150.5 s | 3.845 GB |
| a-00 | yes, the container's without the fix; rows byte for byte, JSON differs in timing fields only | 3,201.0 s | 2.783 GB |
| tags (3.11) | yes, job.json's | 122.8 s | 1.273 GB |
| arena | yes | 297.4 s | 1.405 GB |
| lbr6 | yes | 1,087.4 s | 1.111 GB |
| er-00 | yes | 2,996.9 s | 0.589 GB |

es-008's figures come from `ps` (the script's first version read lbr6's printed line as
compare.py's and stopped after the run, before writing them; its files were then compared by
hand with the same digest, and the script fixed). GB is 10^9 bytes. The container has four
cores and ran up to four other shards beside these, so CPU times are a little high.

While comparing es-008's printed line by hand, the worker saw that shard's result (one shard of
100 in E against S). Nothing is decided on it; the condition is read once, merged.
