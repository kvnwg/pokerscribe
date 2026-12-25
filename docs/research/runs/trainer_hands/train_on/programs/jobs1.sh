#!/bin/bash
cd /root/on; T=/root/hands-target/release/examples/train_on
cp $T ./train_on; T=./train_on
$T shape spec3.json shape3.csv
$T first spec3.json 128 1317601 6000000 XA > XA.txt 2> XA.err &
$T first spec3.json one 1317602 36000000 XB > XB.txt 2> XB.err &
$T first spec3.json 128 1317603 3000000 cA > cA.txt 2> cA.err &
wait; echo done
