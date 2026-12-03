"""The table of S1a's lab measurements from `lab.jsonl` (lab.sh) and `bench.jsonl`.

    python docs/research/runs/phase8b/s1a/summarize.py WORK
"""
import json
import sys

w = sys.argv[1]
lines = [json.loads(x) for x in open(f"{w}/lab.jsonl") if x.startswith("{")]
gb = lambda b: f"{b / 1e9:.2f}"
size = next(x for x in lines if x.get("command") == "size")
print("model (size, GB):", json.dumps(size["memory_gb"]))
print(f"info sets {size['info_sets']:.0f}, slots {size['slots']:.0f}, decision points "
      f"{sum(size['decision_points']):.0f}")
for kind in ("index", "dense"):
    print(f"\n{kind}")
    for s in (x for x in lines if x.get("kind") == kind and x.get("session") is True):
        print(f"  session {s['from']:>10} to {s['to']:>10}: {s['seconds']:7.1f} s, "
              f"{s['iterations_per_second']:8.0f} it/s, info sets {s['info_sets']:>10}, "
              f"table {gb(s['table_bytes'])} GB, resident at the end {gb(s['resident_bytes'])} GB, "
              f"saves {s['saves']} (longest {s['longest_save_seconds']:.2f} s)")
    for t in (x for x in lines if x.get("kind") == kind and x.get("command") == "train"):
        d = t.get("dense", {})
        print(f"  train line at {t['session']['to']}: open {t['open_seconds']:.2f} s, export "
              f"{t['export_seconds']:.1f} s, peak (with the export) {gb(t['peak_resident_bytes'])} GB, "
              f"visited {t['visited']}, from regrets {t['from_regrets']}, change {t['change']}, "
              f"scope {t.get('change_scope')}, snapshots {d.get('snapshots')} "
              f"missing {d.get('snapshots_missing')}")
    for c in (x for x in lines if x.get("kind") == kind and "checkpoint_bytes" in x):
        print(f"  checkpoint {gb(c['checkpoint_bytes'])} GB, run directory {gb(c['run_dir_bytes'])} GB")
    for e in (x for x in lines if x.get("kind") == kind and x.get("command") == "export"):
        print(f"  export from the checkpoint: resume {e['resume_seconds']:.1f} s, export "
              f"{e['export_seconds']:.1f} s, save {e['save_seconds']:.1f} s, peak "
              f"{gb(e['peak_resident_bytes'])} GB, snapshots {e.get('snapshots')}")
files = next((x for x in lines if x.get("compare") == "files"), None)
print("\nfiles:", json.dumps(files))
print("\nbench (4 threads, 60 s after 20 s):")
for line in open(f"{w}/bench.jsonl"):
    b = json.loads(line)
    print(f"  {b['kind']:5}: {b['iterations_per_second']:7.0f} it/s, "
          f"{b['nodes_per_second'] / 1e6:5.2f}M states/s, resident {gb(b['resident_bytes'])} GB, "
          f"huge pages backing {gb(b['huge_pages']['anon_huge_bytes'])} GB")
