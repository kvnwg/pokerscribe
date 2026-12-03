# Live camera OCR diagnostic

A standalone diagnostic: a camera (an iPhone through Continuity Camera, or any camera macOS sees)
watches a test display of randomized text and numbers that this program draws, and every frame is
read by the text reader and scored against the known values as it arrives.

Not connected to PokerScribe's table reader, its advice or any poker program. It uses only the
generic text readers in `app/vision/ocr.py` (Apple Vision, RapidOCR, Tesseract).

## Privacy

Frames stay in memory, as numpy arrays in a one-frame slot. Nothing is recorded, no picture or
video file is written (temporary ones included), and nothing is sent anywhere: the text readers run
on the Mac. Closing the program releases the camera and drops the frames; the totals are printed.

## Run it on the Mac

Same `.venv` as the app (`./setup_mac.sh`). For names in the camera list, optionally:
`.venv/bin/python -m pip install pyobjc-framework-AVFoundation`.

1. iPhone: Settings, General, AirPlay & Continuity, Continuity Camera on. Same Apple Account as the
   Mac, Wi-Fi and Bluetooth on (a USB cable also works). Mount it on the tripod facing the monitor.
2. List the cameras (the first time, macOS asks for Camera permission for Terminal):

   ```
   .venv/bin/python -m tools.camera_ocr.app --list
   ```

3. Start it with the iPhone's index, the test display on the monitor the phone faces:

   ```
   .venv/bin/python -m tools.camera_ocr.app --camera 1 --display-screen 1 --fullscreen --ocr apple_vision
   ```

   One monitor: leave out `--display-screen` and `--fullscreen`. The test display is then a normal
   window: resize it to the size of the table window you'd use (each new pattern is drawn to fit),
   frame the phone on it alone, and keep the diagnostic window out of the phone's view.

Options: `--interval 3` (seconds per pattern), `--tokens 10`, `--seed 1` (same patterns each run),
`--width 1920 --height 1080` (camera mode asked for), `--duration 120` (stop after that many
seconds of measuring), `--countdown 10` (seconds shown on the test display before measuring starts,
to aim the camera; the preview runs, nothing is read or counted; 0 starts at once),
`--ocr auto|apple_vision|rapidocr|tesseract`, `--contrast clahe|off` (filter on each frame
before reading: `clahe`, the default since 3 Dec 2026, stretches local contrast on the lightness so
faint or washed-out text stands out; `off` reads the frame as the camera sent it, as the runs
before then did; the preview shows the filtered picture, and its time counts in the OCR time; it
can't fix a camera that is out of focus). `--simulate` reads the test display's own picture
with no camera: it checks the program, not the optics.

## What it shows and measures

- The camera picture, and per token of the pattern on screen: expected, read, confidence, and
  correct / incorrect (misread, within 2 edits) / missing. Extra readings (text that matches
  nothing) are listed.
- Each pattern carries an ID (`#0421`). A frame is scored only when its ID is read; frames without
  it are counted as unidentified, never guessed. Frames with no detail at all (covered lens, black
  screen) are counted as blank and not scored.
- Times, median / p95 / p99: OCR per frame; frame arrival to result; display change to the new
  pattern's ID being read; display change to every token being right. The display time is taken
  when the window has repainted, so the last two include the monitor, the camera and the reader.
- Camera fps, OCR results per second, frames skipped because a newer one arrived (the reader always
  takes the newest frame), camera read failures, and accuracy by kind (number, text, ID) and by
  text size (16, 24, 36, 56 px on the test display).

The letters I and l are left out of the random words: they are the same glyph in most sans-serif
fonts, so no reader can tell them apart.

## Files

`pattern.py` (test patterns), `matcher.py` (scoring), `core.py` (camera and OCR threads, session,
statistics; no window), `app.py` (the two windows). Tests: `app/tests/test_camera_ocr.py` (no
camera: a simulated one).
