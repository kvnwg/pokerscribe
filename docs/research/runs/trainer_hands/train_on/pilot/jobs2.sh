#!/bin/bash
# the pilot on XA: 3M rounds more for each way; those that start from the strategy alone pay their hold of 300,000 out of it
cd /root/on; T=./train_on; W=1,0.3,0.1,0
until [ -s XA.txt ]; do sleep 3; kill -0 $(pgrep -f "first spec3.json 128 1317601" | head -1) 2>/dev/null || [ -s XA.txt ] || { echo DIED; exit 1; }; done
$T hold spec3.json XA.bps 128 1317612 300000 XA-hold.num
python3 start.py XA.bps XA-hold.num 6e6 3e5 both:1000:0.6 A-both.num & python3 start.py XA.bps XA-hold.num 6e6 3e5 seed:1000 A-seed.num & python3 start.py XA.bps XA-hold.num 6e6 3e5 hold:0.6 A-hold.num & wait
$T on spec3.json XA.num 128 1317613 3000000 $W A-b > A-b.txt 2>&1 &
$T on spec3.json A-both.num 128 1317613 2700000 $W A-both > A-both.txt 2>&1 &
$T on spec3.json A-seed.num 128 1317613 2700000 $W A-seed > A-seed.txt 2>&1 &
$T on spec3.json A-hold.num 128 1317613 2700000 $W A-hold > A-hold.txt 2>&1 &
wait; cat A-*.txt; date -u +%T
