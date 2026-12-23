#!/bin/bash
# The outside bot on this machine only.   serve.sh DIR PORT [more flags of its server]
# DIR holds build/ (its compiled server), weights/ and data/ (README.md, "Steps").
# It runs in a network that has nothing but this machine's loopback, and as a user without rights.
set -eu; dir=$1; port=$2; shift 2; here=$(cd "$(dirname "$0")" && pwd)
export SHARINGAN_LOG=off
exec "$here/offline.sh" "$dir" setpriv --reuid=65534 --regid=65534 --clear-groups --no-new-privs \
  "$dir/build/release/sharingan-serve" --blueprint "$dir/weights/B-local-2e10.plcp" \
  --buckets "$dir/data/buckets-200" --sizing local --bind "127.0.0.1:$port" --no-auth \
  --rate-rps 1000000 --rate-burst 1000000 "$@"
