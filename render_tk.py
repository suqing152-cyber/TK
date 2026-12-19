#!/usr/bin/env python3
"""TK demo: render a 9:16 narrated motion-graphics short from a script.

Written for Hannah's TK repository. It does not use any upstream code:
frames are drawn with Pillow and encoded with FFmpeg, voice is supplied
as output/voice.mp3.
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H, FPS = 720, 1280, 30
DURATION = 20.4
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

BG = (13, 18, 32)
PANEL = (24, 34, 56)
PANEL2 = (31, 45, 72)
TEXT = (245, 248, 255)
MUTED = (168, 182, 205)
CYAN = (74, 199, 255)
BLUE = (52, 120, 246)
PINK = (255, 92, 138)
YELLOW = (255, 201, 77)
GREEN = (74, 222, 168)

# start, end, kicker, title lines, body lines, accent, subtitle
SCENES = [
    (0.0, 3.4, "X 长文  →  短视频", ["一篇长文", "怎么变成", "一条短视频？"],
     ["别等别人搬运", "自己先转一版"], CYAN,
     "一篇 X 长文，怎么变成一条短视频？"),
    (3.4, 6.8, "01  选题", ["只挑", "一个最强的点"],
     ["一条视频", "只打通一个卖点", "别什么都讲"], PINK,
     "先只挑一个最强的点，别什么都讲。"),
    (6.8, 11.2, "02  口播稿", ["开头留人", "中间讲步骤", "结尾引评论"],
     ["钩子  ·  干货  ·  转化"], YELLOW,
     "再把它写成口播：开头留人，中间讲清步骤，结尾再引导评论。"),
    (11.2, 14.6, "03  配音定节奏", ["声音先定", "字幕跟上"],
     ["停顿在哪里", "镜头就停在哪里"], GREEN,
     "稿子定下来，配音决定字幕和镜头节奏。"),
    (14.6, 17.8, "04  自动剪辑", ["配色  ·  卡片", "动效  ·  音乐"],
     ["画面跟着口播走"], BLUE,
     "最后选配色，自动排卡片、动效和音乐。"),
    (17.8, 20.4, "TK", ["长文负责讲透", "短视频负责", "让人看完"],
     ["同一份内容，再用一次"], CYAN,
     "长文负责讲透，短视频负责让人看完。"),
]


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text_center(draw, xy, text, fnt, fill):
    draw.text(xy, text, font=fnt, fill=fill, anchor="mm")


def wrap(draw, text, fnt, max_width):
    lines, cur = [], ""
    for ch in text:
        if ch in "，。？！：；、" and cur:
            cur += ch
            continue
        if draw.textlength(cur + ch, font=fnt) > max_width and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def frame(t):
    scene = next(s for s in SCENES if s[0] <= t < s[1])
    start, end, kicker, title, body, accent, subtitle = scene
    local = t - start
    p = ease(local / 0.55)

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")

    # soft background discs, drifting slowly
    for i, (cx, cy, r, col) in enumerate([
        (620, 150, 260, BLUE), (60, 1050, 300, PINK), (660, 980, 180, CYAN)
    ]):
        drift = math.sin(t * 0.7 + i) * 18
        d.ellipse([cx - r + drift, cy - r, cx + r + drift, cy + r],
                  fill=col + (28,))

    # top bar
    d.text((48, 58), "TK", font=font(34, True), fill=TEXT)
    d.text((112, 62), "ARTICLE TO VIDEO", font=font(20), fill=MUTED)
    d.rounded_rectangle([48, 112, 672, 120], radius=4, fill=(255, 255, 255, 36))
    d.rounded_rectangle([48, 112, max(64, 48 + 624 * t / DURATION), 120], radius=4, fill=accent)

    # main card slides up
    y_off = int((1 - p) * 70)
    card = [48, 190 + y_off, 672, 930 + y_off]
    rounded(d, card, 36, PANEL + (235,), outline=accent + (120,), width=2)

    # kicker pill
    pill_w = int(d.textlength(kicker, font=font(30, True))) + 56
    rounded(d, [84, 238 + y_off, 84 + pill_w, 302 + y_off], 32, accent)
    d.text((112, 252 + y_off), kicker, font=font(30, True), fill=(10, 16, 28))

    # title, staggered lines
    y = 410 + y_off
    for i, line in enumerate(title):
        lp = ease((local - 0.12 * i) / 0.5)
        x = 84 - int((1 - lp) * 60)
        d.text((x, y), line, font=font(72, True), fill=TEXT)
        y += 96

    # body
    y += 28
    for line in body:
        d.ellipse([88, y + 14, 104, y + 30], fill=accent)
        d.text((126, y), line, font=font(38), fill=MUTED)
        y += 62

    # step dots
    idx = SCENES.index(scene)
    for i in range(len(SCENES)):
        cx = W // 2 + (i - (len(SCENES) - 1) / 2) * 34
        col = accent if i == idx else (255, 255, 255, 70)
        r = 9 if i == idx else 6
        d.ellipse([cx - r, 982 - r, cx + r, 982 + r], fill=col)

    # subtitle block
    lines = wrap(d, subtitle, font(36, True), 560)
    box_h = 44 + len(lines) * 50
    rounded(d, [48, 1040, 672, 1040 + box_h], 24, (0, 0, 0, 150))
    sy = 1040 + box_h / 2 - (len(lines) - 1) * 25
    for line in lines:
        text_center(d, (W / 2, sy), line, font(36, True), TEXT)
        sy += 50

    return img


def make_stems():
    """Original synth pad + transition clicks, saved as separate stems."""
    import wave
    import numpy as np

    sr = 48000
    n = int(DURATION * sr)
    t = np.arange(n) / sr
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
              (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
    music = np.zeros(n)
    seg = DURATION / len(chords)
    for i, chord in enumerate(chords):
        mask = (t >= i * seg) & (t < (i + 1) * seg)
        lt = t[mask] - i * seg
        env = np.minimum(1, lt / 0.8) * np.minimum(1, (seg - lt) / 0.8)
        tone = sum(np.sin(2 * np.pi * f * lt) + 0.35 * np.sin(4 * np.pi * f * lt)
                   for f in chord) / len(chord)
        music[mask] += tone * env
    music *= 0.16 * np.minimum(1, t / 0.5) * np.minimum(1, (DURATION - t) / 1.2)

    sfx = np.zeros(n)
    for start, *_ in SCENES[1:]:
        idx = int(start * sr)
        click_t = np.arange(int(0.09 * sr)) / sr
        click = np.sin(2 * np.pi * 880 * click_t) * np.exp(-click_t * 45) * 0.25
        sfx[idx:idx + len(click)] += click

    for name, data in (("music.wav", music), ("sfx.wav", sfx)):
        pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
        with wave.open(str(ROOT / "output" / name), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())


def main():
    out = ROOT / "output" / "tk-article-to-video-9x16.mp4"
    voice = ROOT / "output" / "voice.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    make_stems()

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-",
        "-i", str(voice),
        "-i", str(ROOT / "output" / "music.wav"),
        "-i", str(ROOT / "output" / "sfx.wav"),
        "-filter_complex",
        "[1:a]atempo=1.15,apad,atrim=0:20.4,volume=1.0[v];"
        "[2:a]volume=0.55[m];[3:a]volume=0.7[s];"
        "[v][m][s]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-16:TP=-1.5:LRA=11[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
        "-t", str(DURATION), "-movflags", "+faststart", str(out),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DURATION * FPS)
    for i in range(total):
        proc.stdin.write(frame(i / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise SystemExit(f"ffmpeg failed: {proc.returncode}")

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(out), "-an", "-c:v", "copy",
         str(ROOT / "output" / "tk-article-to-video-9x16-silent.mp4")],
        check=True,
    )

    # contact sheet for a quick visual check
    thumbs = [frame(t).resize((240, 427)) for t in (1.5, 5.0, 9.0, 13.0, 16.0, 19.0)]
    sheet = Image.new("RGB", (240 * 3, 427 * 2), BG)
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % 3) * 240, (i // 3) * 427))
    sheet.save(ROOT / "output" / "contact-sheet.jpg", quality=88)
    print(out)


if __name__ == "__main__":
    main()
