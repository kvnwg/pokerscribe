"""The engine's value network file (``PSVNET1``, ``engine/crates/valuenet``), read and written
with numpy only.

Little-endian: the 8 bytes ``PSVNET1\\n``, the header's length (u32) and the header (JSON), then
each layer's weights (``[out][in]``, as ``torch.nn.Linear`` holds them) and biases as float32.
The header's fields are the engine's ``Header``, no more and no fewer (the engine refuses an
unknown field).
"""
from __future__ import annotations

import hashlib
import json
import struct
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

MAGIC = b"PSVNET1\n"
NUM_COMBOS = 1326
INPUTS = 2 * NUM_COMBOS + 52 + 1
OUTPUTS = 2 * NUM_COMBOS
BOARD_AT = 2 * NUM_COMBOS
POT_AT = 2 * NUM_COMBOS + 52
#: The engine's version of the standard naming of the suits (``valuenet::SUIT_RENAMING``).
SUIT_RENAMING = 1
KINDS = {"flop_end": 3, "turn": 4, "river": 5}
SIZES = {"S": [512] * 4, "M": [1024] * 6, "L": [1536] * 6}


@dataclass
class NetFile:
    kind: str
    hidden: list[int]
    #: ``(w, b)`` per layer: ``w`` float32 ``[out, in]``, ``b`` float32 ``[out]``.
    layers: list[tuple[np.ndarray, np.ndarray]]
    data_sha256: str = ""
    note: str = ""
    header: dict = field(default_factory=dict)

    def weights_bytes(self) -> bytes:
        out = bytearray()
        for w, b in self.layers:
            out += np.ascontiguousarray(w, dtype="<f4").tobytes()
            out += np.ascontiguousarray(b, dtype="<f4").tobytes()
        return bytes(out)

    def parameters(self) -> int:
        return sum(w.size + b.size for w, b in self.layers)


def dims(hidden: list[int]) -> list[int]:
    return [INPUTS, *hidden, OUTPUTS]


def check_shapes(kind: str, hidden: list[int], layers) -> None:
    if kind not in KINDS:
        raise ValueError(f"kind {kind!r}: one of {sorted(KINDS)}")
    if not hidden:
        raise ValueError("at least one hidden layer")
    d = dims(hidden)
    if len(layers) != len(d) - 1:
        raise ValueError(f"{len(layers)} layers for {len(d) - 1}")
    for (w, b), (n_in, n_out) in zip(layers, zip(d, d[1:])):
        if w.shape != (n_out, n_in) or b.shape != (n_out,):
            raise ValueError(f"a layer of {w.shape} and {b.shape}, expected {(n_out, n_in)} and {(n_out,)}")
        if not (np.isfinite(w).all() and np.isfinite(b).all()):
            raise ValueError("a weight is not finite")


def write(path: Path | str, net: NetFile) -> dict:
    """Writes ``net`` (whole, then renamed) and returns its header."""
    check_shapes(net.kind, net.hidden, net.layers)
    weights = net.weights_bytes()
    header = {
        "format": 1,
        "kind": net.kind,
        "inputs": INPUTS,
        "outputs": OUTPUTS,
        "hidden": [int(h) for h in net.hidden],
        "activation": "relu",
        "suit_renaming": SUIT_RENAMING,
        "data_sha256": net.data_sha256,
        "weights_sha256": hashlib.sha256(weights).hexdigest(),
        "note": net.note,
    }
    text = json.dumps(header, separators=(",", ":")).encode()
    path = Path(path)
    tmp = path.with_name(path.name + ".part")
    with open(tmp, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<I", len(text)))
        f.write(text)
        f.write(weights)
    tmp.replace(path)
    return header


def write_text(path: Path | str, text: str) -> None:
    """Writes ``text`` to ``path`` whole, then renamed (``NAME.part`` first, a name
    ``tools/cloud`` never uploads), so a stop never leaves half a file under its real name."""
    path = Path(path)
    tmp = path.with_name(path.name + ".part")
    tmp.write_text(text)
    tmp.replace(path)


def read(path: Path | str) -> NetFile:
    """Reads and checks a network file as the engine does: the format, the sizes, the suit
    renaming's version, the length and the weights' checksum."""
    data = Path(path).read_bytes()
    if len(data) < 12 or data[:8] != MAGIC:
        raise ValueError(f"{path}: not a value network file")
    (n,) = struct.unpack("<I", data[8:12])
    header = json.loads(data[12:12 + n])
    if header.get("format") != 1 or header.get("activation") != "relu":
        raise ValueError(f"{path}: only format 1 with relu")
    if header.get("inputs") != INPUTS or header.get("outputs") != OUTPUTS:
        raise ValueError(f"{path}: {header.get('inputs')} inputs, {header.get('outputs')} outputs")
    if header.get("suit_renaming") != SUIT_RENAMING:
        raise ValueError(f"{path}: suit renaming version {header.get('suit_renaming')}, this code has {SUIT_RENAMING}")
    body = data[12 + n:]
    if hashlib.sha256(body).hexdigest() != header.get("weights_sha256"):
        raise ValueError(f"{path}: the weights' checksum does not match")
    d = dims(header["hidden"])
    floats = np.frombuffer(body, dtype="<f4")
    want = sum(a * b + b for a, b in zip(d, d[1:]))
    if floats.size != want:
        raise ValueError(f"{path}: {floats.size} weights, the sizes need {want}")
    layers, at = [], 0
    for n_in, n_out in zip(d, d[1:]):
        w = floats[at:at + n_in * n_out].reshape(n_out, n_in).astype(np.float32)
        at += n_in * n_out
        b = floats[at:at + n_out].astype(np.float32)
        at += n_out
        layers.append((w, b))
    return NetFile(header["kind"], list(header["hidden"]), layers, header.get("data_sha256", ""),
                   header.get("note", ""), header)
