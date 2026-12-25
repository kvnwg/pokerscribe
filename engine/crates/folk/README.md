# folk: weak players made of single real people

**A first version, 25 December 2026: it can be seated, its figures are still being measured.**

`folk::table(seed, number)` gives five invented people for `arena::play_sessions`. Each has a style of
their own, drawn from how widely real people differ. See [DECISIONS.md](DECISIONS.md) for how they are made
and [data/README.md](data/README.md) for the hands behind them.

```bash
cargo run --release -p folk -- play --agent tag,lbr-call --seed 1317841 --sessions 200
```

Seeds 1,317,841 to 1,317,860 are for tuning. 1,317,861 to 1,317,880 are sealed: they refuse to play
without `--open-sealed WHY` (in code `folk::open_sealed("why")`).
