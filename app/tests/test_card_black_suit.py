"""Clubs and spades: the pair blur and heavy JPEG swap. A black suit read with less than
BLACK_SUIT_MIN suit confidence is a guess, not a known card (phase 3c, 1 Dec 2026)."""
from app.vision.card_recognizer import CardRecognizer
from app.vision.cards import CardGlyphs


def classify_with(rec, rank, suit, rank_conf, suit_conf):
    rec._score = lambda g, use_learned=True: (rank, suit, rank_conf, suit_conf, None, None, "black" if suit in "cs" else "red")
    rec._exact = lambda g: None
    rec._colors_disagree = lambda g: False
    return rec.classify(CardGlyphs(box=(0, 0, 40, 60), rank=None, suit=None, blob_box=(0, 0, 40, 60)))


def test_an_unsure_club_or_spade_is_a_guess():
    rec = CardRecognizer(builtin_deck=False)
    for suit in "cs":
        r = classify_with(rec, "Q", suit, 0.95, CardRecognizer.BLACK_SUIT_MIN - 0.05)
        assert r.code is None and r.guess == "Q" + suit and r.confidence < rec.threshold


def test_red_suits_and_sure_black_suits_are_unchanged():
    rec = CardRecognizer(builtin_deck=False)
    assert classify_with(rec, "Q", "h", 0.95, 0.72).code == "Qh"  # hearts and diamonds: the usual 0.70
    assert classify_with(rec, "Q", "s", 0.95, CardRecognizer.BLACK_SUIT_MIN).code == "Qs"
