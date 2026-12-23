Players learned from recorded hands (offline, $0). `../pops/small-*.bin` and `big-*.bin` hold only average
tables (chance of fold, check, call, raise by situation and kind of hand) for 8 types of player each: no hands, names or
ids. Source: the public PHH dataset, tag v3, HandHQ part (Universal, Open, Free, and Transparent Computer Poker Research Group, MIT License),
400 files; "odd" and "even" are different files. `conv.py` reads the files, `../x24` learns (`--learn`) and plays.
