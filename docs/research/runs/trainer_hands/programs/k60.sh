#!/bin/bash
# k60.sh : 60 card groups, built as the project's 200 are
cd /home/user/pokerscribe/engine
target/release/abstraction-build build --out /root/abstraction/k60 --buckets 60 > /root/hands/k60.log 2>&1 && target/release/abstraction-build check /root/abstraction/k60 >> /root/hands/k60.log 2>&1; echo "$(date -u +%T) k60 exit $?" >> /root/hands/k60.log
