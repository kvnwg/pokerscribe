"""Latency, CPU and memory of the engine over a set of images.

Wall time per frame (perf_counter), CPU time per frame (process_time: every thread of this
process, so OCR threads count and CPU can exceed wall time), and the process's peak resident
memory before and after (getrusage; Linux reports KiB, macOS bytes). The first frame is timed
apart: it loads models.
"""
from __future__ import annotations

import statistics
import sys
import time
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

import numpy as np

try:
    import resource
except ImportError:  # Windows
    resource = None  # type: ignore[assignment]

from .engine import VisionEngine
from .schema import FrameResult


def peak_rss_mb() -> Optional[float]:
    if resource is None:
        return None
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / (1024 * 1024) if sys.platform == "darwin" else r / 1024


def percentile(xs: List[float], q: float) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


@dataclass
class Timing:
    wall: List[float] = field(default_factory=list)
    cpu: List[float] = field(default_factory=list)
    stages: Dict[str, List[float]] = field(default_factory=dict)
    first_frame: Optional[float] = None
    failures: int = 0  # frames with errors (backend failed, bad image)
    invalid: int = 0  # frames where a consistency check failed
    rss_start_mb: Optional[float] = None
    rss_peak_mb: Optional[float] = None

    def record(self, frame: FrameResult, wall: float, cpu: float) -> None:
        self.wall.append(wall)
        self.cpu.append(cpu)
        for k, v in frame.timings.items():
            self.stages.setdefault(k, []).append(float(v))
        self.failures += bool(frame.errors)
        self.invalid += (not frame.errors) and (not frame.valid)

    def summary(self) -> dict:
        n = len(self.wall)
        mean_wall = statistics.fmean(self.wall) if n else 0.0
        mean_cpu = statistics.fmean(self.cpu) if n else 0.0
        return {
            "frames": n,
            "first_frame_s": None if self.first_frame is None else round(self.first_frame, 4),
            "latency_mean_s": round(mean_wall, 4),
            "latency_p50_s": round(percentile(self.wall, 0.50), 4),
            "latency_p95_s": round(percentile(self.wall, 0.95), 4),
            "latency_max_s": round(max(self.wall), 4) if n else 0.0,
            "cpu_mean_s": round(mean_cpu, 4),
            "cpu_utilisation": round(mean_cpu / mean_wall, 3) if mean_wall else None,
            "stages_mean_s": {k: round(statistics.fmean(v), 4) for k, v in sorted(self.stages.items())},
            "failure_rate": round(self.failures / n, 4) if n else 0.0,
            "invalid_rate": round(self.invalid / n, 4) if n else 0.0,
            "rss_start_mb": None if self.rss_start_mb is None else round(self.rss_start_mb, 1),
            "rss_peak_mb": None if self.rss_peak_mb is None else round(self.rss_peak_mb, 1),
        }


def timed_recognize(engine: VisionEngine, image: np.ndarray, timing: Timing, **kw) -> FrameResult:
    t0, c0 = time.perf_counter(), time.process_time()
    frame = engine.recognize(image, **kw)
    wall, cpu = time.perf_counter() - t0, time.process_time() - c0
    if timing.first_frame is None:
        timing.first_frame = wall  # model loading: kept out of the averages
    else:
        timing.record(frame, wall, cpu)
    timing.rss_peak_mb = peak_rss_mb()
    return frame


def run(engine: VisionEngine, images: Iterable[np.ndarray], warmup: bool = True) -> Timing:
    """Time the engine on these images. With warmup, the first image is read once first."""
    timing = Timing(rss_start_mb=peak_rss_mb())
    images = list(images)
    if warmup and images:
        timed_recognize(engine, images[0], timing)
    else:
        timing.first_frame = 0.0
    for img in images:
        timed_recognize(engine, img, timing)
    return timing
