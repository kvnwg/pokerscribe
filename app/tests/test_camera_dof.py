"""Blur that varies across the picture: the camera simulator's depth of field
(app/tests/camera_sim.py; docs/research/CAPTURE_REQUIREMENTS.md, section 4, the degradation set).
A thin lens focused at distance z_f blurs a point at distance z by a sigma proportional to
|1 - z_f / z|, so a tilted screen is sharp where the camera focused and softer away from it."""
from __future__ import annotations

import json

import cv2
import numpy as np
import pytest

from app.capture.normalize import blur_of, warp_to_screen
from app.tests import camera_sim
from app.tests.camera_sim import CameraProfile, CameraRig, load_profiles, varying_blur

TABLE = (1280, 900)


def _profile(**over) -> CameraProfile:
    """A tilted phone with every nuisance but the optics off."""
    params = dict(load_profiles()["phone-nominal"].params)
    params.update(dict(fill=0.7, yaw_deg=[25.0, 25.0], pitch_deg=[0.0, 0.0], roll_deg=[0.0, 0.0], offset=[0.0, 0.0],
                       jitter_px=0.0, k1=0.0, defocus=[0.0, 0.0], exposure=[1.0, 1.0], exposure_jitter=0.0,
                       cast=0.0, black_level=[0.0, 0.0], vignette=0.0, cam_gamma=2.2, read_noise=0.0,
                       shot_noise=0.0, moire=0.0, jpeg_quality=None, glare_prob=0.0, mix=[], motion_prob=0.0,
                       dof_px=0.0, focus_at=[0.5, 0.5]))
    params.update(over)
    return CameraProfile("dof-test", "phone", params)


