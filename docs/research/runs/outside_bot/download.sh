#!/bin/bash
# The outside bot's smallest weights, plain downloads of one fixed version, checked against its
# own list of checksums.   download.sh DIR      (needs 31 GB free in DIR)
set -euo pipefail; mkdir -p "$1/weights" "$1/data"; cd "$1/weights"
url=https://huggingface.co/markokraemer/sharingan-1/resolve/7cc90baa6c4350692668dd70e29601d5590a0d71
for f in SHA256SUMS.parts SHA256SUMS.models buckets-200.tar B-local-2e10.plcp.part-01 B-local-2e10.plcp.part-00; do
  curl -sSfL --retry 10 --retry-all-errors -C - -o "$f" "$url/$f"
done
sha256sum -c --ignore-missing SHA256SUMS.parts
# Joined in place, so the 28 GB are never on the disk twice.
cat B-local-2e10.plcp.part-01 >> B-local-2e10.plcp.part-00
rm B-local-2e10.plcp.part-01; mv B-local-2e10.plcp.part-00 B-local-2e10.plcp
sha256sum -c --ignore-missing SHA256SUMS.models
tar xf buckets-200.tar -C ../data --no-same-owner; chmod -R a+rX ../data
