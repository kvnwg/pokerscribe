"""How much of a small-form strategy file belongs to which street: sizes.py FILE... (the layout: engine/crates/blueprint/src/small.rs). MB of records, and of the index for that street's decisions
(53 bytes for 16), cut before the flop, the turn and the river, and whole; beside it what the packer xz makes of the records before the flop."""
import lzma, mmap, struct, sys
import numpy as np

for path in sys.argv[1:]:
    with open(path, "rb") as f:
        m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        assert m[:8] == b"PSBLUES\n", path
        head = struct.unpack("<I", m[12:16])[0]; start = 16 + head
        numbers = struct.unpack("<12Q", m[len(m) - 104:len(m) - 8]); decisions, records = numbers[2], numbers[4]
        rows = -(-decisions // 16); index = np.frombuffer(m, np.uint8, rows * 53, start + records).reshape(rows, 53)
        lengths = index[:, 5:37].copy().view("<u2").ravel()[:decisions].astype(np.int64); streets = (index[:, 37:53].ravel()[:decisions] >> 6)
        assert lengths.sum() == records, (lengths.sum(), records)
        by = [(int((streets == k).sum()), int(lengths[streets == k].sum())) for k in range(4)]
        sizes = np.cumsum([b + n * 53 / 16 for n, b in by]) / 1e6
        at = np.cumsum(lengths) - lengths; first = np.flatnonzero((streets == 0) & (lengths > 0))
        packed = len(lzma.compress(b"".join(m[start + at[i]:start + at[i] + lengths[i]] for i in first), preset=1)) / 1e6
        print(f"{path.split('/')[-2]}/{path.split('/')[-1]}: decisions {[n for n, _ in by]}; MB up to and with before the flop {sizes[0]:.2f} (packed {packed:.2f}), the flop {sizes[1]:.1f}, the turn {sizes[2]:.1f}, the river {sizes[3]:.1f}")
        del index, lengths, streets
