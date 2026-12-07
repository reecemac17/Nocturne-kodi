#!/usr/bin/env python3
"""Build Nocturne's startup intro: draws its images into skin.nocturne/media/nc/intro/
and writes xml/Startup.xml and xml/Custom_1154_NocturneIntro.xml.

The wordmark is drawn letter by letter with Inter Black, so the XML needs each letter's
position; that's why one script makes both. Needs Pillow:  python3 tools/make_intro.py

Timeline (ms): the crescent spins and grows in, the play triangle pops in, then the logo
slides left while NOCTURNE rises in letter by letter. At END_MS, or on any button, the
intro is replaced by Kodi's startup window (Home by default), and its close animation
zooms in gently and fades out.

Why two windows: Kodi opens Startup.xml, and any window that opens straight away, before
its animation clock runs, so their opening animations jump to the end. Startup.xml
therefore opens the intro with a zero-second alarm, which fires once Kodi is running.
Every animation also ends on the finished logo, so the worst case is a still logo.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, 'skin.nocturne')
OUT = os.path.join(SKIN, 'media', 'nc', 'intro')
STARTUP_XML = os.path.join(SKIN, 'xml', 'Startup.xml')
INTRO_XML = os.path.join(SKIN, 'xml', 'Custom_1154_NocturneIntro.xml')
INTRO_ID = 1154
FONT = os.path.join(SKIN, 'fonts', 'Inter-Black.ttf')

SS = 4                  # supersampling
SCREEN_W, SCREEN_H = 1920, 1080
BOX = 300               # logo box; the crescent fills its middle 60%, as in the skin icon
WORD = 'NOCTURNE'
FONT_PX = 132           # cap height about 96 px
TRACKING = 0.06         # extra letter spacing, in em
GAP = 58                # between the crescent and the wordmark
GLOW = 760

# timeline, ms
MOON_IN = 120           # crescent spins and grows in
PLAY_IN = 560           # play triangle pops in
SLIDE = 950             # logo slides left (700 ms)
LETTERS = 1450          # first letter rises in, once the logo is out of its way
LETTER_STEP = 45
GLOW_ALPHA = 0.3        # the glow's strength, baked into its image
END_MS = 3000           # then Home opens. Kodi's AlarmClock counts whole seconds.
OUT_MS = 450            # close animation

SKIP = 'ReplaceWindow($INFO[System.StartupWindow])'


def crescent_mask(size):
    """Same geometry as the skin icon (resources/icon.png)."""
    b = size * SS
    m = Image.new('L', (b, b), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([b * 0.2, b * 0.2, b * 0.8, b * 0.8], fill=255)
    d.ellipse([b * 0.36, b * 0.12, b * 0.92, b * 0.68], fill=0)
    return m.resize((size, size), Image.LANCZOS)


def white(mask):
    im = Image.new('RGBA', mask.size, (255, 255, 255, 0))
    im.putalpha(mask)
    return im


def draw_moon():
    white(crescent_mask(BOX)).save(os.path.join(OUT, 'moon.png'), optimize=True)


def draw_play():
    """The icon's play triangle, on its own so it can pop in. Returns its box (logo-box units, then px)."""
    pts = [(0.46, 0.5), (0.66, 0.62), (0.46, 0.74)]
    pad = 0.01
    x0, y0 = min(p[0] for p in pts) - pad, min(p[1] for p in pts) - pad
    x1, y1 = max(p[0] for p in pts) + pad, max(p[1] for p in pts) + pad
    w, h = round((x1 - x0) * BOX), round((y1 - y0) * BOX)
    m = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * BOX * SS, (y - y0) * BOX * SS) for x, y in pts], fill=255)
    white(m.resize((w, h), Image.LANCZOS)).save(os.path.join(OUT, 'play.png'), optimize=True)
    return x0, y0, w, h


def draw_glow():
    """A soft radial glow. Dithered, so the faint gradient doesn't show rings on screen."""
    s = 512
    rng = random.Random(7)
    m = Image.new('L', (s, s), 0)
    px = m.load()
    c = (s - 1) / 2
    for y in range(s):
        for x in range(s):
            r = math.hypot(x - c, y - c) / c
            v = max(0.0, 1 - r) ** 2.2 * 255 * GLOW_ALPHA
            px[x, y] = max(0, min(255, int(v + rng.random())))
    white(m).save(os.path.join(OUT, 'glow.png'), optimize=True)


