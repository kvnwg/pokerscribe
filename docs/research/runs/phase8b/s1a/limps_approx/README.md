# S1a: cheap approximate limp handling (3 Dec 2026)

For Manager Fred, on Kevin's decision of 3 Dec 2026 (full limp support stays off for the next
major run; find a cheap approximation that captures most of the benefit). $0, this container.

- **The write-up: `../LIMP_APPROX.md`** (Stage 1's results, Kevin's list, the Stage 2 proposal).
- **Stage 2: `STATUS.md`** (paused 4 Dec 2026: what's done, the files' sha256s, the resume steps).
- Pre-registration: `docs/research/experiments.md`, "S1a: cheap approximate limp handling,
  pre-registered" (committed before any evaluation run), with the seed amendment and the extra.
- Seeds: `s1a-limps-approx` in `docs/research/seeds.json`, 1,301,301 to 1,301,400 since the
  amendment; the runs done before it used 1,301,211 to 1,301,227 (no deals shared with the free
  check; the amendment says why).
- Earlier study this builds on: `../LIMP_ALTERNATIVES.md` (#153).

Scripts:
- `run_stage1.sh`: every Stage 1 step in the pre-registered order, restartable (a step is
  skipped when its output exists). `run_extra_s180.sh`: the extra, after Stage 1's end.
- `train_lab.py`: the lab trainings (S, M), one session a budget, CPU logged to `train.jsonl`.
- `approx_tables.py`: an agent against its base at the training tables, original or twin,
  with per-hand rows (`route:` names, the forced first actions of B, the audit hook).
- `audit.py` (measurement A), `analyze.py` (classes, scopes, the curve, B's cross-fit, the
  router check), `report.py` (Kevin's list), `compact.py` (the per-hand rows in small form).

Results (`results/`):
- `a_audit_summary.json` (A), `g_sizes.jsonl` (G), `e/` (E), `c/`, `d/`, `rep/`, `b/`, `f/`,
  `x/` (each measurement's summaries: G figures, the curve, the cross-fit, LBR6's and the
  arena's records, every run's console summary).
- `rows/`: the per-hand rows of C, D, the repeats and the extra, compacted (`compact.py`; read
  them with analyze.py after gunzip). B's and the audit's full per-hand files stay out of the
  repository (50 to 80 MB each); their summaries are here.
- `analysis/`: the readings as printed (C, D, B, P2, the repeats, the extra), and
  `kevin_list.md` (report.py's table).
- `steps.jsonl` (the driver's log, restarts included), `train.jsonl` (each training session),
  `unlogged_training.json` (the CPU of the session a restart cut short, estimated),
  `S.json` and `M.json` (the specs), `binaries.sha256`, `commit.txt`.
