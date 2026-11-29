"""The package stands on its own: the core loads without the app or OpenCV, and the classic
backend loads the app's readers but nothing of the strategy side. Each check runs in a fresh
interpreter so nothing imported by other tests hides a dependency."""
import json
import os
import subprocess
import sys

VISION = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(VISION)
STRATEGY = ("app.poker", "app.solver", "app.ai", "app.ui", "app.interact", "app.capture", "pokerscribe_engine",
            "tools.simulate")


def loaded_after(code: str, path) -> set:
    script = code + "\nimport json, sys\nprint(json.dumps(sorted(sys.modules)))"
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(path))
    out = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=env, cwd=VISION,
                         timeout=300)
    assert out.returncode == 0, out.stderr
    return set(json.loads(out.stdout.strip().splitlines()[-1]))


def test_the_core_needs_neither_the_app_nor_opencv():
    mods = loaded_after(
        "import numpy as np\n"
        "from pokerscribe_vision import create_engine, score_frame, VisionConfig\n"
        "from pokerscribe_vision.backends.mock import MockBackend\n"
        "from pokerscribe_vision.benchmark import run\n"
        "e = create_engine('mock')\n"
        "f = e.recognize(np.zeros((40, 40, 3), np.uint8))\n"
        "score_frame(f, {'seats': []})\n", [VISION])  # the repository root is not even on the path
    assert not any(m == "app" or m.startswith("app.") for m in mods)
    assert "cv2" not in mods


def test_the_classic_backend_loads_no_strategy_code():
    mods = loaded_after(
        "import numpy as np\n"
        "from pokerscribe_vision import create_engine, VisionConfig\n"
        "e = create_engine('classic', VisionConfig(ocr_engine='none'))\n"
        "f = e.recognize(np.full((200, 300, 3), 40, np.uint8))\n"
        "assert not f.errors, f.errors\n", [VISION, ROOT])
    assert "app.recognition.recognizer" in mods
    bad = sorted(m for m in mods if any(m == s or m.startswith(s + ".") for s in STRATEGY))
    assert bad == []
