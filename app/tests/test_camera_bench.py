"""The camera image benchmark (tools/camera_bench.py, R13): fixture markers, the camera-image
importer, the false-positive split, and the whole make / show (mss under Xvfb) / score path on
simulated camera images. No camera is opened anywhere."""
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from tools.camera_bench import (CAM_CROP, CAM_STRAIGHT, DRAWN, FALSE_POSITIVE, MSS, composite, crop, detect,
                                frame_for, homography, import_camera, outcome4, straighten)
from tools.fieldscore import CORRECT, INCORRECT, MISSING

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _table(w=640, h=450, seed=0):
    rng = np.random.default_rng(seed)
    img = np.full((h, w, 3), (40, 90, 40), np.uint8)
    for k in range(12):
        x, y = int(rng.integers(20, w - 120)), int(rng.integers(30, h - 20))
        cv2.putText(img, f"${int(rng.integers(1, 9999))}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (240, 240, 240), 2)
    return img


def _photo(comp, rotate=False, blur=1.0, seed=0):
    """A camera-like view of the shown picture: tilted, smaller or larger, blurred, noisy, on a desk."""
    rng = np.random.default_rng(seed)
    H, W = comp.shape[:2]
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dst = np.float32([[150, 120], [1150, 160], [1120, 860], [170, 820]]) + rng.normal(0, 8, (4, 2)).astype(np.float32)
    img = cv2.warpPerspective(comp, cv2.getPerspectiveTransform(src, dst), (1300, 1000), borderValue=(60, 50, 40))
    img = cv2.GaussianBlur(img, (0, 0), blur)
    img = np.clip(img.astype(np.float32) * 0.85 + 25 + rng.normal(0, 3, img.shape), 0, 255).astype(np.uint8)
    return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE) if rotate else img


def test_markers_name_the_fixture_and_straighten_the_table():
    drawn = _table()
    comp, fr = composite(drawn, 37)
    assert comp.shape[:2] == (fr.size[1], fr.size[0])
    b = fr.border
    assert np.array_equal(comp[b:b + fr.h, b:b + fr.w], drawn)  # the table itself is untouched
    for rotate in (False, True):
        photo = _photo(comp, rotate=rotate)
        got = detect(photo)
        assert got is not None and got[0] == 37
        G = homography(got[1], fr)
        assert G is not None
        flat = straighten(photo, G, fr)
        assert flat.shape == drawn.shape
        # the brightness change and blur of the "camera" stay; the geometry is the drawn picture's
        a = cv2.GaussianBlur(drawn, (0, 0), 2).astype(np.float32) * 0.85 + 25
        assert float(np.abs(cv2.GaussianBlur(flat, (0, 0), 1.5).astype(np.float32) - a).mean()) < 12
    # the seat plates follow the table into the cropped camera image
    photo = _photo(comp)
    G = homography(detect(photo)[1], fr)
    img, plates = crop(photo, G, fr, [(320.0, 225.0, 100.0, 40.0)])
    cx, cy, w, h = plates[0]
    assert 0.35 < cx / img.shape[1] < 0.65 and 0.35 < cy / img.shape[0] < 0.65 and w > h > 0


def test_a_change_of_fixture_or_a_stray_marker_is_handled():
    drawn = _table()
    a, fr = composite(drawn, 3)
    b, _ = composite(drawn, 4)
    half = a.copy()
    half[:, half.shape[1] // 2:] = b[:, b.shape[1] // 2:]  # a video frame caught half way
    assert detect(_photo(half)) is None
    # one stray marker inside the table (a graphic that happens to look like one) is ignored
    stray = a.copy()
    mk = cv2.aruco.generateImageMarker(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_1000), 900, 70)
    stray[200:270, 300:370] = mk[:, :, None]
    got = detect(_photo(stray))
    assert got is not None and got[0] == 3
    assert detect(_photo(np.full_like(a, 255))) is None  # no markers at all


