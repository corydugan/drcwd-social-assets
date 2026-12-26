#!/usr/bin/env python3
"""Beat 3 reel, INK surface: iron runs out in order, and haemoglobin moves last.

Built 2026-09-28 by the business-audit unattended run from Cory's jot of
2026-09-25 ("really need to do the next one"). NOT GATED until the
science-evidence-checker note is added to README.md, and NOT POSTED.
GATED 2026-09-28 by science-evidence-checker (s6_gate.md in the business-audit run):
two captions softened, "usually ... in this order" (inflammation can restrict
supply while stores are not low, Pasricha 2021 PMID 33285139) and "Haemoglobin
shows the last stage" (a full blood count also reports mean cell volume, a
second-stage marker, Cook 1982 PMID 6763340). Every other line held. Still: it goes to
Buffer only as an undated draft, because Cory has not seen it.

The three stages are the textbook sequence of iron deficiency: stores deplete
first (ferritin falls), then iron supply to the marrow and tissues falls
(transferrin saturation drops), and only then does haemoglobin fall, which is
anaemia. Nothing on screen carries a number, a prevalence or a threshold, the
same rule as the other two reels.

Like build_symptoms.py, this IMPORTS the palette, easing, text wrap and the whole
outro from build.py. Do not copy them: two copies of the constants is how the
look drifts.

    python3 build_stages.py   -> beat3-haemoglobin-last-ink.mp4   28s, timed to the Kore voiceover
    then: voiceover.py beat3-haemoglobin-last-ink.mp4 CUES-stages.txt
"""
import os, shutil, subprocess
from PIL import Image, ImageDraw

import build as b

W, H, FPS, DUR = b.W, b.H, b.FPS, 28
OUTRO_AT = 24.0                    # the shared outro starts here; build.py draws it from 30.0s
N = FPS * DUR
FR = os.path.join(b.OUT, "frames3")

GX0, GX1 = 150, W - 150            # gauge track
GH = 46                            # gauge height
ROWS = [  # label, marker, y, drain window (s)
    ("Iron stores", "ferritin", 760, (5.3, 7.8)),
    ("Iron supply to the body", "transferrin saturation", 1000, (9.1, 11.8)),
    ("Haemoglobin", "the full blood count", 1240, (14.0, 16.4)),
]
LOW = 0.18                         # how far a drained gauge falls; not a clinical value

CAPTIONS = [
    (0.9, 5.3, "Iron deficiency usually happens in stages, in this order."),
    (5.3, 9.1, "First the stores run down. Ferritin falls."),
    (9.1, 14.0, "Then less iron reaches the body. Transferrin saturation drops."),
    (14.0, 18.2, "Only then does haemoglobin fall. That is anaemia."),
    (18.2, 23.2, "Haemoglobin shows the last stage. Ferritin shows the first."),
]


def level(t, win):
    a, z = win
    return 1.0 - (1.0 - LOW) * b.smooth((t - a) / (z - a))


def frame(f):
    t = f / FPS
    if t >= OUTRO_AT:
        return b.frame(f + int((30.0 - OUTRO_AT) * FPS))   # the shared outro, shifted earlier
    img = Image.new("RGB", (W, H), b.FIELD)
    d = ImageDraw.Draw(img, "RGBA")
    out = 1 - b.seg(f, OUTRO_AT - 0.8, OUTRO_AT - 0.2)

    a = b.seg(f, 0.0, 0.6) * out
    if a > 0:
        d.text((W / 2, 300), "Iron runs out", font=b.SERIF(84), fill=b.mix(b.FG, a), anchor="ma")
        d.text((W / 2, 400), "in order.", font=b.SERIF(84), fill=b.mix(b.FG, a), anchor="ma")
    a = b.seg(f, 0.4, 1.0) * out
    if a > 0:
        d.text((W / 2, 528), "Three stages, and the test that sees each one",
               font=b.SANS(38), fill=b.mix(b.FG_SUBTLE, a), anchor="ma")

    for i, (label, marker, y, win) in enumerate(ROWS):
        a = b.seg(f, 1.2 + 0.2 * i, 1.8 + 0.2 * i) * out
        if a <= 0:
            continue
        d.text((GX0, y - 70), label, font=b.SANS_B(40), fill=b.mix(b.FG, a))
        d.text((W / 2, y + GH + 16), marker.upper(), font=b.SANS_B(32), fill=b.mix(b.EYEBROW, a), anchor="ma")
        d.rounded_rectangle([GX0, y, GX1, y + GH], radius=GH // 2, outline=b.mix(b.RULE, a), width=4)
        lv = level(t, win)
        draining = win[0] <= t <= win[1] + 1.2
        col = b.EYEBROW if draining else b.ACCENT
        fill_w = (GX1 - GX0 - 12) * lv * b.seg(f, 1.4 + 0.2 * i, 2.2 + 0.2 * i)
        if fill_w > GH:
            d.rounded_rectangle([GX0 + 6, y + 6, GX0 + 6 + fill_w, y + GH - 6],
                                radius=(GH - 12) // 2, fill=b.mix(col, a))

    # the full blood count only looks at the bottom row
    fbc = b.seg(f, 18.4, 19.2) * out
    if fbc > 0:
        y = ROWS[2][2]
        d.rounded_rectangle([GX0 - 26, y - 96, GX1 + 26, y + GH + 70], radius=18,
                            outline=b.mix(b.EYEBROW, fbc), width=5)
    dfc = b.seg(f, 19.6, 20.4) * out
    if dfc > 0:
        top, bot = ROWS[0][2] - 96, ROWS[1][2] + GH + 70
        d.rounded_rectangle([GX0 - 26, top, GX1 + 26, bot], radius=18,
                            outline=b.mix(b.ACCENT, dfc), width=5)
        d.text((W / 2, top - 58), "already iron deficient here", font=b.SANS_M(36),
               fill=b.mix(b.ACCENT, dfc), anchor="ma")

    for a0, z0, txt in CAPTIONS:
        if a0 <= t < z0:
            al = min(b.smooth((t - a0) / 0.5), b.smooth((z0 - t) / 0.5), 1.0) * out
            fnt = b.SANS_M(46)
            yy = 1520
            for ln in b.wrap(d, txt, fnt, W - 220):
                d.text((W / 2, yy), ln, font=fnt, fill=b.mix(b.FG_MUTED, al), anchor="ma")
                yy += 62
    return img


if __name__ == "__main__":
    shutil.rmtree(FR, ignore_errors=True)
    os.makedirs(FR)
    for f in range(N):
        frame(f).save(os.path.join(FR, f"{f:05d}.png"))
        if f % 200 == 0:
            print(f"  {f}/{N}", flush=True)
    mp4 = os.path.join(b.OUT, "beat3-haemoglobin-last-ink.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FR, "%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
