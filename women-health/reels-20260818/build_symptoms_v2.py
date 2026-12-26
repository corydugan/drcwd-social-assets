#!/usr/bin/env python3
"""Reel 2, version 2 (2026-09-28): voiced, nine symptoms, a draining battery, a closing question.

GATED 2026-09-28 (s6_gate_symptoms.md in the business-audit run): Dizzy and Heart racing
sub-lines softened, "most of these also fit" (craving ice fits none of the four), and
"most of this ... a blood count can look normal" (a ferritin would not look fine).
Sources: Auerbach 2025 PMID 40159291, MacLean 2023 PMID 37538015, Treister-Goltzman 2022
PMID 35415182.

Cory's calls on 2026-09-28, after watching the first voiced cut:
  * drop the "three are enough on their own to test" beat, so no ring on three rows
  * a battery that drains as the list appears
  * more symptoms: Dizzy, Heart racing and Hair shedding join the original six
  * a question during the logo outro: "Which of these are common for you?"

Timed to the Kore take cached for CUES-symptoms-v2.txt (line lengths measured by
voiceover.py: 5.08, 3.00, 9.35, 9.62, 5.70, 2.22 s). Built at voice pace, then
sped to 1.2x, the same treatment as the haemoglobin last reel.

Palette, fonts, easing and the logo outro are IMPORTED from build.py. The
differential still names the four conditions the same symptoms also fit.

    python3 build_symptoms_v2.py
    voiceover.py beat-iron-symptoms-v2.mp4 CUES-symptoms-v2.txt -o beat-iron-symptoms-v2-voiced.mp4
    then 1.2x with ffmpeg
"""
import os, shutil, subprocess
from PIL import Image, ImageDraw
import build as B

W, H, FPS = B.W, B.H, B.FPS
# Line starts, chained from the measured line lengths with a 0.25 s breath between
# lines. Before this, gaps of up to 1.1 s of digital silence sat between lines and
# read as the audio dropping out (Cory, at about 16 s of the 1.2x cut).
LEN = [4.71, 3.04, 8.71, 8.76, 5.22, 2.05]
GAP = 0.25
L = [0.3]
for _n in LEN[:-1]:
    L.append(round(L[-1] + _n + GAP, 2))
L[5] = round(L[5] - 0.2, 2)          # the question follows the last line almost at once
L1, L2, L3, L4, L5, L6 = L
Q_AT = L6 - 0.2                      # the question takes the screen here; no logo animation
DUR = L6 + LEN[5] + 0.8
FR = os.path.join(B.OUT, "frames2b")

SPINE_X, SPINE_TOP, SPINE_BOT = 250, 600, 1420
ROWS = [
    (640, "Exhausted", "and sleep does not fix it"),
    (734, "Breathless", "on stairs, hills, a brisk walk"),
    (828, "Foggy", "concentration and memory"),
    (922, "Cold", "hands and feet"),
    (1016, "Dizzy", "or lightheaded"),
    (1110, "Heart racing", "or pounding"),
    (1204, "Hair shedding", "more than usual"),
    (1298, "Restless legs", "worse at night"),
    (1392, "Craving ice", "chewing it, constantly"),
]
T0, STEP = L3 + 0.1, 0.97           # the voice names one row about every second
DRAIN_A, DRAIN_B = L3 + 0.1, L3 + 8.8   # the battery runs down while the list is read
FADE = 0.78
ALSO = ["Thyroid  ·  Depression", "Sleep apnoea  ·  Coeliac disease"]
QUESTION = "Which of these are common for you?"

BX0, BY0, BX1, BY1 = 760, 506, 930, 564      # battery body, beside LOW IRON


def battery(d, level, a):
    d.rounded_rectangle([BX0, BY0, BX1, BY1], radius=10, outline=B.mix(B.FG_SUBTLE, a), width=4)
    d.rounded_rectangle([BX1 + 4, BY0 + 18, BX1 + 14, BY1 - 18], radius=3, fill=B.mix(B.FG_SUBTLE, a))
    inner = (BX1 - BX0 - 16) * max(0.0, min(1.0, level))
    if inner > 4:
        col = B.ACCENT if level > 0.3 else B.EYEBROW
        d.rounded_rectangle([BX0 + 8, BY0 + 8, BX0 + 8 + inner, BY1 - 8], radius=5, fill=B.mix(col, a))


SIG_S = 0.55                          # small lockup, bottom right corner


def signature(img, d, a):
    """The delta and the wordmark from build.py's lockup geometry, drawn small."""
    if a <= 0:
        return
    s = SIG_S
    right, bottom = W - 60, H - 90
    ox = right - (B.WM_U[0] + B.WM_U[2] - 9) * s
    oy = bottom - B.WM_U[3] * s
    tri = [(ox + (x - 9) * s, oy + (y - 36.3) * s) for x, y in B.DELTA_U]
    d.polygon(tri, fill=B.FG + (int(255 * a),))
    tw, th = int(B.WM_U[2] * s), int(B.WM_U[3] * s)
    strip = B.WORDMARK.resize((tw, th), Image.LANCZOS)
    if a < 1:
        alpha = strip.getchannel("A").point(lambda v: int(v * a))
        strip.putalpha(alpha)
    img.paste(strip, (int(ox + (B.WM_U[0] - 9) * s), int(oy)), strip)


