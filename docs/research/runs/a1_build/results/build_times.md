# A1: build and test times

## GitHub's runners (CI)

The step times of the CI logs (`ubuntu-24.04`, 4 vCPU). The new profile ran on this branch
(`workflow_dispatch`, 1 Dec 2026, runs 46751807066 and 46751810953), with the cargo cache
main saved before it, which was built with the default profile: every crate was built again.
Main's figures are its two runs before it on the same day (46738226438 and 46744357941 for
Rust; 46738226403 and 46744358117 for Python).

| Step | main, default profile | this branch, new profile |
| --- | --- | --- |
| Rust job, `cargo test --release`: building | 1 min 49 s, 1 min 56 s | 5 min 57 s |
| Rust job, `cargo test --release`: the tests | 6 min 15 s, 9 min 11 s | 9 min 21 s |
| Rust job, the whole step (limit: 20 min for the job) | 8 min 5 s, 11 min 7 s | 15 min 19 s |
| Python job, "Build the Rust engine" (the module, `subgame-solve`, `valuenet`; no cache) | 43 to 59 s | 62 s, 63 s |
| Python job, `python -m pytest` (3.12; 3.13) | 14 min 44 s, 20 min 48 s; 13 min 36 s, 16 min 45 s | 14 min 48 s; 14 min 32 s |

Every test passed in both jobs, and no Python test was skipped.

## Here (this container: 4 vCPU, Intel Xeon at 2.1 GHz)

`cargo test --release --locked --no-run` in `engine/`, from nothing, then again after
touching every workspace crate's `lib.rs` (what CI builds once main's cache holds the new
profile's dependencies). Bash's `time`; CPU time in brackets.

| Build | default profile | new profile |
| --- | ---: | ---: |
| from nothing | 121 s (435 s) | 292 s (1,108 s) |
| the workspace's 13 crates again | 101 s (365 s) | 284 s (1,080 s) |

Nearly all of the new profile's extra time is the whole-program optimization of the
workspace's own test binaries, not the dependencies: a cache rebuilt on main won't bring the
build back to its old time.