def test_importer_reads_photos_and_videos_and_refuses_heic(tmp_path):
    drawn = _table()
    for i in (0, 1):
        cv2.imwrite(str(tmp_path / f"IMG_{i}.jpg"), _photo(composite(drawn, i)[0], seed=i))
    cv2.imwrite(str(tmp_path / "IMG_1b.jpg"), _photo(composite(drawn, 1)[0], seed=9))  # a second photo of 1
    cv2.imwrite(str(tmp_path / "IMG_x.jpg"), _photo(np.full((500, 700, 3), 200, np.uint8)))  # no fixture
    vw = cv2.VideoWriter(str(tmp_path / "run.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (1300, 1000))
    for i in (2, 3):
        p = _photo(composite(drawn, i)[0], seed=i)
        for _ in range(6):
            vw.write(p)
    vw.release()
    (tmp_path / "notes.txt").write_text("not a picture")
    shots, notes = import_camera([str(tmp_path)])
    assert sorted(shots) == [0, 1, 2, 3]
    assert shots[1].source == "IMG_1.jpg"  # the first image of a fixture is kept
    assert shots[2].source.startswith("run.mp4 frame ") and int(shots[2].source.split()[-1]) == 3  # middle frame
    assert notes["second images of a fixture (not used)"] == 1 and notes["photos with no single fixture"] == 1
    assert notes["video frames"] == 12
    heic = tmp_path / "IMG_9.HEIC"
    heic.write_bytes(b"\0" * 16)
    with pytest.raises(ValueError, match="sips"):
        import_camera([str(heic)])


def test_false_positives_are_told_apart_from_misreads():
    f = lambda name, outcome, truth: SimpleNamespace(name=name, outcome=outcome, truth=truth)  # noqa: E731
    assert outcome4(f("seat", INCORRECT, None)) == FALSE_POSITIVE  # an extra seat
    assert outcome4(f("board rank", INCORRECT, None)) == FALSE_POSITIVE  # a card where none is
    assert outcome4(f("bet", INCORRECT, 0.0)) == FALSE_POSITIVE  # a bet where none is
    assert outcome4(f("hero to act", INCORRECT, False)) == FALSE_POSITIVE
    assert outcome4(f("acting seat", INCORRECT, None)) == FALSE_POSITIVE
    assert outcome4(f("bet", INCORRECT, 20.0)) == INCORRECT  # a wrong amount
    assert outcome4(f("stack", MISSING, 100.0)) == MISSING
    assert outcome4(f("pot", CORRECT, 10.0)) == CORRECT


@pytest.mark.skipif(not shutil.which("xvfb-run") or sys.platform == "darwin", reason="needs Xvfb")
def test_make_show_and_score_on_simulated_camera_images(tmp_path):
    from app.vision.ocr import FallbackOcr
    from tools.camera_bench import load, make, score

    d = str(tmp_path / "bench")
    n = make(d, ["wireframe"], 1, 1, 6)
    assert n >= 6
    # the mss reference, on a virtual display
    out = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 2560x1600x24", sys.executable, "tools/camera_bench.py",
                          "show", d, "--interval", "0", "--countdown", "0"], cwd=ROOT, capture_output=True,
                         text=True, timeout=300, env={**os.environ, "QT_QPA_PLATFORM": "xcb"})
    assert out.returncode == 0, out.stderr[-2000:]
    assert f"'grabbed': {n}" in out.stdout
    fixtures = load(d)["fixtures"]
    first = cv2.imread(os.path.join(d, "fixtures", "0000.png"))
    assert np.array_equal(cv2.imread(os.path.join(d, "mss", "0000.png")), first)
    # "camera" images of the first five fixtures only: the rest can't be paired and aren't scored
    cam = tmp_path / "camera"
    cam.mkdir()
    for fx in fixtures[:5]:
        i = fx["index"]
        img = cv2.imread(os.path.join(d, "fixtures", f"{i:04d}.png"))
        big = cv2.resize(composite(img, i)[0], None, fx=1.4, fy=1.4, interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(str(cam / f"IMG_{i:04d}.jpg"), _photo(big, blur=0.8, seed=i), [cv2.IMWRITE_JPEG_QUALITY, 92])
    rep = str(tmp_path / "report")
    text = score(d, [str(cam)], out=rep, ocr=FallbackOcr("auto"))
    assert f"fixtures: {n}; scored (every source has it): 5; not scored: no camera image {n - 5}" in text
    for s in (DRAWN, MSS, CAM_STRAIGHT, CAM_CROP):
        assert f"## {s}" in text
    for cat in ("cards (rank and suit)", "ranks", "suits", "stacks", "bets", "pot", "positions",
                "action indicators", "**overall**"):
        assert f"| {cat} |" in text
    assert "false positive" in text and "against mss, field by field" in text
    # every submitted fixture is counted: a camera source without an image of one reads nothing
    assert f"## Every submitted fixture ({n}: shown and grabbed through mss)" in text
    for s in (CAM_STRAIGHT, CAM_CROP):
        assert f"| {s} | 5/{n} |" in text
    for s in (DRAWN, MSS):
        assert f"| {s} | {n}/{n} |" in text
    assert "## Camera image quality (5 images with fitting markers)" in text
    assert "| button (its seat's position, in positions) |" in text
    # mss gave the drawn pixels, so it read exactly as drawn
    rows = lambda name: [r for r in text.split(f"## {name}\n")[1].split("\n## ")[0].splitlines()  # noqa: E731
                         if r.startswith("|")]
    assert rows(DRAWN) == rows(MSS)
    lines = open(os.path.join(rep, "fields.jsonl")).read().splitlines()
    assert len(lines) == 5 * 4


def test_synthetic_photos_go_through_the_same_import(tmp_path):
    """camera_bench synth: simulated camera photos of each fixture, framed by its markers, saved
    with their parameters; the importer finds every fixture in them as it does in iPhone photos,
    and the straightened table comes back close to the drawn one."""
    import json
    import pickle

    from app.tests.demo_table import SeatView, TableView, layouts, render
    from tools.camera_bench import synth

    d = tmp_path / "bench"
    (d / "fixtures").mkdir(parents=True)
    seats = [SeatView(n, 200.0, 0.0) for n in ["You", "Marlow", "Quinn", "Jasper", "Rhea", "Toby"]]
    drawn = []
    for i in range(3):
        view = TableView(seats, ["As", "Kd"], ["2c", "7h", "Ts"][:i + 1], 30.0, 1, 3, [], 12)
        img = render(view, layouts()["wireframe"])[0]
        cv2.imwrite(str(d / "fixtures" / f"{i:04d}.png"), img)
        drawn.append(img)
    with open(d / "fixtures.pkl", "wb") as fh:
        pickle.dump({"version": 1, "fixtures": [{"index": i} for i in range(3)], "setup": {}}, fh)
    done = synth(str(d), ["uvc-mjpeg", "phone-nominal"], seed=4)
    assert done == {"uvc-mjpeg": 3, "phone-nominal": 3}
    for prof in done:
        folder = d / "synthetic" / prof
        rows = [json.loads(x) for x in (folder / "params.jsonl").read_text().splitlines()]
        assert [r["fixture"] for r in rows] == [0, 1, 2] and all(r["seed"] == 4 and r["profiles_sha256"] for r in rows)
        shots, notes = import_camera([str(folder)])
        assert sorted(shots) == [0, 1, 2], notes
        for i, shot in shots.items():
            fr = frame_for(drawn[i].shape[1], drawn[i].shape[0])
            G = homography(shot.places, fr)
            assert G is not None
            flat = straighten(shot.image, G, fr)
            assert flat.shape == drawn[i].shape
            assert float(np.abs(flat.astype(np.float32) - drawn[i].astype(np.float32)).mean()) < 30
    # the same seed gives the same photos, bit for bit
    again = synth(str(d), ["phone-nominal"], seed=4, out=str(tmp_path / "again"))
    assert again == {"phone-nominal": 3}
    a = cv2.imread(str(d / "synthetic" / "phone-nominal" / "IMG_0001.png"))
    b = cv2.imread(str(tmp_path / "again" / "phone-nominal" / "IMG_0001.png"))
    assert np.array_equal(a, b)
