#!/bin/bash
# offline.sh DIR COMMAND...: run a command in a network that holds only this machine's loopback.
# The first call makes the network and keeps it in DIR/netns.pid; every later call joins it. Needs root.
set -eu; dir=$1; shift; pid=$dir/netns.pid; here=$(cd "$(dirname "$0")" && pwd)
if ! { [ -f "$pid" ] && kill -0 "$(cat "$pid")" 2>/dev/null; }; then
  setsid unshare -n bash -c "python3 -I '$here/lo_up.py'; exec sleep infinity" >/dev/null 2>&1 &
  echo $! > "$pid"; sleep 1
fi
exec nsenter -t "$(cat "$pid")" -n "$@"