def draw_letters():
    """One image per distinct letter. Returns [(char, x, y, w, h)] relative to the left end of the baseline."""
    font = ImageFont.truetype(FONT, FONT_PX * SS)
    track = TRACKING * FONT_PX
    placed, done = [], set()
    pen = 0.0
    for ch in WORD:
        l, t, r, b = font.getbbox(ch, anchor='ls')
        pad = 2 * SS
        w, h = round((r - l) / SS + 4), round((b - t) / SS + 4)
        if ch not in done:
            m = Image.new('L', (w * SS, h * SS), 0)
            ImageDraw.Draw(m).text((pad - l, pad - t), ch, font=font, fill=255, anchor='ls')
            white(m.resize((w, h), Image.LANCZOS)).save(os.path.join(OUT, f'letter_{ch}.png'), optimize=True)
            done.add(ch)
        placed.append((ch, pen + l / SS - 2, t / SS - 2, w, h))
        pen += font.getlength(ch) / SS + track
    width = pen - track
    cap = -font.getbbox('N', anchor='ls')[1] / SS
    return placed, width, cap


# Kodi hides a control until the first effect of its WindowOpen animation begins. Each animation
# starts with this do-nothing effect, so delayed effects don't hide the control (or a whole group).
# Every WindowOpen animation also ends where it has no effect at all: Kodi drops them when the
# close animation starts, so anything else would jump.
ANCHOR = '<effect type="fade" start="100" end="100" time="10"/>'


def effect(kind, start, end, delay, time, tween='cubic', easing='out', center=None):
    c = f' center="{center}"' if center else ''
    return (f'<effect type="{kind}" start="{start}" end="{end}" delay="{delay}" time="{time}" '
            f'tween="{tween}" easing="{easing}"{c}/>')


def animation(kind, effects, indent):
    """WindowOpen animations aren't reversible: if a button skips the intro halfway, Kodi would
    otherwise play it backwards before closing. This way it snaps to the logo and fades out."""
    t = '\t' * indent
    body = ''.join(f'\n{t}\t{e}' for e in effects)
    rev = ' reversible="false"' if kind == 'WindowOpen' else ''
    return f'{t}<animation type="{kind}"{rev}>{body}\n{t}</animation>'


def image(left, top, width, height, texture, color, effects, indent):
    t = '\t' * indent
    return f'''{t}<control type="image">
{t}\t<left>{left}</left>
{t}\t<top>{top}</top>
{t}\t<width>{width}</width>
{t}\t<height>{height}</height>
{t}\t<texture colordiffuse="{color}">{texture}</texture>
{animation('WindowOpen', [ANCHOR] + effects, indent + 1)}
{t}</control>'''


def background():
    return f'''		<control type="image">
			<width>{SCREEN_W}</width>
			<height>{SCREEN_H}</height>
			<texture colordiffuse="nc_bg">colors/white.png</texture>
		</control>'''


