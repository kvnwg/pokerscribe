# The blind check, to run it again

What it asked and what came out: `../PLAN.md`, "The blind check". These are the changes to the lab programs that let them play the kind of weak player of pull request 339 (the crate
`gut`), whose players have moods. They aren't in the crate because they were needed once.

On a checkout that has both the council and `gut`:

```
git apply docs/research/runs/council/blind/lab.patch
cd engine && cargo build --release -p council --example lab --example warm
O='tables=k200&read=never-all-in+near-all-in&map=1'; A='kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat'
lab --file "$F?$O" --arms "$A" --table gut --tables 1316619 --seed 1317126 --sessions 167 --hands 300 --price 60 --threads 4 --out gut.csv
warm --file "$F?$O" --council "$A" --weak gut --tables 1316619 --seed 1317127 --sessions 100 --hands 10,25,50,100,150 --write 0 --odds odds.txt --out notes.txt
```

The safer version's reading (`../PLAN.md`, "The blind reading of the safer version") is the first command with `--arms "$A,$A&pays=0.06&credit=7.5" --tables 1316625 --seed 1317117`. The patch was brought up to date for it on main's
code of 97198bb2; the first 6 sessions of the first reading came out the same with it, every row.

`F` is the lab file of 16 million rounds (`../HANDOVER.md`). `lab` prints how many moves the players' copies repeated and missed: 1,008,503 and 0. In `odds.txt` the lines about player 0
are the weak one's; the gate is open from ln 19 = 2.94.
