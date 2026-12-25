cd /root/on; /root/hands-target/release/abstraction-build build --out /root/abstraction/k20s --buckets 20 --seed 1317628 --threads 4 > k20s.log 2>&1; tail -1 k20s.log
sed 's/k20/k20s/' spec6.json > spec6s.json; ./train_on2 first spec6s.json 128 1317629 10000000 S20; rm S20.num; date -u +%T