def intro_xml(play_box, letters, word_w, cap):
    visible_w = BOX * 0.6
    start = round((SCREEN_W - (visible_w + GAP + word_w)) / 2)
    box_left = round(start - BOX * 0.2)
    box_top = round(SCREEN_H / 2 - BOX / 2)
    slide = round(SCREEN_W / 2 - (start + visible_w / 2))      # starts centred on screen
    moon_cx, moon_cy = box_left + BOX // 2, box_top + BOX // 2
    px0, py0, pw, ph = play_box

    mark = [
        # The glow blooms past full size with the crescent, then settles (125% x 80% = 100%).
        image(moon_cx - GLOW // 2, moon_cy - GLOW // 2, GLOW, GLOW, 'nc/intro/glow.png', 'nc_accent', [
            effect('fade', 0, 100, MOON_IN, 600, 'sine'),
            effect('zoom', 40, 125, MOON_IN, 900, center='auto'),
            effect('zoom', 100, 80, MOON_IN + 900, 1000, 'sine', 'inout', center='auto'),
        ], 4),
        image(box_left, box_top, BOX, BOX, 'nc/intro/moon.png', 'nc_accent', [
            effect('fade', 0, 100, MOON_IN, 260, 'sine'),
            effect('rotate', -150, 0, MOON_IN, 900, center='auto'),
            effect('zoom', 35, 100, MOON_IN, 900, 'back', center='auto'),
        ], 4),
        image(round(box_left + px0 * BOX), round(box_top + py0 * BOX), pw, ph, 'nc/intro/play.png', 'nc_text', [
            effect('fade', 0, 100, PLAY_IN, 120, 'sine'),
            effect('zoom', 0, 100, PLAY_IN, 460, 'back', center='auto'),
        ], 4),
    ]

    word_left = start + visible_w + GAP
    baseline = SCREEN_H / 2 + cap / 2
    rise = []
    for i, (ch, x, y, w, h) in enumerate(letters):
        d = LETTERS + i * LETTER_STEP
        rise.append(image(round(word_left + x), round(baseline + y), w, h, f'nc/intro/letter_{ch}.png', 'nc_text', [
            effect('fade', 0, 100, d, 380, 'sine'),
            effect('slide', '0,44', '0,0', d, 620),
        ], 3))

    nl = '\n'
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by tools/make_intro.py: edit that, not this file.
     The Nocturne intro, opened by Startup.xml when Kodi starts. Any button skips it.
     Skin settings > Nocturne > Play the intro when Kodi starts turns it off. -->
<window type="window" id="{INTRO_ID}">
	<defaultcontrol always="true">100</defaultcontrol>
	<backgroundcolor>nc_bg</backgroundcolor>
	<onload>AlarmClock(nc_intro,{SKIP},00:{END_MS // 1000:02d},silent)</onload>
	<onunload>CancelAlarm(nc_intro,true)</onunload>
	<controls>
{background()}
		<control type="group">
{animation('WindowClose', [
        effect('zoom', 100, 108, 0, OUT_MS, 'sine', 'in', f'{SCREEN_W // 2},{SCREEN_H // 2}'),
        effect('fade', 100, 0, 0, OUT_MS, 'sine', 'in'),
    ], 3)}
			<control type="group">
{animation('WindowOpen', [ANCHOR, effect('slide', f'{slide},0', '0,0', SLIDE, 700, 'cubic', 'inout')], 4)}
{nl.join(mark)}
			</control>
{nl.join(rise)}
		</control>
		<control type="button" id="100">
			<width>{SCREEN_W}</width>
			<height>{SCREEN_H}</height>
			<texturefocus />
			<texturenofocus />
			<label />
			<onclick>{SKIP}</onclick>
			<onback>{SKIP}</onback>
			<onup>{SKIP}</onup>
			<ondown>{SKIP}</ondown>
			<onleft>{SKIP}</onleft>
			<onright>{SKIP}</onright>
		</control>
	</controls>
</window>
'''


def startup_xml():
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by tools/make_intro.py: edit that, not this file.
     Kodi opens this window first. It opens the intro ({INTRO_ID}) a moment later, once Kodi is
     running, or the startup window (Home by default) straight away if the intro is turned off. -->
<window>
	<backgroundcolor>nc_bg</backgroundcolor>
	<onload condition="Skin.HasSetting(nc.intro_off)">{SKIP}</onload>
	<onload condition="!Skin.HasSetting(nc.intro_off)">AlarmClock(nc_intro_open,ReplaceWindow({INTRO_ID}),00:00,silent)</onload>
	<controls>
{background()}
	</controls>
</window>
'''


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    draw_moon()
    draw_glow()
    play_box = draw_play()
    letters, word_w, cap = draw_letters()
    with open(INTRO_XML, 'w', encoding='utf-8') as f:
        f.write(intro_xml(play_box, letters, word_w, cap))
    with open(STARTUP_XML, 'w', encoding='utf-8') as f:
        f.write(startup_xml())
    print(f'wrote media/nc/intro/, xml/Startup.xml and xml/{os.path.basename(INTRO_XML)}'
          f' (wordmark {word_w:.0f} px wide)')
