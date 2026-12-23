# Audit scratch (23 Dec 2026): not part of the project, never merged

`x14`: one test program of the engineering audit. It seats a simple add-on that models weak opponents on top of a strategy
file and compares it with the file alone on the same deals. Offline, our own bots only, $0. It never uses the held-out tables.

    cargo build --release
    target/release/x14 --bp FILE.bps --tables K10_DIR --suite yes --hedges 0,0.3 --secs 600 --seed 5000 --threads 4
    target/release/x14 --bp A.bps --opp B.bps --tables K10_DIR --pair yes --hands 200000 --seed 900 --threads 4

`x12`: the rule bot B0 in one seat among given bots, with a strategy file in the same seat on the same deals. Build it with
`cargo build --release` in `audit_scratch/x12`, then run `b0_real.py` from the repository's root (its docstring has the command).

`vec`: a prototype trainer that updates every hand a player could hold on each sample of the cards, and the test that asks
whether its early advantage lasts in long training. `vec/README.md` has the steps, the expected output and how to read it.

`x15`: the same seat played five ways on the same deals: a strategy file, B0, the file with B0's moves behind the add-on's
gate, the add-on, and the add-on starting from B0's move. Build with `cargo build --release` in `audit_scratch/x15`, then run
`five.py` from the repository's root (its docstring has the command). Its add-on repeats `x14`'s exactly on the same deals.

`x16`: a second way to read opponents. Each one is our own strategy file, bent by four weights (fold, check, call, raise) in
six kinds of spot, fitted online to what the player does. The gate opens only for players the bent file has predicted better
than the plain file, action by action, before learning from them. Moves come from play-outs with everyone on their bent file.

    cargo build --release
    target/release/x16 --bp FILE.bps --tables K10_DIR --bent yes --only real-average,real-five --secs 300 --seed 7200 --threads 4
