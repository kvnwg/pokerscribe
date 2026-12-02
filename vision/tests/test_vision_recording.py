"""Recordings: only settled changes of the table are read, into a raw observation log."""
import numpy as np

from pokerscribe_vision.recording import ChangeSettings, changed_tiles, distinct_frames, _small


def _frames(seq):
    for k, img in enumerate(seq):
        yield 0.2 * k, img


def _table(card=False, x=0, chip=False):
    img = np.full((400, 640, 3), (30, 110, 60), np.uint8)
    if card:
        img[150:250, 200 + x:270 + x] = 245  # a card, possibly still sliding (x)
    if chip:
        img[300:320, 400:420] = (40, 40, 200)
    return img


def test_repeats_are_skipped_and_changes_kept_once_settled():
    still = [_table()] * 5
    sliding = [_table(True, x) for x in (120, 80, 40)]  # the card moving in: no state of its own
    landed = [_table(True)] * 4
    chip = [_table(True, chip=True)] * 4
    kept = list(distinct_frames(_frames(still + sliding + landed + chip), ChangeSettings()))
    assert len(kept) == 3  # the first frame, the card once it stopped, the chip
    idx = [i for _, i, _, _ in kept]
    # each kept frame shows the settled state: the card landed, then the chip
    assert idx[0] == 0
    assert len(still + sliding) <= idx[1] < len(still + sliding + landed)
    assert len(still + sliding + landed) <= idx[2] < len(still + sliding + landed + chip)


def test_a_change_outside_the_crop_does_not_count():
    a, b = _table(), _table()
    b[0:60, 0:100] = 255  # a webcam beside the table
    crop = lambda im: im[100:, 120:]  # noqa: E731
    kept = list(distinct_frames(_frames([a, a, b, b, b]), ChangeSettings(), crop))
    assert len(kept) == 1


def test_tiles_measure_local_change():
    a = _small(_table())
    b = _small(_table(chip=True))
    assert changed_tiles(a, a).sum() == 0
    assert 1 <= changed_tiles(a, b).sum() <= 2
