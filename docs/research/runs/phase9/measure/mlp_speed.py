"""Time a plain MLP forward pass at the value networks' sizes (Phase 9 sizing only).

Random weights: speed doesn't depend on them. numpy's BLAS stands in for the Rust forward pass
the plan builds. Usage: python3 mlp_speed.py
"""

import time

import numpy as np

INPUTS = 2 * 1326 + 52 + 4 + 1  # both ranges, board one-hots (flop-sized here), pot
OUTPUTS = 2 * 1326  # both players' values
SIZES = {"S 4x512": (512, 4), "M 6x1024": (1024, 6), "L 6x1536": (1536, 6)}


def layers(hidden, depth):
    rng = np.random.default_rng(0)
    dims = [INPUTS] + [hidden] * depth + [OUTPUTS]
    return [(rng.standard_normal((a, b)) * 0.01).astype(np.float32) for a, b in zip(dims[:-1], dims[1:])]


def forward(weights, x):
    for i, w in enumerate(weights):
        x = x @ w
        if i < len(weights) - 1:
            np.maximum(x, 0, out=x)
    return x


def main():
    for name, (hidden, depth) in SIZES.items():
        weights = layers(hidden, depth)
        params = sum(w.size for w in weights)
        for batch in (1, 20, 960):
            x = np.random.default_rng(1).random((batch, INPUTS), dtype=np.float32)
            forward(weights, x)
            n, start = 0, time.perf_counter()
            while time.perf_counter() - start < 1.5:
                forward(weights, x)
                n += 1
            dt = (time.perf_counter() - start) / n
            print(f"{name}: {params / 1e6:.1f}M parameters, batch {batch}: {dt * 1e3:.2f} ms a batch, "
                  f"{2 * params * batch / dt / 1e9:.0f} GFLOPS, {dt / batch * 1e6:.0f} us an evaluation")


if __name__ == "__main__":
    main()
