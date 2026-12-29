"""Cuts a patch (engine/crates/search/src/patch.rs) down to some of its lines: cut.py IN OUT RAISES keeps those with at least so many raises before
the one who is to act, so 2 leaves out every answer to a first raise. The file answers elsewhere."""
import struct, sys

b = open(sys.argv[1], "rb").read(); least = int(sys.argv[3]); at = 8
assert b[:8] == b"PSPATCH1"
for _ in range(2): at += 4 + struct.unpack_from("<I", b, at)[0]
head, count, at = b[:at], struct.unpack_from("<I", b, at)[0], at + 4
kept = []
for _ in range(count):
    start, words = at, []
    for _ in range(2):
        n = b[at]; words.append(struct.unpack_from(f"<{n}H", b, at + 1)); at += 1 + 2 * n
    at += 4 * 169 * len(words[1])
    if sum(w > 1 for w in words[0]) >= least: kept.append(b[start:at])
assert at == len(b)
open(sys.argv[2], "wb").write(head + struct.pack("<I", len(kept)) + b"".join(kept))
print(f"{len(kept)} of {count} lines")
