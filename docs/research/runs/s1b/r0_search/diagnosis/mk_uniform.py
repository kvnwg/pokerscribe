"""A table strategy file with every probability 0 (docs/research/runs/s1b/r0_search/DIAGNOSIS.md,
"How the hands were recovered"). The file decodes as uniform at every information set, so
Strategy.probabilities lists every menu action of the node, in real chips, at any spot.

    python -I docs/research/runs/s1b/r0_search/diagnosis/mk_uniform.py SRC.bps OUT.bps

SRC is any strategy file of Mark 3's game (six players, 100bb, `six-lean`, small-blind limps):
here a lab file trained 100,000 iterations on k10 tables (`blueprint train`, seconds). The header
is kept, so the read rules and tables check as for SRC; the probabilities are zeroed and the
XXH64 checksum (seed 0, every byte before the last 8) redone. Needs `pip install xxhash`.
"""
import struct
import sys

import xxhash


def main():
    src, dst = sys.argv[1], sys.argv[2]
    b = open(src, "rb").read()
    assert b[:8] == b"PSBLUEP\n", "not a strategy file"
    header_len = struct.unpack("<I", b[12:16])[0]
    start = 16 + header_len
    body = bytearray(b[:-8])
    body[start:] = bytes(len(body) - start)
    digest = xxhash.xxh64(bytes(body), seed=0).intdigest()
    open(dst, "wb").write(bytes(body) + struct.pack("<Q", digest))
    print("wrote", dst, len(body) + 8, "bytes")


if __name__ == "__main__":
    main()
