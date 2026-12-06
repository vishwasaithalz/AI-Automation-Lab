#!/usr/bin/env python3
"""Original 20s 9:16 NOSTALGIA.EXE reel with procedural physical nostalgia.

No stock footage, copyrighted music, external AI API, tokens, or paid GPU.
The working canvas is 540x960 for CI efficiency and ffmpeg scales the final
H.264/AAC deliverable to 1080x1920.
"""
import math
import os
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DURATION = 540, 960, 24, 20
OUTPUT_W, OUTPUT_H = 1080, 1920
OUT = Path(os.environ.get("NOSTALGIA_OUTPUT_DIR", "artifacts"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
YELLOW = (255, 222, 54)
CREAM = (247, 232, 202)
RED = (173, 52, 43)
BLUE = (53, 91, 139)
GREEN = (66, 120, 83)


def font(size, regular=False):
    return ImageFont.truetype(MONO if regular else FONT, size)


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smooth(v):
    v = clamp(v)
    return v * v * (3.0 - 2.0 * v)


def lerp(a, b, t):
    return a + (b - a) * t


def centered(draw, text, y, size, color=YELLOW, shadow=True, spacing=6):
    f = font(size)
    for i, line in enumerate(text.split("\n")):
        box = draw.textbbox((0, 0), line, font=f)
        x = (W - (box[2] - box[0])) // 2
        yy = y + i * (size + spacing)
        if shadow:
            draw.text((x + 3, yy + 4), line, fill=(45, 24, 18), font=f)
        draw.text((x, yy), line, fill=color, font=f)


def background(frame):
    t = frame / FPS
    yy, xx = np.mgrid[:H, :W]
    rng = np.random.default_rng(frame)
    grain = rng.normal(0, 2.0, (H, W))
    wall = yy < 650
    base_r = np.where(wall, 121 + yy * 0.035, 88 + (yy - 650) * 0.08)
    base_g = np.where(wall, 79 + yy * 0.025, 49 + (yy - 650) * 0.045)
    base_b = np.where(wall, 57 + yy * 0.018, 32 + (yy - 650) * 0.025)
    vignette = ((xx - W / 2) ** 2 / (W / 2) ** 2 + (yy - H / 2) ** 2 / (H / 2) ** 2)
    warm_pulse = 2.0 * math.sin(t * 0.8)
    r = np.clip(base_r - vignette * 22 + grain + warm_pulse, 0, 255).astype("uint8")
    g = np.clip(base_g - vignette * 15 + grain * 0.7, 0, 255).astype("uint8")
    b = np.clip(base_b - vignette * 10 + grain * 0.5, 0, 255).astype("uint8")
    return Image.fromarray(np.stack((r, g, b), axis=-1), "RGB")


def draw_room(d):
    d.rectangle((0, 640, W, 652), fill=(62, 34, 24))
    for y in (706, 782, 858):
        d.line((0, y, W, y - 18), fill=(112, 67, 40), width=3)
    for x in range(40, W, 96):
        d.line((x, 650, x + 40, H), fill=(75, 43, 29), width=2)

    d.rounded_rectangle((35, 105, 154, 258), radius=7, fill=(229, 211, 176), outline=(85, 48, 36), width=3)
    d.rectangle((35, 105, 154, 143), fill=(156, 49, 38))
    d.text((49, 114), "2004", font=font(18), fill=CREAM)
    for row in range(3):
        for col in range(4):
            x = 51 + col * 23
            y = 164 + row * 24
            d.ellipse((x, y, x + 5, y + 5), fill=(87, 68, 53))

    d.polygon([(405, 730), (540, 695), (540, 960), (450, 960)], fill=(107, 32, 35))
    for k in range(7):
        d.line((430 + k * 20, 728, 505 + k * 13, 960), fill=(176, 116, 84), width=2)


def tin_geometry(t):
    x0, y0, x1, y1 = 97, 410, 443, 628
    open_t = smooth((t - 4.4) / 3.0)
    lid_y = lerp(386, 280, open_t)
    lid_h = lerp(82, 58, open_t)
    return (x0, y0, x1, y1), open_t, lid_y, lid_h


def draw_tin(d, t):
    (x0, y0, x1, y1), open_t, lid_y, lid_h = tin_geometry(t)
    shadow_w = int(300 + 30 * open_t)
    d.ellipse((W // 2 - shadow_w // 2, 610, W // 2 + shadow_w // 2, 676), fill=(42, 24, 18))

    d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(177, 148, 102), outline=(67, 54, 41), width=5)
    d.rounded_rectangle((x0 + 12, y0 + 14, x1 - 12, y1 - 18), radius=22, outline=(224, 203, 154), width=3)
    d.rectangle((x0 + 24, y0 + 92, x1 - 24, y0 + 135), fill=(143, 53, 43))
    d.text((170, y0 + 101), "BISCUIT TIN", font=font(24), fill=CREAM)

    for cx, cy, color in [
        (152, y0 + 52, RED), (201, y0 + 62, BLUE), (337, y0 + 52, GREEN), (386, y0 + 64, RED)
    ]:
        for a in range(0, 360, 72):
            dx = int(math.cos(math.radians(a)) * 11)
            dy = int(math.sin(math.radians(a)) * 11)
            d.ellipse((cx + dx - 7, cy + dy - 7, cx + dx + 7, cy + dy + 7), fill=color)
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=YELLOW)

    if open_t > 0.03:
        d.rounded_rectangle((x0 + 16, y0 + 10, x1 - 16, y0 + 104), radius=18, fill=(53, 36, 26), outline=(229, 211, 166), width=3)
        for bx, by, c in [
            (153, 449, RED), (201, 465, BLUE), (257, 442, GREEN), (313, 466, YELLOW), (370, 447, RED),
            (180, 500, YELLOW), (235, 492, BLUE), (293, 511, RED), (350, 494, GREEN)
        ]:
            d.ellipse((bx - 17, by - 17, bx + 17, by + 17), fill=c, outline=(42, 32, 26), width=3)
            d.ellipse((bx - 4, by - 4, bx + 4, by + 4), fill=(61, 45, 34))
        d.rectangle((118, 534, 188, 582), fill=(183, 143, 80), outline=(49, 37, 27), width=3)
        d.line((119, 555, 188, 555), fill=(235, 222, 190), width=4)
        d.rectangle((350, 525, 414, 579), fill=(57, 111, 119), outline=(49, 37, 27), width=3)
        for k in range(5):
            d.line((356, 533 + k * 8, 407, 533 + k * 8), fill=(219, 208, 176), width=2)

    shake = 0
    if 3.2 < t < 4.7:
        shake = int(math.sin(t * 38) * 4)
    lx0, lx1 = x0 + 3 + shake, x1 - 3 + shake
    ly0 = int(lid_y)
    ly1 = int(lid_y + lid_h)
    d.rounded_rectangle((lx0, ly0, lx1, ly1), radius=24, fill=(193, 164, 113), outline=(64, 51, 39), width=5)
    d.rounded_rectangle((lx0 + 12, ly0 + 10, lx1 - 12, ly1 - 10), radius=18, outline=(236, 217, 170), width=3)
    d.text((194 + shake, ly0 + 20), "GOODIES", font=font(22), fill=(117, 44, 38))
    return open_t


def draw_scatter(d, t):
    p = smooth((t - 7.4) / 4.0)
    if p <= 0:
        return

    origins = [(250, 458), (276, 469), (229, 474), (294, 451), (260, 486), (243, 494)]
    targets = [(86, 690), (147, 744), (235, 710), (322, 752), (405, 692), (456, 778)]
    colors = [RED, BLUE, GREEN, YELLOW, RED, BLUE]
    for i, (origin, target, color) in enumerate(zip(origins, targets, colors)):
        local = clamp((p * 1.3) - i * 0.07)
        x = lerp(origin[0], target[0], local)
        y = lerp(origin[1], target[1], local) - math.sin(local * math.pi) * (105 + i * 7)
        r = 14 + (i % 2) * 3
        d.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=(49, 34, 25), width=3)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(55, 40, 30))

    spool_p = clamp((p - 0.15) / 0.8)
    sx = lerp(360, 430, spool_p)
    sy = lerp(520, 728, spool_p) - math.sin(spool_p * math.pi) * 65
    d.rectangle((sx - 30, sy - 15, sx + 30, sy + 15), fill=(64, 112, 119), outline=(39, 31, 25), width=3)
    d.ellipse((sx - 35, sy - 21, sx - 19, sy + 21), fill=(207, 185, 143), outline=(39, 31, 25), width=2)
    d.ellipse((sx + 19, sy - 21, sx + 35, sy + 21), fill=(207, 185, 143), outline=(39, 31, 25), width=2)

    coin_p = clamp((p - 0.30) / 0.7)
    cx = lerp(320, 120, coin_p)
    cy = lerp(510, 790, coin_p) - math.sin(coin_p * math.pi) * 80
    radius = 20 + int(3 * math.sin(t * 12))
    d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(194, 157, 79), outline=(66, 51, 30), width=3)
    d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), outline=(116, 86, 44), width=2)


