"""The local read and Claude's read of a real demo picture put together (app/recognition/
with_claude.py), with stand-ins for Claude that answer what is drawn (tools/claude_standin.py):
they agree, a mistake of Claude's that breaks a rule is put right from the local read, and a
real-money table gives no instruction."""
import tempfile

import pytest

from app.recognition.recognizer import TableRecognizer
from app.recognition.table_model import from_local
from app.recognition.with_claude import REAL_MONEY, combine, wants_claude
from app.tests.demo_table import SeatView, TableView, layouts, render
from app.vision.card_recognizer import CardRecognizer
from app.vision.ocr import FallbackOcr
from tools.claude_standin import truth_answer
from app.ai.table_reader import to_read


@pytest.fixture(scope="module")
def spot():
    """Before the flop, six players: you in the small blind, a raise to 6 and a call. Your turn."""
    lay = layouts()["green"]
    view = TableView(
        [SeatView("You", 199, 1), SeatView("Marlow", 198, 2), SeatView("Quinn", 194, 6),
         SeatView("Jasper", 200, 0, has_cards=False), SeatView("Rhea", 200, 0, has_cards=False),
         SeatView("Toby", 194, 6)],
        ["As", "Kh"], [], 0.0, 5, 0, ["Fold", "Call 5", "Raise to 10"], hand_no=3)
    img, meta = render(view, lay)
    rec = TableRecognizer(CardRecognizer(tempfile.mkdtemp(prefix="with-claude-"), 0.70), FallbackOcr("auto"), 0.70)
    local = rec.recognize(img)
    h, w = img.shape[:2]
    return lay, view, meta, img, local, (w, h)


def test_claude_is_asked_on_your_turn(spot):
    *_, local, _ = spot
    assert local.state.hero_to_act.value is True and wants_claude(local)


def test_a_right_reading_agrees_with_the_local_read(spot):
    lay, view, meta, img, local, size = spot
    out = combine(local, to_read(truth_answer(view, meta, lay), size))
    s = out.settled
    assert s.problems == [] and not s.disagreed and not out.real_money and len(s.agreed) > 30
    st = out.result.state
    assert [p.name for p in st.players] == ["You", "Marlow", "Quinn", "Jasper", "Rhea", "Toby"]
    assert [float(p.stack.value) for p in st.players] == [199, 198, 194, 200, 200, 194]
    assert [float(p.bet.value) for p in st.players] == [1, 2, 6, 0, 0, 6]
    assert [p.position.value for p in st.players] == ["SB", "BB", "UTG", "HJ", "CO", "BTN"]
    assert st.to_call.value == 5.0 and st.hero_to_act.value is True
    assert [c.value for c in st.hero_cards] == ["As", "Kh"] and st.blinds.value == (1.0, 2.0)
    assert all(p.stack.confidence >= 0.95 for p in st.players)  # both readers read every stack the same


def test_claudes_mistake_that_breaks_a_rule_is_put_right(spot):
    """Claude reads Quinn's 6 as 60: the call button asks for 5, so the local reader's 6 is
    right, and that is what the advice gets."""
    lay, view, meta, img, local, size = spot
    answer = truth_answer(view, meta, lay)
    answer["seats"][2]["bet"] = 60
    out = combine(local, to_read(answer, size))
    assert "seats.2.bet" in out.settled.taken and out.settled.problems == []
    assert float(out.result.state.players[2].bet.value) == 6.0 and out.result.state.to_call.value == 5.0


def test_a_mistake_nothing_settles_is_unknown_not_wrong(spot):
    lay, view, meta, img, local, size = spot
    answer = truth_answer(view, meta, lay)
    answer["seats"][4]["stack"] = 2000  # Rhea's 200 with a 0 too many: no rule says which is right
    out = combine(local, to_read(answer, size))
    rhea = out.result.state.players[4]
    assert not rhea.stack.known and rhea.stack.guess == 2000


def test_a_real_money_table_gives_no_instruction(spot):
    lay, view, meta, img, local, size = spot
    answer = truth_answer(view, meta, lay)
    answer["money"] = "real"
    out = combine(local, to_read(answer, size))
    assert out.real_money and out.result.warnings[0] == REAL_MONEY


def test_the_local_read_as_a_table_read(spot):
    *_, local, _ = spot
    r = from_local(local)
    assert r.source == "local" and r.size == (local.image_size[1], local.image_size[0])
    assert [s.name.value for s in r.seats][:3] == ["You", "Marlow", "Quinn"]
    assert [(b.kind, b.amount) for b in r.buttons] == [("fold", None), ("call", 5.0), ("raise", 10.0)]
    assert r.seats[5].dealer.value is True and r.your_turn.value is True
