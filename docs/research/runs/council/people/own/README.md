# The council's own single people: how `people.bin` was made

$0, on 25 December 2026. The rule it keeps: a council's own models never learn from the IPN folders of the public hands, because the exam's people and the folk come from there (`engine/crates/council/data/README.md`).

- **Hands:** `poker-hand-histories.zip` of Zenodo record 13997158 (Juho Kim, CC BY 4.0), its HandHQ part without IPN: ABS, FTP, ONG, PS and PTY, 100NLH to 1000NLH, 7,523 files. 5,253,065 hands with three to six players could be read.
- **People:** 53,057, as hashes. 16,711 have at least 60 hands with six players. Two in five of those learn (6,654), chosen by a hash of the name. The trainer then leaves out people who mostly play with short stacks, as it does for the folk: 4,856 remain, with 1,453,929 rows (a person in a hand, at most 1,200 a person).
  The other three in five are in no fit and stay free for tests.
- **Fit:** the folk's trainer and the folk's settings, nothing tuned.
- **What came out:** three bell curves of styles, the smallest with 912 people behind it. 39% of the people are of a style foretold to break even or better. Those left out of the forecast won +6.3 ± 1.0 bb/100, the others lost 8.3 ± 1.4 (before the house takes its part, error by person). As at the folk's tables,
  solid people get a quarter of the seats.

```bash
S=a new folder outside the repo    # with poker-hand-histories.zip, md5 0918a30f97bda0129897b7e0f1ec895a checked
python3 -I pull.py $S/poker-hand-histories.zip $S/lines --threads 2                                 # 3 minutes
folk read --lines $S/lines --people $S/lines/people.txt --out $S/data                               # 3 minutes, 2 GB
python3 engine/crates/folk/train/train.py $S/data $S/lines/people.txt 0 $S/own.pt --hold 0          # 25 minutes on one core
python3 engine/crates/folk/train/people.py $S/own.pt $S/data $S/lines/people.txt engine/crates/council/data/people.bin
```

Nothing of the hands goes into the repo: no names, no player numbers, no row for a person.
