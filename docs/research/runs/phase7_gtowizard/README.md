# Phase 7: the GTO Wizard Benchmark run

Phase 7's gate's third condition: the agent the checks chose plays GTO Wizard AI through the
GTO Wizard Benchmark API, in the game Slumbot plays (200 big blinds, blinds 50 and 100), and GTO
Wizard scores it with its own AIVAT: bb/100 and an SE. The plan is in
`../phase7_slumbot/README.md`, "The GTO Wizard Benchmark", and `../../experiments.md`, "The GTO
Wizard Benchmark (planned; a separate run)". The launch brief is `LAUNCH.md`.

**Nothing has been played.** There is no API key yet. The code was tested with fakes only:
GTO Wizard's mock server, a fake `search` binary and a fake `gcloud` (below). No request was
made to GTO Wizard and nothing was launched on Google Cloud.

## The final exam, fenced off

- **It plays `decision.json`'s agent and nothing else**: the checks run's `slumbot_agent`
  (`../phase7_slumbot/results/checks/decision.json`), through `REUSE_ARTIFACTS`, and only if
  that run reproduced Phase 7. The config can't name an agent, an option or a stage: a key the
  job doesn't know is refused.
- **Its hands are never training or tuning data, and its score never chooses between
  versions** (`tools/gtowizard/README.md`, "THE TERMS"). In code:
  - every file the job writes carries `"source": "gtowizard_benchmark"` and
    `"use": "benchmark_only"`, and the result has `"decides": null`;
  - the job writes `benchmark-only.json` in its folder before anything else. The supervisor
    refuses to start a run that reuses a run holding it (the run fails before its trainer
    starts), and the checks and Slumbot job (`tools/slumbot/job.py`) refuses a folder holding
    it;
  - the job plays the stage `gtowizard` only, and `tools/slumbot/job.py` doesn't know it;
  - the run folder is its own: `hu-phase7-gtowizard`.
- **No human help during hands.** The bot plays every decision; a hand it can't play is
  finished by rule (check when free, fold otherwise) and the run pauses after it.

## Files

| File | What |
| --- | --- |
| `LAUNCH.md` | The brief for a Claude Code session on Kevin's Mac: his harness run, the key into Secret Manager, the launch, the watch, the report |
| `gtowizard.json` | The job's config: the Slumbot match's strategy, tables and leaf; 20,000 hands, seed 9300, 200 hands a log file, the waits |
| `cloud-gtowizard.env.example` | The `tools/cloud` settings, without a project, bucket, account, cap or `--accept-terms` |

The job is `tools/gtowizard/job.py`; its tests are `tools/gtowizard/tests/test_benchmark_job.py`.

## What the machine does

1. The supervisor reads the key from Secret Manager (below), puts back the run's own artifacts
   (a new machine after a preemption), and the reused ones: Phase 7's 34 leaf table parts and
   the checks run's `decision.json`.
2. The job writes the mark, checks the terms flag, the key, the config and the decision, puts
   the leaf table together from the parts (never built here), and starts `search serve` with
   the decision's agent. `gtowizard-agent.json` records what it serves.
3. It plays through `tools.gtowizard.session.run_session` as it is, with `SearchBot` as the bot,
   200 hands a log file (`gtowizard-001.jsonl`, ...). File k draws with seed 9300 + k - 1. The ledger (`gtowizard-ledger.jsonl`) counts the hands for the caps, together with
   the server's own count read at every session's start, so the harness hands from the Mac and
   a new machine's count too.
4. At the end, `gtowizard-result.json`: the AIVAT bb/100 from each hand's `aivat_score`, its SE
   and 95% interval (the leaderboard ranks by the lower end), by seat, the raw bb/100, and GTO
   Wizard's own figures for this run and all time.

A Spot preemption: SIGTERM, exit 75; the next machine resumes, finishes the hand left open on
the server, and carries on.

### The caps, a pause and not a failure

10,000 hands a day, 25,000 a week, 50,000 a month, by UTC. Before every hand the job checks all
three and never starts a hand that would pass one.

- The day's cap (its reset within `wait_for_reset_hours`, 8): the job waits on the machine
  until midnight UTC and goes on. That is up to about 6.5 hours of the run, cheaper than a
  power-off and a new machine, which would set the leaf table up again.