def frame(f):
    t = f / FPS
    if t >= Q_AT:
        img = Image.new("RGB", (W, H), B.FIELD)
        d = ImageDraw.Draw(img, "RGBA")
        q = B.seg(f, Q_AT, Q_AT + 0.3)
        for k, ln in enumerate(B.wrap(d, QUESTION, B.SERIF(72), W - 260)):
            d.text((W / 2, H / 2 - 50 + k * 96), ln, font=B.SERIF(72), fill=B.mix(B.FG, q), anchor="mm")
        signature(img, d, q)
        return img
    img = Image.new("RGB", (W, H), B.FIELD)
    d = ImageDraw.Draw(img, "RGBA")
    out = 1 - B.seg(f, Q_AT - 0.3, Q_AT)

    dim = B.seg(f, L4 + 0.1, L4 + 0.9)
    rest = B.seg(f, L5 - 0.7, L5 + 0.1)          # every row comes back together; no three singled out

    a = B.seg(f, 0.0, 0.8) * out
    if a > 0:
        d.text((W/2, 220), "Iron does not just", font=B.SERIF(74), fill=B.mix(B.FG, a), anchor="ma")
        d.text((W/2, 312), "make blood.",        font=B.SERIF(74), fill=B.mix(B.FG, a), anchor="ma")
    a = B.seg(f, 0.8, 1.6) * out
    if a > 0:
        d.text((W/2, 420), "Every cell needs it to turn oxygen into energy",
               font=B.SANS(36), fill=B.mix(B.FG_SUBTLE, a), anchor="ma")

    sp = B.seg(f, L2, L2 + 2.0)
    if sp > 0 and out > 0.01:
        d.line([(SPINE_X, SPINE_TOP), (SPINE_X, SPINE_TOP + (SPINE_BOT - SPINE_TOP) * sp)],
               fill=B.mix(B.ACCENT, out * (1 - 0.5 * dim + 0.5 * rest)), width=6)
    a = B.seg(f, L2 + 0.2, L2 + 1.0) * out
    if a > 0:
        d.text((SPINE_X, SPINE_TOP - 66), "LOW IRON", font=B.SANS_B(42), fill=B.mix(B.EYEBROW, a), anchor="la")
    a = B.seg(f, L2 + 0.4, L2 + 1.2) * out
    if a > 0:
        battery(d, 1.0 - 0.92 * B.seg(f, DRAIN_A, DRAIN_B), a)

    for i, (y, big, sub) in enumerate(ROWS):
        t0 = T0 + i * STEP
        keep = 1 - FADE * dim + FADE * rest
        arm = B.seg(f, t0, t0 + 0.4)
        if arm > 0:
            d.line([(SPINE_X, y), (SPINE_X + 70 * arm, y)], fill=B.mix(B.ACCENT, out * keep), width=5)
        a = B.seg(f, t0 + 0.2, t0 + 0.7) * out * keep
        if a > 0:
            d.ellipse([SPINE_X - 8, y - 8, SPINE_X + 8, y + 8], fill=B.mix(B.ACCENT, a))
            d.text((SPINE_X + 94, y - 34), big, font=B.SANS_B(44), fill=B.mix(B.FG, a))
            d.text((SPINE_X + 94, y + 16), sub, font=B.SANS(30), fill=B.mix(B.FG_SUBTLE, a))

    blk = B.seg(f, L4 + 0.9, L4 + 1.9) * (1 - B.seg(f, L5 - 0.9, L5 - 0.1)) * out
    if blk > 0:
        d.text((W/2, 1486), "MOST OF THESE ALSO FIT", font=B.SANS_B(34), fill=B.mix(B.EYEBROW, blk), anchor="ma")
        for j, ln in enumerate(ALSO):
            d.text((W/2, 1548 + j * 62), ln, font=B.SANS_M(42), fill=B.mix(B.FG_MUTED, blk), anchor="ma")

    a = B.seg(f, L5 + 0.1, L5 + 1.1) * out
    if a > 0:
        d.line([(110, 1480), (110 + (W - 220) * B.seg(f, L5 - 0.1, L5 + 0.9), 1480)], fill=B.mix(B.RULE, a), width=4)
        d.text((W/2, 1516), "Most of this can start before", font=B.SERIF(56), fill=B.mix(B.FG, a), anchor="ma")
        d.text((W/2, 1586), "your haemoglobin drops.",      font=B.SERIF(56), fill=B.mix(B.FG, a), anchor="ma")
    a = B.seg(f, L5 + 2.8, L5 + 3.6) * out
    if a > 0:
        d.text((W/2, 1684), "Which is why a blood count can look normal.",
               font=B.SANS_M(38), fill=B.mix(B.EYEBROW, a), anchor="ma")

    for a0, b0, txt in [(L2, L3 - 0.1, "Iron's job: carry oxygen, make energy."),
                        (L3 + 0.1, L4 - 0.1, "So a shortage shows up wherever energy is spent."),
                        (L4 + 0.1, L5 - 0.6, "Symptoms narrow it down. They do not name it.")]:
        if a0 <= t < b0:
            al = min(B.smooth((t - a0) / 0.5), B.smooth((b0 - t) / 0.5), 1.0) * out
            d.text((W/2, 1800), txt, font=B.SANS_M(40), fill=B.mix(B.FG_MUTED, al), anchor="ma")
    return img


if __name__ == "__main__":
    shutil.rmtree(FR, ignore_errors=True)
    os.makedirs(FR)
    n = int(DUR * FPS)
    for f in range(n):
        frame(f).save(os.path.join(FR, f"{f:05d}.png"))
        if f % 300 == 0:
            print(f"  {f}/{n}", flush=True)
    mp4 = os.path.join(B.OUT, "beat-iron-symptoms-v2.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FR, "%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
