# Audit scratch (23 Dec 2026): not part of the project, never merged

`x14`: one test program of the engineering audit. It seats a simple add-on that models weak opponents on top of a strategy
file and compares it with the file alone on the same deals. Offline, our own bots only, $0. It never uses the held-out tables.

    cargo build --release
    target/release/x14 --bp FILE.bps --tables K10_DIR --suite yes --hedges 0,0.3 --secs 600 --seed 5000 --threads 4
    target/release/x14 --bp A.bps --opp B.bps --tables K10_DIR --pair yes --hands 200000 --seed 900 --threads 4
