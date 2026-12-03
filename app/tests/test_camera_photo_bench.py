"""The free-form saved-photo benchmark (docs/research/CAPTURE_REQUIREMENTS.md, R13, Deliverable 2):
manual ground-truth labels, the loader and truth objects, the before/after geometry, and the
scorer over a tiny committed example set made from our own demo table and camera_sim. Runs in CI
with no external files."""
from __future__ import annotations

import json
import os

import cv2
import numpy as np

from tools.camera_labels import SCHEMA, build_truth, find_labels, load_label, normalized_and_raw
from tools.camera_photo_bench import (CONFIGS, blur_bucket, generate_examples, glare_bucket, score_labels)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXTURES = os.path.join(ROOT, "app", "tests", "data", "camera_photo_fixtures")


def test_buckets():
    assert blur_bucket(1.0).startswith("sharp") and blur_bucket(2.0).startswith("soft")
    assert blur_bucket(5.0).startswith("blurred") and blur_bucket(float("inf")) == "blurred"
    assert glare_bucket(0.0) == "none" and glare_bucket(0.01).startswith("low")
    assert glare_bucket(0.1).startswith("high")


def test_committed_fixtures_load_and_build_truth():
    labels = find_labels(FIXTURES)
    assert len(labels) >= 4
    for p in labels:
        lab = load_label(p)
        assert lab["schema"] == SCHEMA
        assert "demo_table" in lab["source"] and "ggpoker" not in lab["source"].lower()
        assert os.path.exists(os.path.join(FIXTURES, lab["image"]))
        t = build_truth(lab)
        assert t["h"].seats and callable(t["h"].position)
        assert t["h"].position(0) == lab["seats"][0]["position"]


def test_normalized_and_raw_geometry():
    """The before (raw crop) and after (flattened) reader inputs are built from the label without
    the recognizer; the after image is the table size, the before image is a crop of the photo."""
    lab = load_label([p for p in find_labels(FIXTURES) if "uvc-clean" in p][0])
    img = cv2.imread(os.path.join(FIXTURES, lab["image"]), cv2.IMREAD_COLOR)
    pix = normalized_and_raw(img, lab)
    tw, th = lab["table_rect"][2], lab["table_rect"][3]
    assert pix["after"]["image"].shape[:2] == (th, tw)  # flattened, cut to the table
    assert pix["after"]["quality"] is not None and not pix["after"]["reasons"]
    assert pix["before"]["image"] is not None and pix["before"]["image"].shape[:2] != (th, tw)
    assert len(pix["after"]["plates"]) == len(lab["seats"])


def test_score_labels_on_committed_fixtures():
    results, buckets, per_image = score_labels(FIXTURES)
    for cfg in CONFIGS:
        r = results[cfg]
        assert r.submitted == len(per_image) >= 4 and r.refused == 0
        acc = 100 * r.tally.total()["correct"] / max(1, sum(r.tally.total().values()))
        assert acc > 85.0, (cfg, acc)  # clean fixtures: the reader reads nearly everything
    assert buckets  # at least one glare/blur bucket populated
    assert all("after" in row and "before" in row for row in per_image)


def test_generate_examples_round_trips(tmp_path):
    n = generate_examples(str(tmp_path), profiles=("uvc-clean",), layout_names=("wireframe",), hands=1,
                          seed=1, limit=1)
    assert n == 1
    labels = find_labels(str(tmp_path))
    assert len(labels) == 1
    lab = load_label(labels[0])
    assert lab["normalize"]["corners"] and lab["table_rect"]
    img = cv2.imread(os.path.join(str(tmp_path), lab["image"]), cv2.IMREAD_COLOR)
    assert normalized_and_raw(img, lab)["after"]["image"] is not None
