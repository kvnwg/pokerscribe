#!/bin/bash
# second.sh : after the smaller table: a second evaluator, the attacker against all hands, then second trainings of 128 and all hands.
cd /root/hands; until ! pgrep -f "\./small2.sh" > /dev/null; do sleep 2; done
grep -q "ALL DONE" small2.log || { echo "THE SMALLER TABLE DID NOT FINISH"; exit 1; }
R="read=never-all-in+near-all-in"
for x in six-128-2 six-all-2; do for l in 0,1,1,1,1,1 1,0,0,0,0,0; do
  /root/hands-target/release/blueprint table-match --strategies "$x.bps?$R,S.bps?$R" --lineup $l --deals 1600000 --seed 1317412 --threads 4 --aivat off --map on > match/arena-$x-${l%%,*}.json 2> arena.err || { echo "ARENA FAILED"; tail -3 arena.err; }
done; done
python3 -I - <<'P'
import json
for x in ("six-128-2", "six-all-2"):
    v = {}
    for l in "01":
        for r in json.load(open(f"match/arena-{x}-{l}.json"))["report"]["results"]:
            v[l, r["agent"][0]] = (r["bb_per_100"], r["se"])
    a, b = v["0", "0"], v["1", "1"]
    print(f"the project's evaluator, {x}: alone {a[0]:+.2f} ± {a[1]:.2f}, the stranger alone {b[0]:+.2f} ± {b[1]:.2f}, edge {(a[0]-b[0])/2:+.2f} ± {(a[1]**2+b[1]**2)**.5/2:.2f}")
P
./attack.sh 1317417 six-all-2
python3 -I /home/user/pokerscribe/docs/research/runs/audit_2026_12_23/programs/x22/paired.py attack/six-128-2.csv attack/six-all-2.csv "fcpa6 wins, six-128-2 minus six-all-2"
SUFFIX=b ./queue.sh six spec6.json S.bps 2400 1317411 400000 128:1317409 all:1317410
echo "$(date -u +%T) SECOND TRAININGS DONE"
