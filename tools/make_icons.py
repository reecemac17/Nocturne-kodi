#!/usr/bin/env python3
"""Draw Nocturne's player icons (white on transparent) into skin.nocturne/media/nc/.

The skin tints them with colordiffuse. Needs Pillow:  python3 tools/make_icons.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'skin.nocturne', 'media', 'nc')
FONT = os.path.join(ROOT, 'skin.nocturne', 'fonts', 'Inter-Bold.ttf')
SIZE = 96
SS = 4                      # supersampling
S = SIZE * SS
W = int(S * 0.07)           # stroke width
WHITE = (255, 255, 255, 255)


def canvas():
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def rounded_poly(d, pts, r):
    """Filled polygon with softened corners (a round-joined outline of width 2r around it)."""
    d.polygon(pts, fill=WHITE)
    d.line(pts + [pts[0], pts[1]], fill=WHITE, width=int(2 * r), joint='curve')


def play(d):
    r = S * 0.03
    rounded_poly(d, [(S * 0.36, S * 0.28), (S * 0.36, S * 0.72), (S * 0.72, S * 0.5)], r)


def pause(d):
    for x in (0.30, 0.56):
        d.rounded_rectangle([S * x, S * 0.24, S * (x + 0.14), S * 0.76], radius=S * 0.03, fill=WHITE)


def stop(d):
    d.rounded_rectangle([S * 0.28, S * 0.28, S * 0.72, S * 0.72], radius=S * 0.05, fill=WHITE)


def skip(d, forward):
    """Circular arrow with "10" in the middle: open at the top-left (back) or top-right (forward)."""
    c, r = S / 2, S * 0.34
    box = [c - r, c - r, c + r, c + r]
    top = c - r
    if forward:
        d.arc(box, -20, 270, fill=WHITE, width=W)
        head = [(c + S * 0.11, top), (c - S * 0.02, top - S * 0.09), (c - S * 0.02, top + S * 0.09)]
    else:
        d.arc(box, -90, 200, fill=WHITE, width=W)
        head = [(c - S * 0.11, top), (c + S * 0.02, top - S * 0.09), (c + S * 0.02, top + S * 0.09)]
    d.polygon(head, fill=WHITE)
    font = ImageFont.truetype(FONT, int(S * 0.27))
    d.text((c, c + S * 0.02), '10', font=font, fill=WHITE, anchor='mm')


def next_ep(d):
    r = S * 0.025
    rounded_poly(d, [(S * 0.29, S * 0.30), (S * 0.29, S * 0.70), (S * 0.58, S * 0.5)], r)
    d.rounded_rectangle([S * 0.64, S * 0.26, S * 0.74, S * 0.74], radius=S * 0.025, fill=WHITE)


def subtitles(d):
    d.rounded_rectangle([S * 0.16, S * 0.24, S * 0.84, S * 0.72], radius=S * 0.08, outline=WHITE, width=W)
    d.rounded_rectangle([S * 0.28, S * 0.43, S * 0.44, S * 0.50], radius=S * 0.03, fill=WHITE)
    d.rounded_rectangle([S * 0.50, S * 0.43, S * 0.72, S * 0.50], radius=S * 0.03, fill=WHITE)
    d.rounded_rectangle([S * 0.28, S * 0.56, S * 0.60, S * 0.63], radius=S * 0.03, fill=WHITE)
    # speech-bubble tail
    d.polygon([(S * 0.30, S * 0.70), (S * 0.30, S * 0.82), (S * 0.44, S * 0.70)], fill=WHITE)


def audio(d):
    # speaker
    d.polygon([(S * 0.18, S * 0.40), (S * 0.30, S * 0.40), (S * 0.46, S * 0.26), (S * 0.46, S * 0.74),
               (S * 0.30, S * 0.60), (S * 0.18, S * 0.60)], fill=WHITE)
    c = (S * 0.46, S * 0.5)
    for r in (S * 0.14, S * 0.27):
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], -50, 50, fill=WHITE, width=W)


def settings(d):
    c = S / 2
    ro, ri = S * 0.36, S * 0.27
    for i in range(8):
        a = i * math.pi / 4
        pts = [(c + rr * math.cos(a + da), c + rr * math.sin(a + da))
               for da, rr in ((-0.2, ri), (-0.12, ro), (0.12, ro), (0.2, ri))]
        d.polygon(pts, fill=WHITE)
    d.ellipse([c - ri, c - ri, c + ri, c + ri], fill=WHITE)
    h = S * 0.11
    d.ellipse([c - h, c - h, c + h, c + h], fill=(0, 0, 0, 0))


def source(d):
    """Stacked layers: pick another source."""
    for i, y in enumerate((0.30, 0.46, 0.62)):
        pts = [(S * 0.5, S * (y - 0.12)), (S * 0.84, S * y), (S * 0.5, S * (y + 0.12)), (S * 0.16, S * y)]
        if i == 0:
            d.polygon(pts, fill=WHITE)
        else:
            d.line([pts[3], pts[2], pts[1]], fill=WHITE, width=W, joint='curve')


def circle(d):
    d.ellipse([0, 0, S - 1, S - 1], fill=WHITE)


ICONS = {
    'osd_play': play, 'osd_pause': pause, 'osd_stop': stop,
    'osd_back10': lambda d: skip(d, False), 'osd_fwd10': lambda d: skip(d, True),
    'osd_next': next_ep, 'osd_subtitles': subtitles, 'osd_audio': audio,
    'osd_settings': settings, 'osd_source': source, 'circle': circle,
}

if __name__ == '__main__':
    for name, draw in ICONS.items():
        im, d = canvas()
        draw(d)
        im.resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, f'{name}.png'), optimize=True)
        print(f'wrote media/nc/{name}.png')
