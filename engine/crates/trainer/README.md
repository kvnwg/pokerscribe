# trainer

One program for a rented machine: everything that `blueprint` does (`../blueprint/README.md`), and

- a training may ask for weak players at the practice table: `"weak_seats": {"chance": 0.1, "kinds": "GTDR", "people": 1318281}` in its `training` settings. Each other seat is then, with that chance and for a whole deal, one of the council's models of weak players (`council::population`; how a real hand and the tree meet: `blueprint::weak_seats`). `people` draws those who aren't in a file. The models' files are inside the program;
- `trainer lbr6 ...` is the attacker's program;
- `trainer exam ...` is the exam's program (`../exam/README.md`), so that a job can seat its own file at the weak tables, beside another one on the same cards.

Without `weak_seats` a run is bit for bit `blueprint`'s. A run keeps its weak seats: the first line and every session of `log.jsonl` name them, and a restart with others, or with none, is refused. The `blueprint` program refuses such a training, because it has no weak players.

`tests/weak_seats.rs` needs built card tables (`BLUEPRINT_TABLES`), so it is ignored by default. `tests/exam.rs` needs nothing.
