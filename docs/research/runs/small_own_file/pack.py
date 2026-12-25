"""How much a general packer still gets out of a small file, in blocks: python3 pack.py FILE BLOCK..."""
import sys, struct, zlib, lzma, time, random
d = open(sys.argv[1], "rb").read(); h = struct.unpack("<I", d[12:16])[0]
n = [struct.unpack("<Q", d[len(d) - 104 + 8 * i:len(d) - 96 + 8 * i])[0] for i in range(12)]
rec = d[16 + h:16 + h + n[4]]; idx = d[16 + h + n[4]:-104]
random.seed(1)
for name, part in (("records", rec), ("index", idx)):
    for size in map(int, sys.argv[2:]):
        starts = range(0, len(part), size)
        some = starts if len(starts) * size < 40e6 else random.sample(starts, int(40e6 // size))
        raw = sum(len(part[a:a + size]) for a in some)
        for pack, f, g in (("zlib 6", lambda b: zlib.compress(b, 6), zlib.decompress), ("lzma", lambda b: lzma.compress(b, preset=6), lzma.decompress)):
            if pack == "lzma" and size < 65536: continue
            packed = [f(part[a:a + size]) for a in some]
            t = time.perf_counter(); [g(b) for b in packed]; t = time.perf_counter() - t
            print(f"{name} {len(part)} bytes, blocks of {size}, {pack}: {sum(map(len, packed)) / raw:.3f} of the size, {t / len(some) * 1e6:.0f} us to unpack one")
