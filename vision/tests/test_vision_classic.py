"""The classic backend on our own demo table (app/tests/demo_table.py): integration with the
app's reader, the contract with the GameState the app builds from the same read, and a floor
under the accuracy. Synthetic pictures only."""
import json
import random

import jsonschema
import pytest

from app.vision.ocr import RapidOcrEngine
from pokerscribe_vision import SCHEMA_PATH, VisionConfig, create_engine, score_frame, score_frames
from pokerscribe_vision.backends.classic import ClassicBackend

from vision.bench.corpus import base_layouts, degrade, random_view, render, suite, truth_of

needs_ocr = pytest.mark.skipif(not RapidOcrEngine.available(), reason="RapidOCR not installed")
SCHEMA = json.loads(SCHEMA_PATH.read_text())


@pytest.fixture(scope="module")
def engine():
    return create_engine("classic", VisionConfig(ocr_engine="rapidocr", debug=True))


@pytest.fixture(scope="module")
def frames(engine):
    items = list(suite("base", 1, 7, ["wireframe", "green", "avatars", "portrait"]))
    return [(name, img, truth, engine.recognize(img, frame_id=name)) for name, img, truth in items]


@needs_ocr
def test_every_frame_matches_the_published_schema(frames):
    v = jsonschema.Draft202012Validator(SCHEMA)
    for name, _, _, frame in frames:
        assert not frame.errors, name
        v.validate(frame.to_dict())


@needs_ocr
def test_the_values_are_the_ones_the_app_reads(frames):
    """Backward compatibility: the vision frame and the app's GameState come from one read and
    say the same. Field.auto and the engine apply the same 0.70 threshold."""
    for name, _, _, frame in frames:
        st = frame.native.state
        hero = [f.value for f in st.hero_cards if f.known]
        assert sorted(frame.values("hero_card")) == sorted(hero), name
        assert frame.values("board_card") == [f.value for f in st.board if f.known], name
        assert frame.value("pot") == (st.pot.value if st.pot.known else None), name
        for p in st.players:
            if p.seat < 0:  # your seat added without a plate read
                continue
            i = p.seat
            assert frame.value("stack", seat=i) == (p.stack.value if p.stack.known else None), (name, i)
            bet = frame.value("bet", seat=i)
            if bet is not None:
                assert p.bet.known and p.bet.value == bet, (name, i)


@needs_ocr
def test_accuracy_floor_on_the_demo_layouts(frames):
    """A floor, well under the baseline (docs/research/runs/vision/baseline.md), so a change that
    breaks reading shows here; the benchmark measures the real numbers."""
    s = score_frames([(frame, truth) for _, _, truth, frame in frames]).overall()
    assert s.precision >= 0.97, s.to_dict()
    assert s.recall >= 0.90, s.to_dict()


@needs_ocr
def test_debug_has_the_intermediate_results(frames):
    _, _, _, frame = frames[0]
    assert frame.debug["card_candidates"] and frame.debug["ocr_boxes"]
    assert set(frame.debug) >= {"pictures", "table_center", "ocr_engine"}


def test_without_ocr_cards_still_read_and_nothing_is_made_up():
    lay = base_layouts(["wireframe"])["wireframe"]
    view = random_view(random.Random(3), lay, 5)
    img, meta = render(view, lay)
    frame = create_engine(ClassicBackend(), VisionConfig(ocr_engine="none")).recognize(img)
    assert not frame.errors
    assert "No OCR engine" in " ".join(frame.warnings)
    assert frame.of_type("stack") == [] and frame.of_type("pot") == []
    truth = truth_of(view, lay, meta)
    assert set(frame.values("hero_card")) <= set(truth["hero_cards"])
    assert set(frame.values("board_card")) <= set(truth["board"])


def test_corpus_is_reproducible_and_consistent():
    a = [(n, t) for n, _, t in suite("base", 2, 11, ["green", "stock"])]
    b = [(n, t) for n, _, t in suite("base", 2, 11, ["stock"])]
    assert [x for x in a if "stock" in x[0]] == b  # an item doesn't depend on which others are drawn
    for _, t in a:
        cards = t["hero_cards"] + t["board"]
        assert len(set(cards)) == len(cards) and len(t["board"]) in (0, 3, 4, 5)
        assert t["acting_seat"] is None or t["seats"][t["acting_seat"]]["state"] == "in_hand"
        assert t["hero_to_act"] == (t["acting_seat"] == 0)


def test_degradations_keep_the_picture_size():
    lay = base_layouts(["wireframe"])["wireframe"]
    img, _ = render(random_view(random.Random(1), lay, 1), lay)
    for kind in ("lowcontrast", "blur", "noise", "jpeg40"):
        out = degrade(img, kind, random.Random(2))
        assert out.shape == img.shape and out.dtype == img.dtype and (out != img).any()


# ---- regressions from Kevin's outside screenshots (VISION_PLAN.md B1 to B3), drawn on our table
WRONG = ("incorrect", "false_positive")


def _wild(names, frames=2, seed=11):
    from vision.bench.corpus import suite as _suite

    return [it for it in _suite("wild", frames, seed) if it[0].split("/")[1] in names]


@needs_ocr
def test_eleven_seats_are_read_not_refused(engine):
    """An 11-seat table failed the whole read ("At most 10 players are supported")."""
    for name, img, truth in _wild({"eleven"}, frames=1):
        f = engine.recognize(img, frame_id=name)
        assert not f.errors, f.errors
        assert len(f.seats) == 11
        pos = {d.seat: d.value for d in f.of_type("position") if d.value}
        assert len(pos) in (0, 11) and len(set(pos.values())) == len(pos)


@needs_ocr
def test_action_tags_are_actions_not_folds_or_seats(engine):
    """CALL, RAISE, ALL-IN and SMALL BLIND tags: the players who called or raised were shown as
    folded, a tag over a picture was ignored, a tag under a plate became a seat of its own, and
    a green tag was taken for the turn timer. No wrong seat, state or acting seat may come back."""
    items = _wild({"tags_plate", "tags_plate_nobacks", "tags_avatar"})
    bad = []
    for name, img, truth in items:
        f = engine.recognize(img, frame_id=name)
        sc = score_frame(f, truth)
        bad += [f"{name}: {m.category} {m.outcome} {m.detail}" for m in sc.mistakes
                if m.outcome in WRONG and m.category in ("seat", "seat_state", "acting_seat")]
    assert not bad, bad


def test_positions_beyond_ten_seats():
    from pokerscribe_vision.derive import positions

    p = positions(list(range(11)), 0)
    assert p[0] == "BTN" and p[1] == "SB" and p[2] == "BB" and p[3] == "UTG" and p[10] == "CO"
    assert len(set(p.values())) == 11
