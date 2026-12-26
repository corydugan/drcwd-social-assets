#!/usr/bin/env python3
"""Reel 2 re-timed to its Kore voiceover (2026-09-28, Cory lifted the hold).

The animation is build_symptoms.py, unchanged, played through a time warp: each
beat of the old 38 s timeline is stretched or squeezed to the length of the line
the voice speaks over it, so the rows land while their names are said. ANCHORS
pairs new time with old time; between anchors time runs linearly.

    python3 build_symptoms_voiced.py   -> beat-iron-symptoms-ink-timed.mp4
    voiceover.py beat-iron-symptoms-ink-timed.mp4 CUES-symptoms-timed.txt
    then 1.2x, the same treatment as the haemoglobin last reel
"""
import os, shutil, subprocess
import build_symptoms as S

FPS = S.FPS
# (new seconds, old seconds): the line boundaries of the old timeline, moved to
# the voice's measured line lengths plus a short breath
ANCHORS = [(0.0, 0.0), (4.63, 4.0), (8.09, 7.4), (14.90, 20.2), (24.29, 24.8),
           (29.81, 28.0), (35.39, 33.2), (40.19, 38.0)]
FR = os.path.join(S.OUT, "frames2v")


def old_time(t):
    for (n0, o0), (n1, o1) in zip(ANCHORS, ANCHORS[1:]):
        if t <= n1:
            return o0 + (o1 - o0) * (t - n0) / (n1 - n0)
    return ANCHORS[-1][1]


if __name__ == "__main__":
    shutil.rmtree(FR, ignore_errors=True)
    os.makedirs(FR)
    n = int(ANCHORS[-1][0] * FPS)
    for f in range(n):
        S.frame(old_time(f / FPS) * FPS).save(os.path.join(FR, f"{f:05d}.png"))
        if f % 250 == 0:
            print(f"  {f}/{n}", flush=True)
    mp4 = os.path.join(S.OUT, "beat-iron-symptoms-ink-timed.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FR, "%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