- A later reset (the week's or the month's), a 429, a hand the bot couldn't play, lost hands in
  a row, a refused key, or no answer for 2 hours: the job writes `paused.json` with the reason
  and exits 0, so the machine powers off. `launch --force` goes on from the hands done.
- The small blind acting first after the flop: `end.json`, `refused`. That is a different game
  from the one the blueprint plays; tell the manager session.

### The key

GTO Wizard's terms: the key is ours alone, no public repository, no client-side code. The repo
is public, so the key reaches the machine only through Google Secret Manager:

- Kevin puts it there from his Keychain, in his own Terminal (`LAUNCH.md`, step 3), as the
  secret `gtowizard-benchmark`, readable by the run's service account
  (`roles/secretmanager.secretAccessor`).
- `TRAINER_SECRETS=gtowizard-benchmark:gtowizard.key` has the supervisor read it at every start
  into `/run/pscloud-secrets/gtowizard.key`: in memory (a tmpfs), the folder owner-only (0700)
  and the file 0600, outside the run's folder. The job finds it through `PSCLOUD_SECRETS_DIR`.
  A secret that can't be read, or is shorter than 8 bytes, fails the run before the trainer
  starts.
- The supervisor cuts the key out of every log line, the trainer's output and `status.json`,
  and refuses to upload any file that holds it (that version is never tried again). The client
  never writes it and cuts it out of anything the server sends back.
- With `TRAINER_SECRETS` set, the machine gets the `cloud-platform` scope instead of
  `storage-rw` (Secret Manager needs it). What the machine may do is still only what the
  service account's roles allow; the Secret Manager role is granted on this one secret only.
- The bundle, `run.json`, the metadata and the create command never hold it, even with
  `GTOWIZARD_API_KEY` set in the Terminal that launches (tested).

## Time and cost

On c4a-highmem-8 Spot, as the Slumbot match (the agent needs about 30 GB): about 6.3 s a hand
(at least 0.5 s between requests, about 4 requests a hand, and the agent's 2.4 s), so
10,000 hands in about 17.5 hours, inside a UTC day.

| Size | Time | Cost |
| --- | --- | --- |
| 20,000 hands, with up to 6.5 h waiting for the day's reset | about 42 h | about $13 |

At $0.31 an hour (the machine, its IP and the 120 GB disk), a $20 cap gives
`--max-run-duration` 232,335 s, about 64.5 hours: about 10 s a hand after the wait. The cap is
proposed; Kevin sets it. 20,000 hands give an SE of about 1.8 bb/100 (2 at 16,000 hands on
the leaderboard, `../../BENCHMARKS.md`).

The bar is Kevin's. The run reports the figures and decides nothing.

## How it was tested here

No request to GTO Wizard, no engine on a real blueprint, no cloud machine, no money.

- `tools/gtowizard/tests/test_benchmark_job.py`, against the mock server over real HTTP on
  127.0.0.1 (any other host fails the test) and the fake `search` binary
  (`tools/slumbot/tests/fake_engine.py`), with a made-up key:
  - the whole run, its AIVAT report and its marks, and the key in no file the job writes;
  - the day's cap waited out on the machine; a week's cap paused, then resumed after its reset;
  - a hand the bot couldn't play, a 429, a refused key, and an outage, each a pause, and a
    resume after one;
  - the small blind acting first after the flop, refused;
  - every refusal before any request (no terms, no key, no decision, an agent or option in the
    config, bad caps, the CLI);
  - the folders and stages kept apart from the Slumbot job;
  - the repo's config and settings example playing the plan;
  - SIGTERM through the CLI (75), then `--resume`, which finishes the hand left open.
- `tools/cloud/tests/test_secrets.py`: a fake `gcloud` serves the secret; a trainer that prints
  it and writes it into artifacts and checkpoints (`tests/leaky_trainer.py`) gets it at the
  right place with the right modes, and no file in the fake bucket holds it afterwards. Also a
  missing or short secret, the run config's checks, the guard across a scan's chunk boundary,
  the settings, the scope and `check`, and the key in no bundle file, `run.json`, metadata or
  create command.
- `tools/cloud/tests/test_benchmark_fence.py`: a run that reuses `hu-phase7-gtowizard` fails
  before its trainer starts; reusing the checks run's `decision.json` works.
