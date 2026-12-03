# The miniature training smoke test (S0-min)

ROADMAP section 8, S1b's row: the free check before S1b's paid run. This folder holds part 1,
the smoke test, built on 3 Dec 2026. $0, this container.

| File | What |
| --- | --- |
| `../../../../../tools/smoke_test.py` | The harness: `run` trains, stops and resumes, benches and reports; `report` makes the report again from a run's raw files |
| `PREREG.md` | The free check's pre-registration, a stub until Kevin decides limps and pruning: the blanks, what each reading decides, the trade-offs, coverage, part 2's TODO and its seeds |
| `REHEARSAL.md` | The dress rehearsal on today's tree (limps off, dense, Pluribus's pruning), with its numbers: a rehearsal of the harness, not the free check |
| `rehearsal/` | The rehearsal's raw files (the trainer's lines, the stages, `size`, `bench`, the recovery reading) and its report; the checkpoints and strategy files are not kept |
| `rehearsal_spec.json` | The base spec: `six-lean`, six players, 100 big blinds, the cloud trainer's settings scaled to lab length (linear weighting every 437,500 iterations up to 17.5M, as in S1a's lab). It names no limp rule, layout or pruning: those are the command's inputs |
| `reference_spec.json` | Mark 3's algorithm at lab scale (the index layout, the menu's own limps, Pluribus's pruning scaled by 1/16): the bench's reference for the speed ratio |

## How it reads

- **Convergence** is the stop rule's own reading: `stages.jsonl`'s `change` at each doubling,
  measured by the trainer when it writes each stage file.
- **Memory** compares the trainer's own figures with `blueprint size`'s model plus the
  process's base:
  - the resident memory at each session's end, after its save;
  - the peak (`VmHWM`), which includes the exports.
  The base is sampled when the trainer says it has started (Linux's `/proc`; elsewhere it reads
  0, which only makes the check stricter).
- **Recovery** runs three times on one thread:
  - run A trains straight through;
  - run B is stopped by SIGTERM 5 s after its first stage and resumed;
  - a copy of B at the stop is resumed on two threads, which can't repeat to the bit, as a
    negative control.
  A and B must agree bit for bit on the checkpoint, every stage file's probabilities and header
  (but for the training seconds) and every change reading, and the control must differ.
- **The projection** is a hypothesis built from three things:
  - Mark 3's measured calibration: the stop rule met at 1,024M iterations after 3,725 s on 64
    threads;
  - the tree's bench speed as a share of `reference_spec.json`'s, on the same tables;
  - the tree's information sets at k200 as a share of `six-lean`'s, for the central case.
  The machine is the cheapest whose memory holds the k200 model at an export's peak.

Tests: `app/tests/test_smoke_test.py`. The harness logic is tested on a stand-in trainer
(`app/tests/fake_smoke_blueprint.py`) that can be made to drift on a resume, to converge the
wrong way or to need too much memory. The real trainer's exactness is tested in Rust.
