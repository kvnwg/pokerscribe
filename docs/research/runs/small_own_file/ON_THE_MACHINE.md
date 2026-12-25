# Making the small file on the rented machine

For the job that has `big-tree`'s file on its disk anyway. Nothing is rented for this alone. It becomes the job's last step.

**The rule: if the check finds one difference, nothing is uploaded.** Every program below ends with an error if anything is wrong, and `&&` then stops the line before the upload.

**Once, from the repository.** After the build it needs no network and no card groups:

```bash
cargo build --release --manifest-path engine/Cargo.toml -p blueprint --bin blueprint
```

**Is it the right file?** Its sha256 stands in `../exam/next/file.json`. This must end in `OK`:

```bash
echo "$(python3 -c "import json; print(json.load(open('docs/research/runs/exam/next/file.json'))['sha256'])")  $F" | sha256sum -c
```

**Then one line.** `F` is the file, `CARDS` the folder with its card groups, `OUT` a new empty folder that is called `big-tree`, `GOAL` the folder in the project's storage where it goes. The owner needs that place for the download:

```bash
B=engine/target/release/blueprint
mkdir -p "$OUT/tables" && $B small look "$F" > "$OUT/look.json" && $B small make "$F" "$OUT/strategy.bps" > "$OUT/make.json" \
  && $B small check "$F" "$OUT/strategy.bps" > "$OUT/check.json" && cp "$CARDS"/{flop,turn,river}.abs "$OUT/tables/" \
  && gcloud storage cp -r "$OUT" "$GOAL"
```

| Step | What it does | What to look at |
| --- | --- | --- |
| `look` | Counts, writes nothing | `small_bytes`: the size to come. More than 4 GB would be a surprise worth a stop: 0.8 to 1.9 is expected |
| `make` | Writes the small file. It writes over nothing: an old `strategy.bps` in `OUT` must go first | The same `small_bytes` |
| `check` | Asks every number of the old file in the new one, twice: alone, and with its whole decision. And it looks for anything more in the new one | `the_same` is `true`, `different` is 0, `numbers` is 8,250,834,215: all of them (`six-mwi` with 200 card groups; the file's 16,501,669,795 bytes are exactly these, 1,341 of header and 24 around them) |
| `cp` | The card groups beside it, so the owner downloads one folder (`docs/PLAY_TABLE.md`, "Our full-size bot, in the small form") | |

## As a step of the rented job

`../exam/after/steps.json` has it as its step `small`, off until this is on main. **Its three commands are the ones above, so it only needs the switch.** Its 5 minutes expected and 20 at most fit the times below.

**One thing is left after it.** The step keeps the file alone, as `big-tree-small.bps`. The owner downloads one folder with the file and its card groups. So put them together once, inside the storage, from any computer
(`KEPT` is where the job kept the file, `CARDS` where `big-tree`'s card groups are, `GOAL` the folder for the owner):

```bash
gcloud storage cp "$KEPT/big-tree-small.bps" "$GOAL/big-tree/strategy.bps" && gcloud storage cp "$CARDS/flop.abs" "$CARDS/turn.abs" "$CARDS/river.abs" "$GOAL/big-tree/tables/"
```

Not run anywhere: this session has no access to the storage.

## Time, memory, disk

| | Measured: the lab file of the same tree, 5.1 GB, 4 cores with other work beside | Expected: `big-tree`, 16.5 GB, 64 cores |
| --- | --- | --- |
| `look` | 21 s | 1 to 2 minutes |
| `make` | 25 s | 1 to 2 minutes |
| `check` | 36 s | 1 to 2 minutes |
| Memory | 1.05 GB | About 1.1 GB, and the small file's pages. The size of the machine doesn't matter |
| Disk | The small file, 0.22 GB | 0.8 to 1.9 GB, and 0.14 GB of card groups |

- **The expected times are an estimate.** The same speed as on the 4 busy cores would give 1.1, 1.4 and 2 minutes. More cores help only until the disk is the limit: each step reads the 16.5 GB once.
- **To be safe give the step 15 minutes.** At $1.56 an hour that is at most $0.39, and most likely about $0.10.
- **The build** takes a few minutes, unless the job has built the engine already.

## If something goes wrong

| What | What to do |
| --- | --- |
| `check` ends with an error | Nothing is uploaded. Keep `check.json` and the message. The big file stays as it was: no step ever writes to it |
| `make` stops at a decision | The file holds something the form can't (a row that doesn't add up). It says which. Nothing is rounded, nothing is uploaded |
| "is there already" | An older try left its file in `OUT`. Take a new folder |
| `small_bytes` is above 4 GB | The form still works. It is just larger than wanted; the owner decides |

**A damaged copy is noticed.** The small file ends with a checksum of all its bytes, and every program that opens it reads it through once. One wrong byte stopped this line in a trial (small bot, 25 December 2026).
**The old file can be made again** from the small one: `blueprint small undo strategy.bps big.bps`, byte for byte.

**Its name everywhere in our programs:** `blueprint:strategy.bps?tables=tables`, with whatever options the old file had. The exam, the council and the play table take it under that name.
