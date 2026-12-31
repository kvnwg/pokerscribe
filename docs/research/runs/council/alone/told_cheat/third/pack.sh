#!/bin/bash
# The rows of this page into rows.tar.xz: bash pack.sh FOLDER, where FOLDER holds costume/, ahead/, rows/ and limping/.
here=$(cd "$(dirname "$0")" && pwd); to=$(mktemp -d)
python3 "$here/pack.py" "$1/costume" "$to/costume" kinds,bits
python3 "$here/pack.py" "$1/ahead" "$to/ahead" bits; rm -rf "$to/ahead/small-untold"
python3 "$here/pack.py" "$1/rows" "$to/rows" kinds
python3 "$here/pack.py" "$1/limping" "$to/limping" sums
tar --sort=name --mtime=2026-12-30 --owner=0 --group=0 -C "$to" -cJf "$here/rows.tar.xz" . && ls -l "$here/rows.tar.xz"; rm -rf "$to"
