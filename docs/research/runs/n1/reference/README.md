# N1's tabular reference (PREREG section 8)

The HU20 blueprint the full game's checkpoints, screen and gate play against, trained once with
Phase 5's settings on Phase 5's small menu at 20 big blinds:

```bash
cd engine && cargo build --release --bin abstraction-build --bin blueprint
./target/release/abstraction-build build --out /root/abstraction/k200 --buckets 200   # Phase 5's tables
./target/release/blueprint train --spec ../docs/research/runs/n1/reference/hu20_small_k200.json \
    --dir /root/n1/bp/hu20 --until 64000000
```

- Spec: `hu20_small_k200.json` (seed 1, 4 threads, compact scale 100, regret floor -3.1M,
  linear weighting every 200,000 iterations up to 20M, no pruning).
- Trained to 64,000,000 iterations in 361 s on this container's 4 threads (177,078 iterations a
  second), 258,028 information sets: `hu20_blueprint_log.jsonl`.
- `strategy-64000000.bps`, sha256 `b0fc23e1b7c98ca73d5346f0457f3f6b6033d0890fa75ee7a2be92c9de80d6c6`,
  1.3 MB, kept out of git (rebuilt by the commands above; the abstraction tables are 133 MB).
- Abstraction tables' checksums (`build_log.jsonl`): flop `7e143f5b92504f9b`, turn
  `e8f2df9a3d04e8b8`, river `e7ff8e349b9587b6`.
