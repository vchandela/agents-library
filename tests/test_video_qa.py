import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/video-editing/scripts/qa.py"
TONE = "sine=frequency=440:sample_rate=48000:duration=4"


def make(path, picture="testsrc2=size=360x640:rate=30:duration=4", volume="0.3"):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", picture, "-f", "lavfi", "-i", TONE,
         "-filter:a", f"volume={volume},loudnorm=I=-14:TP=-2:LRA=11" if volume != "0" else "volume=0",
         "-ar", "48000", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-c:a", "aac", "-shortest", str(path)],
        check=True,
    )


def qa(path, *extra):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path), "--size", "360x640", *extra],
        capture_output=True, text=True, timeout=120,
    )


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class VideoQaTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.video = self.folder / "v.mp4"

    def test_a_good_render_passes_and_frames_are_written(self):
        make(self.video)
        frames = self.folder / "frames"
        result = qa(self.video, "--frames", str(frames))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(list(frames.glob("*.jpg")))

    def test_given_cuts_are_counted_and_get_stills(self):
        make(self.video)
        frames = self.folder / "frames"
        result = qa(self.video, "--frames", str(frames), "--cuts", "1.0,2.5")
        self.assertIn("2 cuts", result.stdout)
        self.assertIn("longest stretch without one is 1.5 s", result.stdout)
        for name in ("00000.90.jpg", "00001.10.jpg", "00002.40.jpg", "00002.60.jpg"):
            self.assertTrue((frames / name).exists(), name)

    def test_each_given_cut_gets_a_sheet_of_every_frame_across_it(self):
        make(self.video)
        frames = self.folder / "frames"
        result = qa(self.video, "--frames", str(frames), "--cuts", "1.0,2.5")
        self.assertIn("LOOK 2 frame sheets", result.stdout)
        for name in ("cut_00001.00.jpg", "cut_00002.50.jpg"):
            self.assertTrue((frames / name).exists(), name)
        size = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0",
             str(frames / "cut_00001.00.jpg")], capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(size, "1620,640")  # 9 columns of 180 px, 2 rows of 320 px at 30 fps

    def test_wrong_size_fails(self):
        make(self.video, picture="testsrc2=size=640x360:rate=30:duration=4")
        result = qa(self.video)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL size 640x360", result.stdout)

    def test_silent_audio_fails_on_loudness(self):
        make(self.video, volume="0")
        result = qa(self.video)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL loudness", result.stdout)

    def test_black_picture_fails(self):
        make(self.video, picture="color=black:size=360x640:rate=30:duration=4")
        result = qa(self.video)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL black", result.stdout)


if __name__ == "__main__":
    unittest.main()
