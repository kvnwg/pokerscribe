# The rise line at the formula table: how these rows were made

For a five-year-old: the same cards were played three times over, and each time the bot was allowed to
get braver a bit faster. Here lie the score sheets. Nobody has looked at the scores yet.

| what | value |
|---|---|
| rounds | 42, from round 49 down to round 8 (8 sessions of 300 hands each) |
| forms | `lent-rise-0.02`, `lent-rise-0.04`, `lent-rise-0.06`, on `five`, the same cards for all three |
| when | 30 December 2026, 00:52 to 02:21 UTC, one machine with 4 cores, $0 |
| lines a round | 32 |
| illegal moves | 0 |
| looked at | only that rounds finish, the number of lines, and `illegal`: the gains are **unread** |

**The program.** All 42 rounds were played with the engine of 753e733f4. The engine of e8e548db1 has more
council words (`calls=agree`, `sizes=`), all off by default. Round 49 was replayed with it, all three forms:
the file is the same byte for byte (sha256 682a5eca...). So these rows may stand beside rows
of the newer engine for these three forms.

The first 16 rounds of the older line (only `lent-rise-0.02`) were replaced by the rows of the same number.
