#!/bin/bash
# Dry run, step A: k200 bucket tables, then the 20bb blueprint (Phase 5's standard-k200 spec).
set -eu
E=/home/user/pokerscribe/engine/target/release
R=/home/user/pokerscribe/docs/research/runs/phase9/dryrun
log() { echo "$(date -u +%FT%TZ) $*" | tee -a /root/p9dry/log.txt; }
log "A1 k200 tables"
[ -f /root/abstraction/k200/river.bkt ] || [ -d /root/abstraction/k200 ] && ls /root/abstraction/k200 >/dev/null 2>&1 || true
$E/abstraction-build build --out /root/abstraction/k200 --buckets 200 >> /root/p9dry/k200.log 2>&1
log "A2 blueprint train"
$E/blueprint train --spec $R/blueprint-spec.json --dir /root/p9dry/bp --until 64000000 --every-minutes 10 >> /root/p9dry/bp.log 2>&1
log "A done"
