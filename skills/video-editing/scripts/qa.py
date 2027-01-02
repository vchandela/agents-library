#!/usr/bin/env python3
"""Mechanical checks on a rendered video. It cannot judge story, pacing or shot choice.

Usage: qa.py render.mp4 --size 1080x1920 [--cuts 4.2,9.8] [--frames DIR]
Exit 0 when nothing fails, 1 on a FAIL, 2 when the file cannot be read.
"""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

# 0.3 s each side is 18 frames at 30 fps: a 7-frame transition plus its landing fits.
STRIP_SECONDS = 0.3


def run(command):
    return subprocess.run(command, capture_output=True, text=True, check=True)


def filtered(path, *args):
    return run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, *args, "-f", "null", "-"]).stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--size", required=True, help="the delivery size, e.g. 1080x1920")
    # -14 LUFS and -1 dBTP are common practice for social video, not a platform rule.
    parser.add_argument("--lufs", type=float, default=-14.0)
    parser.add_argument("--peak", type=float, default=-1.0)
    parser.add_argument("--frames", help="write stills around every cut here, to look at")
    parser.add_argument("--cuts", help="cut times in seconds from the edit list, e.g. 4.2,9.8")
    args = parser.parse_args()

    try:
        probe = json.loads(run(["ffprobe", "-v", "error", "-of", "json", "-show_streams",
                                "-show_format", args.video]).stdout)
        streams = {s["codec_type"]: s for s in probe["streams"]}
        video = streams["video"]
        duration = float(probe["format"]["duration"])
        picture = filtered(args.video, "-an", "-vf", "blackdetect=d=0.1,freezedetect=d=2")
        scenes = filtered(args.video, "-an", "-vf", "select='gt(scene,0.3)',showinfo")
        sound = filtered(args.video, "-vn", "-af", "silencedetect=d=1,ebur128=peak=true") \
            if "audio" in streams else ""
    except (subprocess.CalledProcessError, KeyError, OSError) as error:
        detail = getattr(error, "stderr", None) or error
        print(f"cannot check {args.video}: {detail}", file=sys.stderr)
        return 2

    failed = False

    def report(level, message):
        nonlocal failed
        failed |= level == "FAIL"
        print(f"{level} {message}")

    size = f"{video['width']}x{video['height']}"
    report("PASS" if size == args.size else "FAIL", f"size {size} (wanted {args.size})")
    for name, got, want in (("video codec", video.get("codec_name"), "h264"),
                            ("pixel format", video.get("pix_fmt"), "yuv420p")):
        report("PASS" if got == want else "FAIL", f"{name} {got} (wanted {want})")

    if "audio" not in streams:
        report("FAIL", "loudness: there is no audio stream")
    else:
        rate = streams["audio"].get("sample_rate")
        report("PASS" if rate == "48000" else "FAIL", f"sample rate {rate} (wanted 48000)")
        summary = sound[sound.rindex("Summary:"):]
        loud = re.search(r"I:\s+(\S+) LUFS", summary).group(1)
        peak = re.search(r"Peak:\s+(\S+) dBFS", summary).group(1)
        report("PASS" if abs(float(loud) - args.lufs) <= 1 else "FAIL",
               f"loudness {loud} LUFS (wanted {args.lufs} within 1)")
        report("PASS" if float(peak) <= args.peak else "FAIL",
               f"true peak {peak} dBTP (wanted at most {args.peak})")
        for start in re.findall(r"silence_start: (\S+)", sound):
            report("LOOK", f"silence of 1 s or more from {float(start):.1f} s")

    black = re.findall(r"black_start:(\S+) black_end:(\S+)", picture)
    for start, end in black:
        report("FAIL", f"black picture {float(start):.1f} to {float(end):.1f} s")
    if not black:
        report("PASS", "no black stretches")
    for start in re.findall(r"freeze_start: (\S+)", picture):
        report("LOOK", f"picture frozen for 2 s or more from {float(start):.1f} s")

    # Picture analysis misses a jump cut on the same shot, so the edit list wins when given.
    if args.cuts:
        cuts, source = sorted(float(t) for t in args.cuts.split(",")), "cuts from your list"
    else:
        cuts = [float(t) for t in re.findall(r"pts_time:(\S+)", scenes)]
        source = "cuts seen in the picture (jump cuts are missed; pass --cuts)"
    edges = [0.0, *cuts, duration]
    longest, at = max((b - a, a) for a, b in zip(edges, edges[1:]))
    report("LOOK", f"{len(cuts)} {source} in {duration:.1f} s; "
                   f"longest stretch without one is {longest:.1f} s from {at:.1f} s")

    if args.frames:
        folder = Path(args.frames)
        folder.mkdir(parents=True, exist_ok=True)
        times = {0.0, max(duration - 0.1, 0.0), duration / 2}
        for cut in cuts:
            times |= {max(cut - 0.1, 0.0), min(cut + 0.1, duration - 0.1)}
        for time in sorted(times):
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{time:.3f}", "-i", args.video,
                 "-frames:v", "1", str(folder / f"{time:08.2f}.jpg")])
        print(f"{len(times)} stills in {folder}")
        # One sheet of every frame across each cut. Two stills per cut passed a render whose
        # transitions broke into pixel blocks and a tint; only frame by frame shows them (January 2027).
        if args.cuts:
            num, _, den = video.get("avg_frame_rate", "30/1").partition("/")
            rows = math.ceil(2 * STRIP_SECONDS * float(num) / float(den or 1) / 9)
            for cut in cuts:
                start = max(cut - STRIP_SECONDS, 0.0)
                run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{2 * STRIP_SECONDS}",
                     "-i", args.video, "-vf", f"scale=180:-2,tile=9x{rows}", "-frames:v", "1",
                     str(folder / f"cut_{cut:08.2f}.jpg")])
            report("LOOK", f"{len(cuts)} frame sheets (cut_*.jpg): check every frame for blocks, tint, "
                           "ghosting, black or frozen frames, and what the cut lands on")

    print("Not checked: story, pacing, shot choice, caption accuracy, safe zones, how it sounds, "
          "stutters and repeated words.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