def frame_image(frame):
    t = frame / FPS
    im = background(frame)
    d = ImageDraw.Draw(im)
    draw_room(d)
    open_t = draw_tin(d, t)
    draw_scatter(d, t)

    d.rounded_rectangle((26, 27, 214, 68), radius=7, fill=(31, 49, 48), outline=(203, 181, 123), width=2)
    d.text((43, 37), "NOSTALGIA.EXE", font=font(18), fill=(102, 225, 212))

    if t < 3.5:
        centered(d, "EVERY INDIAN HOME\nHAD THIS BOX...", 185, 31)
    elif t < 7.2:
        centered(d, "YOU THOUGHT:\nBISCUITS.", 178, 34)
        if open_t < 0.85:
            centered(d, "WAIT FOR IT...", 690, 18, color=CREAM)
    elif t < 12.5:
        centered(d, "REALITY:", 172, 34)
        centered(d, "BUTTONS. THREAD.\nOLD COINS.", 735, 27, color=CREAM)
    elif t < 17.2:
        centered(d, "NEVER BISCUITS.", 170, 37)
        centered(d, "ALWAYS CHILDHOOD.", 760, 28, color=CREAM)
    else:
        centered(d, "THAT BOX STILL\nSMELLS LIKE HOME.", 155, 31)
        centered(d, "FOLLOW FOR THE MEMORIES", 806, 18)

    d.text((28, 920), "ORIGINAL MOTION + ORIGINAL AUDIO", font=font(11, True), fill=(220, 201, 168))
    return im


