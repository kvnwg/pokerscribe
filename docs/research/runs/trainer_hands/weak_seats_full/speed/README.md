# The speed tests ($0, 25 December 2026, 12:43 to 13:17 UTC)

`trainer speeds --plan FILE` on 4 threads of this session's container, the bigger tree with 10 card groups, 128 hands a deal, the threads' own copies merged every 64 rounds. Nothing else ran beside `fresh_starts` and `one_model`; small tests ran beside the second half of `same_numbers`. The program also counted the visits outside the copies (`../../tremble_full/programs/passes.patch`, for the lab only).

| File | What |
| --- | --- |
| `same_numbers` | All ways take turns on one warmed-up solver, 12 seconds each, twice |
| `fresh_starts` | Nobody weak, then a chance of 0.1: two trainings from nothing, 9 minutes each |
| `one_model` | The doubles of real people think with a small network. It takes eight numbers at a time on this processor, and the rented one takes four. `-eight` is the program as it is, `-four` one with that fast way switched off (`doubles.rs`, `if false && is_x86_feature_detected`), in turns |
