# The equivalence check of the build at #192's merge (4 Dec 2026)

S1b's step 3 (4 Dec, 02:40 UTC). The build from main at #192's merge, 4add526 (search
`c5a85f73...b1e`, bindings `cf5f9304...404`, tools), ran with N alone (`read=never-all-in`)
on three of `../n_alone/`'s runs: tags at 120 hands on 1,301,541, the arena at 50 deals on
1,301,542, and LBR6-wide-T at 20 deals on 1,301,543 (`runpilot.sh eq 4add526`, in
`../near_all_in/`).

`eqcheck.py ../n_alone .` compares them (`eqcheck.txt`). The result is EQUIVALENT:
- The tags line and the Rust strategy's line are the same, character for character.
- arena.json's 129 values are equal, and so is arena.out's report (160 values).
- lbr6.json's 244 values are equal, and so is the printed line.

Only clock fields were left out: seconds, hands a second, threads, and LBR6's mean decision time
per opponent in ms (`local_ms_by_opponents`). That last one differs, as clock times do.
