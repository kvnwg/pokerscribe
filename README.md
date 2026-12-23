# N1's trained networks (not for merging into main)

Kept so that nobody has to spend 47 CPU hours training them again. What they are and what they
scored: `docs/research/runs/n1/RESULTS.md` on main; how to pick the work up:
`docs/research/runs/n1/PARKED.md`.

- `hu20/ff-<seed>/`: the 20bb gate's three seeds, each the late mixture that was judged
  (`mixture-16.json` and its eight networks, `ckpt-9` to `ckpt-16`).
- `blueprints/`: the tabular reference strategies at 20bb and 10bb, 64 million iterations.

To play one, in a checkout of main with the engine built (`cargo build --release --bin policynet`):

    engine/target/release/policynet h2h --candidate <here>/hu20/ff-1305007/mixture-16.json \
        --game hu20 --opponent <here>/blueprints/hu20/strategy-64000000.bps \
        --deals 100000 --seed 1305021 --threads 4
