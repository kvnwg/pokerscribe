#!/bin/bash
# Two arms on the judged L-S command (100 deals, 2 threads each): A with the caches' 1,024 entries,
# B with 8. stderr carries MEMPROBE lines (every 200 solves: RSS and cache entries/inserts).
SP=$SP
M=$SP/memprobe
cd $SP/s1b_lab
S="search6:lab_n.bps?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1"
arm() {
  env $2 nice -n 10 $M/search.probe lbr6 --against "$S" --settings wide-t --players 6 --deals 100 \
    --seed 1301632 --threads 2 --tables /root/abstraction/k10 --out $M/$1.json --deal-rows $M/$1.csv \
    > $M/$1.out 2> $M/$1.err &
  echo $! > $M/$1.pid
}
arm A S6_CACHE=1024
arm B S6_CACHE=8
while pgrep -f search.probe > /dev/null; do
  for a in A B; do
    p=$(cat $M/$a.pid); r=$(awk '/VmRSS/ {print $2}' /proc/$p/status 2>/dev/null)
    [ -n "$r" ] && echo "$(date -u +%T) $a rss_kb $r rows $(($(wc -l < $M/$a.csv 2>/dev/null || echo 1) - 1)) cpu $(ps -o times= -p $p)" >> $M/rss.log
  done
  free -m | awk -v t="$(date -u +%T)" '/^Mem:/ {print t, "used MB", $3, "available MB", $7}' >> $M/free.log
  sleep 20
done
echo done >> $M/rss.log
