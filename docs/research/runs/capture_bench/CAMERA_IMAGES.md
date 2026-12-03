# Camera image benchmark: how to run it on the Mac

R13, saved images (`tools/camera_bench.py`). The same demo-table fixtures go through mss and the
iPhone; the same PokerScribe reader reads both. The iPhone's own Camera app takes the pictures;
the tool never opens a camera.

1. Make the fixtures (on the Mac, so the tables are drawn with the Mac's fonts). Two layouts, two
   hands each give about 40 fixtures:

   ```bash
   .venv/bin/python tools/camera_bench.py make ~/camera_bench --layouts wireframe,green --hands 2
   ```

2. Set up the iPhone on its mount, pointed at the top left of the screen, where the fixtures
   appear (each in a white frame with a black square in each corner). Landscape. In Camera,
   Settings, Formats, choose Most Compatible (JPEG and H.264), or convert later (step 4).

3. Start a video in the Camera app, then show the fixtures. The first fixture stays up 10 seconds
   to aim; each then stays 3 seconds. mss grabs each one as it appears (the reference).

   ```bash
   .venv/bin/python tools/camera_bench.py show ~/camera_bench
   ```

   Stop the video when Terminal prints the summary. Photos work too: one per fixture, taken while
   it is up (`--interval 6` gives more time).

4. AirDrop the video (or photos) to the Mac, into `~/camera_bench/camera`. HEIC photos must be
   converted first: `sips -s format jpeg IMG_0001.HEIC --out IMG_0001.jpg`.

5. Score:

   ```bash
   .venv/bin/python tools/camera_bench.py score ~/camera_bench ~/camera_bench/camera --out ~/camera_bench/report
   ```

   Paste the report (`~/camera_bench/report/report.md`). Every corner square must be in the
   picture for a fixture to count; fixtures without a usable camera image are listed, not scored.