def _edges(size, step=24):
    """Black and white squares: sharp edges everywhere, both directions."""
    w, h = size
    ys, xs = np.mgrid[0:h, 0:w]
    board = (((xs // step) + (ys // step)) % 2 * 255).astype(np.uint8)
    return cv2.cvtColor(board, cv2.COLOR_GRAY2BGR)


# ----------------------------------------------------------------- the blur itself
def test_varying_blur_with_one_sigma_is_the_plain_blur():
    img = _edges((200, 120)).astype(np.float32) / 255.0
    sig = np.full(img.shape[:2], 1.25, np.float32)  # exact in float32
    assert np.array_equal(varying_blur(img, sig), cv2.GaussianBlur(img, (0, 0), 1.25))
    assert np.array_equal(varying_blur(img, np.zeros(img.shape[:2], np.float32)), img)


def test_varying_blur_follows_the_map_between_its_levels():
    img = _edges((400, 160), step=16).astype(np.float32) / 255.0
    h, w = img.shape[:2]
    sig = np.tile(np.linspace(0.6, 2.6, w, dtype=np.float32), (h, 1))  # a ramp, levels 0.2 apart
    out = varying_blur(img, sig)
    worst = 0.0
    for x in range(40, w - 40, 7):  # each column against the exact blur at its own sigma
        exact = cv2.GaussianBlur(img, (0, 0), float(sig[0, x]))
        worst = max(worst, float(np.abs(out[20:-20, x] - exact[20:-20, x]).max()))
    assert worst < 0.02  # within 2% of the light range of the exact blur, at 0.2 px between levels


# ----------------------------------------------------------------- off by default, and seeded
@pytest.mark.parametrize("name", ["phone-nominal", "phone-hard", "bad"])
def test_without_depth_of_field_every_draw_and_picture_is_as_before(name):
    """A profile without dof_px gives the picture it gave before the depth of field existed:
    the focus draws come from their own stream and the old blur runs unchanged."""
    img = cv2.resize(_edges(TABLE), TABLE)
    base = load_profiles()[name]
    old = dict(base.params)
    old.pop("dof_px", None)
    old.pop("focus_at", None)
    zero = dict(old, dof_px=0.0)
    on = dict(base.params)
    a = CameraRig(CameraProfile(name, "phone", old), 3, TABLE)
    b = CameraRig(CameraProfile(name, "phone", zero), 3, TABLE)
    c = CameraRig(CameraProfile(name, "phone", on), 3, TABLE)
    for k in a.run:
        if k not in ("dof_px", "focus_at"):
            assert a.run[k] == b.run[k] == c.run[k]  # the depth of field moves no other draw
    assert np.array_equal(a.shoot(img, 4).frame, b.shoot(img, 4).frame)
    assert np.array_equal(c.shoot(img, 4).frame, CameraRig(CameraProfile(name, "phone", on), 3, TABLE).shoot(img, 4).frame)


def test_the_shot_records_the_focus_and_the_blur_range():
    rig = CameraRig(_profile(dof_px=[3.0, 3.0], focus_at=[0.2, 0.8], defocus=[0.4, 0.4]), 2, TABLE)
    shot = rig.shoot(cv2.resize(_edges(TABLE), TABLE), 0)
    lo, hi = shot.params["blur_range"]
    assert lo >= 0.4 - 1e-6 and hi > lo + 0.3
    assert rig.run["dof_px"] == 3.0 and 0.2 <= rig.run["focus_at"][0] <= 0.8
    json.dumps({"run": rig.run, "params": {k: v for k, v in shot.params.items()}})  # recorded as is


# ----------------------------------------------------------------- the model
def test_depth_matches_the_projective_geometry():
    """For a plane, the local area magnification of its homography goes as 1 / z^3, so the depth
    ratio the blur uses can be checked against the homography the rig draws with."""
    rig = CameraRig(_profile(yaw_deg=[22.0, 22.0], pitch_deg=[-12.0, -12.0], roll_deg=[3.0, 3.0],
                             dof_px=[1.0, 1.0], focus_at=[0.3, 0.6]), 9, TABLE)
    H = rig._frame_h((0.0, 0.0))

    def mag(x, y, e=0.5):
        p = np.array([[[x - e, y - e]], [[x + e, y - e]], [[x - e, y + e]]], np.float64)
        q = cv2.perspectiveTransform(p, H).reshape(3, 2)
        a, b = q[1] - q[0], q[2] - q[0]
        return abs(a[0] * b[1] - a[1] * b[0]) / (2 * e) ** 2

    bz = rig.bezel_px
    dw, dh = rig.desktop_size
    fx, fy = rig.run["focus_at"]
    xf, yf = bz + fx * dw - 0.5, bz + fy * dh - 0.5
    for sx, sy in [(0.05, 0.05), (0.95, 0.1), (0.5, 0.95), (0.9, 0.9)]:
        x, y = bz + sx * dw - 0.5, bz + sy * dh - 0.5
        ratio = (mag(x, y) / mag(xf, yf)) ** (1.0 / 3.0)  # z_f / z
        assert rig._depth(np.float64(xf), np.float64(yf)) / rig._depth(np.float64(x), np.float64(y)) == \
            pytest.approx(ratio, rel=1e-3)
        expect = abs(1.0 - ratio)  # dof_px 1, defocus 0
        assert float(rig.blur_sigma(np.float64(x), np.float64(y))) == pytest.approx(expect, rel=1e-3, abs=1e-6)
    assert float(rig.blur_sigma(np.float64(xf), np.float64(yf))) == pytest.approx(0.0, abs=1e-9)


def test_a_tilted_screen_is_sharp_where_focused_and_soft_away():
    """Measured on the straightened picture: with the depth of field the side away from the
    focus is clearly blurrier than the focused side; without it the two sides differ only by the
    resampling."""
    desk = _edges(TABLE, step=20)

    def sides(**over):
        rig = CameraRig(_profile(**over), 4, TABLE)
        shot = rig.shoot(desk, 0)
        flat = cv2.cvtColor(warp_to_screen(shot.frame, rig.desktop_corners(), rig.desktop_size), cv2.COLOR_BGR2GRAY)
        x, y, w, h = rig.table_rect
        left = flat[y + h // 4:y + 3 * h // 4, x + w // 20:x + w // 4]
        right = flat[y + h // 4:y + 3 * h // 4, x + 3 * w // 4:x + 19 * w // 20]
        return rig, blur_of(left), blur_of(right)

    rig, l0, r0 = sides(focus_at=[0.1, 0.1])
    rig, l1, r1 = sides(dof_px=[8.0, 8.0], focus_at=[0.1, 0.1])  # focused on the left
    assert abs(r0 - l0) < 0.35
    bz = rig.bezel_px
    dw, dh = rig.desktop_size
    sig = [float(rig.blur_sigma(np.float64(bz + s * dw), np.float64(bz + 0.5 * dh))) for s in (0.15, 0.85)]
    assert sig[1] > sig[0] + 1.0  # the model's own figure: the right is far from the focus
    assert r1 > l1 + 0.6 and r1 > r0 + 0.6  # and the picture shows it
    assert abs(l1 - l0) < 0.4  # the focused side stays about as sharp


def test_phone_hard_blur_varies_and_phone_nominal_barely():
    """The committed profiles: a phone's depth of field at desk distance is deep, so the blur
    hardly varies square on and varies by a few tenths of a pixel at phone-hard's tilt."""
    def spread(name, seed):
        rig = CameraRig(load_profiles()[name], seed, TABLE)
        bz = rig.bezel_px
        dw, dh = rig.desktop_size
        ys, xs = np.mgrid[0:dh:16, 0:dw:16]
        s = rig.blur_sigma(xs + bz, ys + bz)
        return float(s.max() - s.min())

    assert max(spread("phone-nominal", s) for s in range(1, 6)) < 0.1
    hard = [spread("phone-hard", s) for s in range(1, 6)]
    assert min(hard) > 0.05 and max(hard) > 0.2
    assert all(load_profiles()[n].params["dof_px"] for n in ("phone-nominal", "phone-hard", "bad"))
    assert camera_sim.load_profiles()["uvc-clean"].params["dof_px"] == 0.0
