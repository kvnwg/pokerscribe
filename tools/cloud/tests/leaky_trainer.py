#!/usr/bin/env python3
"""A trainer that tries every way to leak its secret, for the tests of TRAINER_SECRETS: it
reads $PSCLOUD_SECRETS_DIR/key, prints it on stdout (in a progress line, which goes to
status.json) and on stderr (the trainer's log), and writes it into an artifact and a
checkpoint, beside an artifact and a checkpoint without it. Then it exits 0 (done).

    leaky_trainer.py --config F --checkpoint-dir D [--resume]
"""
import json
import os
import sys
import time

args = sys.argv[1:]
ck = args[args.index("--checkpoint-dir") + 1]
os.makedirs(ck, exist_ok=True)
folder = os.environ["PSCLOUD_SECRETS_DIR"]
with open(os.path.join(folder, "key"), encoding="utf-8") as f:
    key = f.read().strip()
with open(os.path.join(ck, "found.json"), "w") as f:
    json.dump({"secrets_dir": folder, "mode": oct(os.stat(os.path.join(folder, "key")).st_mode
                                               & 0o777),
               "dir_mode": oct(os.stat(folder).st_mode & 0o777)}, f)
print(json.dumps({"iterations": 1, "target_iterations": 2, "said": key}), flush=True)
print(f"the key is {key}", file=sys.stderr, flush=True)
for name, text in (("leak.jsonl", f'{{"key": "{key}"}}\n'), ("clean.jsonl", '{"ok": 1}\n'),
                   ("leak.ckpt", f"x{key}y"), ("clean.ckpt", "nothing here")):
    tmp = os.path.join(ck, f".{name}.tmp")
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, os.path.join(ck, name))
time.sleep(1.5)       # the uploads settle
print(json.dumps({"iterations": 2, "target_iterations": 2}), flush=True)
