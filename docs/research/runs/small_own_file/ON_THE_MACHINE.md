# Making the small file on the rented machine

For the job that has `big-tree`'s file on its disk anyway. Nothing is rented for this alone. It becomes the job's last step.

**The rule: if the check finds one difference, nothing is uploaded.** Every program below ends with an error if anything is wrong, and `&&` then stops the line before the upload.

**Once, from the repository.** It needs no card groups and no network after the build:

```bash
cargo build --release --manifest-path engine/Cargo.toml -p blueprint --bin blueprint
```

**Then one line.** `F` is the file, `CARDS` the folder with its card groups, `OUT` a new empty folder, `GOAL` the place in the project's storage:

```bash
B=engine/target/release/blueprint
mkdir -p "$OUT/tables" && $B small look "$F" > "$OUT/look.json" && $B small make "$F" "$OUT/strategy.bps" > "$OUT/make.json" \
  && $B small check "$F" "$OUT/strategy.bps" > "$OUT/check.json" && cp "$CARDS"/{flop,turn,river}.abs "$OUT/tables/" \
  && gcloud storage cp -r "$OUT" "$GOAL"
```

| Step | What it does | What to look at |
| --- | --- | --- |
| `look` | Counts, writes nothing | `small_bytes`: the size to come. More than 4 GB would be a surprise worth a stop: 0.8 to 1.8 is expected |
| `make` | Writes the small file. It writes over nothing: an old `strategy.bps` in `OUT` must go first | The same `small_bytes` |
| `check` | Asks every number of the old file in the new one, twice: alone, and with its whole decision. And it looks for anything more in the new one | `the_same` is `true`, `different` is 0, `numbers` is 8,250,834,215: all of them (`six-mwi` with 200 card groups; the file's 16,501,669,795 bytes are exactly these, 1,341 of header and 24 around them) |
| `cp` | The card groups beside it, so the owner downloads one folder (`docs/PLAY_TABLE.md`, "Our full-size bot, in the small form") | |

@@TIMES@@

**Its name everywhere in our programs:** `blueprint:strategy.bps?tables=tables`, with whatever options the old file had. The exam, the council and the play table take it under that name.
