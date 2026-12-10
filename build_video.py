#!/usr/bin/env python3
"""build_video.py — assemble video.mp4 for the Astral Age Sprint entry.

8 original stills (1152x2048 webp, in story order) become 8 shots of
8.4 s each with a slow zoom (crop window shrinking 1170x2080 -> 1080x1920,
i.e. 1.00x -> 1.08x), joined by 1 s crossfades: 8*8.4 - 7*1 = 60.2 s,
trimmed to exactly 60 s. Output: 1080x1920, 30 fps, H.264 yuv420p,
AAC audio from the synthesized soundtrack (make_audio.py).

Run from the repo root:  python3 build_video.py
Requires ffmpeg/ffprobe on PATH.
"""

import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STILLS = [
    "stills/shot-1-opening.webp",
    "stills/shot-2-dunes.webp",
    "stills/shot-3-face.webp",
    "stills/shot-4-galaxy-hands.webp",
    "stills/shot-5-citadel.webp",
    "stills/shot-6-bridge.webp",
    "stills/shot-7-starborn.webp",
    "stills/shot-8-dawn.webp",
]
SHOT_S = 8.4          # seconds per shot (252 frames at 30 fps)
XFADE_S = 1.0         # crossfade duration
FPS = 30
W, H = 1080, 1920
FRAMES = int(SHOT_S * FPS)          # 252
ZOOM_W, ZOOM_H = 1170, 2080        # 1.083x overscan for the zoom

AUDIO_WAV = os.path.join(HERE, "audio.wav")
VIDEO_OUT = os.path.join(HERE, "video.mp4")


def build_filter():
    parts = []
    for i in range(len(STILLS)):
        # zoom from 1.00x to 1.08x: crop window 1170x2080 -> 1080x1920
        dw = ZOOM_W - W   # 90
        dh = ZOOM_H - H   # 160
        f = (
            f"[{i}:v]"
            f"scale={ZOOM_W}:{ZOOM_H},"
            f"crop=w='{ZOOM_W}-{dw}*n/{FRAMES - 1}':"
            f"h='{ZOOM_H}-{dh}*n/{FRAMES - 1}':"
            f"x='(in_w-out_w)/2':y='(in_h-out_h)/2',"
            f"scale={W}:{H},fps={FPS},format=yuv420p,"
            f"trim=end_frame={FRAMES},setpts=PTS-STARTPTS[v{i}]"
        )
        parts.append(f)
    # chain 1 s crossfades; offset of fade k is (k+1)*SHOT_S - (k+1)*XFADE_S
    cur = "v0"
    for k in range(1, len(STILLS)):
        offset = k * (SHOT_S - XFADE_S)
        out = f"x{k}" if k < len(STILLS) - 1 else "vout"
        parts.append(
            f"[{cur}][v{k}]xfade=transition=fade:duration={XFADE_S}"
            f":offset={offset:.2f}[{out}]"
        )
        cur = out
    parts.append("[vout]format=yuv420p[vfinal]")
    return ";".join(parts)


def main():
    for s in STILLS:
        p = os.path.join(HERE, s)
        if not os.path.exists(p):
            sys.exit(f"missing still: {p}")

    if not os.path.exists(AUDIO_WAV):
        print("synthesizing soundtrack ...", flush=True)
        subprocess.run([sys.executable, os.path.join(HERE, "make_audio.py"),
                        AUDIO_WAV], check=True)

    cmd = ["ffmpeg", "-v", "error", "-y"]
    for s in STILLS:
        cmd += ["-loop", "1", "-t", str(SHOT_S), "-i", os.path.join(HERE, s)]
    cmd += ["-i", AUDIO_WAV,
            "-filter_complex", build_filter(),
            "-map", "[vfinal]", "-map", f"{len(STILLS)}:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            "-t", "60", VIDEO_OUT]
    print("running ffmpeg ...", flush=True)
    subprocess.run(cmd, check=True)
    print(f"wrote {VIDEO_OUT}")


if __name__ == "__main__":
    main()