def add_tone(samples, rate, start, duration, freq, amp, decay=4.0):
    a = int(start * rate)
    n = int(duration * rate)
    tt = np.arange(n) / rate
    env = np.exp(-tt * decay)
    tone = np.sin(2 * np.pi * freq * tt) * env * amp
    end = min(a + n, len(samples))
    samples[a:end] += tone[:end - a]


def add_noise_hit(samples, rate, start, duration, amp, decay=18.0, seed=1):
    a = int(start * rate)
    n = int(duration * rate)
    rng = np.random.default_rng(seed)
    tt = np.arange(n) / rate
    hit = rng.normal(0, 1, n) * np.exp(-tt * decay) * amp
    end = min(a + n, len(samples))
    samples[a:end] += hit[:end - a]


def make_audio(path):
    rate = 32000
    samples = np.zeros(rate * DURATION, dtype=np.float64)
    tt = np.arange(rate * DURATION) / rate

    samples += 0.035 * np.sin(2 * np.pi * 98 * tt)
    samples += 0.018 * np.sin(2 * np.pi * 147 * tt)
    samples *= np.sin(np.pi * np.clip(tt / DURATION, 0, 1)) ** 0.7

    for idx, start in enumerate([3.45, 3.72, 4.02, 4.28]):
        add_noise_hit(samples, rate, start, 0.09, 0.10, decay=28, seed=20 + idx)
        add_tone(samples, rate, start, 0.22, 520 + idx * 45, 0.055, decay=10)
    add_noise_hit(samples, rate, 5.15, 0.20, 0.16, decay=16, seed=44)
    add_tone(samples, rate, 5.15, 0.55, 780, 0.08, decay=7)
    add_tone(samples, rate, 5.15, 0.55, 1180, 0.04, decay=8)

    for idx, start in enumerate([7.55, 7.82, 8.10, 8.46, 8.88, 9.35, 9.9, 10.5]):
        add_noise_hit(samples, rate, start, 0.08, 0.07, decay=30, seed=90 + idx)
        add_tone(samples, rate, start, 0.18, 690 + (idx % 4) * 110, 0.04, decay=13)
    add_tone(samples, rate, 10.1, 0.9, 1310, 0.07, decay=5)
    add_tone(samples, rate, 10.1, 0.9, 1965, 0.025, decay=6)

    for start, freq in [(17.3, 392), (17.65, 494), (18.0, 587), (18.35, 784)]:
        add_tone(samples, rate, start, 0.75, freq, 0.055, decay=4.5)

    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes((np.clip(samples, -0.92, 0.92) * 32767).astype("<i2").tobytes())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    soundtrack = OUT / "nostalgia_exe_original_audio.wav"
    video = OUT / "nostalgia_exe_original_reel.mp4"
    thumbnail = OUT / "nostalgia_exe_thumbnail.png"
    make_audio(soundtrack)

    args = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
        "-framerate", str(FPS), "-i", "pipe:0", "-i", str(soundtrack),
        "-vf", f"scale={OUTPUT_W}:{OUTPUT_H}:flags=lanczos",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-t", str(DURATION), str(video),
    ]
    process = subprocess.Popen(args, stdin=subprocess.PIPE)
    try:
        for i in range(FPS * DURATION):
            process.stdin.write(frame_image(i).tobytes())
    finally:
        process.stdin.close()

    if process.wait() != 0:
        raise RuntimeError("ffmpeg render failed")

    frame_image(int(FPS * 14.7)).resize((OUTPUT_W, OUTPUT_H), Image.Resampling.LANCZOS).save(thumbnail)
    print(f"Rendered {video} ({video.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
