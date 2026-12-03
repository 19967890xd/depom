import os, sys, math, json, random, importlib.util
import cairo
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('base', os.path.join(HERE, 'base.py'))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)
from math import pi as PI
W, H, FPS = 1080, 1920, 24
DUR = 95.7
clamp, sm, lerp, seg, win, kf, moving = B.clamp, B.sm, B.lerp, B.seg, B.win, B.kf, B.moving
setc, ell, circ, rrect, lgrad, mix, hexc = B.setc, B.ell, B.circ, B.rrect, B.lgrad, B.mix, B.hexc

# palette
CREAM, CREAM2 = '#f6efe6', '#efe3d3'
SAGE, SAGE2 = '#a8c3a0', '#8fae87'
TERRA, TERRA2 = '#e07a5f', '#c9634a'
NAVY, NAVY2 = '#3d405b', '#2f3249'
MUST, MUST2 = '#f2cc8f', '#e5b56a'
TEAL = '#81b29a'
BLUSH = '#f4a6a6'
SKY = '#bfe0ec'
DARK = '#2b2d42'

def fill(ctx, c, a=1.0): setc(ctx, c, a); ctx.fill()
def dk(c, k=0.86): return tuple(x * k for x in hexc(c))

SPEAK = [(5.6, 7.72, 'cal1'), (21.24, 24.18, 'es'), (64.96, 69.24, 'es'), (69.4, 71.92, 'torun'), (72.16, 77.28, 'dede')]
def mouth(n, t):
    for a, b, who in SPEAK:
        if a <= t < b and who == n: return B.env(t) * (0.5 + 0.5 * abs(math.sin(t * 16)))
    return 0.0

# ---------------------------------------------------------------- flat characters
PEOPLE = {
    'dede':  dict(skin='#e9b892', hair='grey', hairc='#d9d9de', top='#5b7db1', bottom=NAVY, shoe=DARK, glasses=True, mustache='#cfcfd6', h=1.0),
    'es':    dict(skin='#f1c7a3', hair='hijab', hairc='#9b7bb5', top=TERRA, bottom='#7a4a5a', shoe=DARK, h=0.95),
    'torun': dict(skin='#f6d0ad', hair='kid', hairc='#6b4226', top=MUST, bottom='#5b7db1', shoe=TERRA, h=0.62),
    'cal1':  dict(skin='#d8a07a', hair='short', hairc='#2b1d16', top=TEAL, bottom=NAVY, shoe=DARK, beard='#2b1d16', h=1.02),
    'cal2':  dict(skin='#f1c7a3', hair='bun', hairc='#5a3a2a', top='#f4a261', bottom=NAVY, shoe=DARK, h=0.96),
    'gen':   dict(skin='#e9b892', hair='short', hairc='#3a2a20', top=SAGE2, bottom=NAVY, shoe=DARK, h=1.0),
}
def P(**kw):
    d = dict(face=1, arms=((0.1, 0.1), (-0.1, 0.1)), walk=None, sit=False, mouth=0.0, smile=0.4, eyes='open', look=0.0,
             blush=0.0, tear=0.0, tilt=0.0, brow=0.0, jacket=None)
    d.update(kw); return d

def limb(ctx, x0, y0, a1, a2, l1, l2, w, col, end=None, endr=0):
    ex, ey = x0 + l1 * math.sin(a1), y0 + l1 * math.cos(a1)
    hx, hy = ex + l2 * math.sin(a1 + a2), ey + l2 * math.cos(a1 + a2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x0, y0); ctx.line_to(ex, ey); ctx.line_to(hx, hy); setc(ctx, col); ctx.set_line_width(w); ctx.stroke()
    if end: circ(ctx, hx, hy, endr); fill(ctx, end)
    return hx, hy

def person(ctx, name, x, y, s, p, t):
    st = PEOPLE[name]; f = p['face']; sc = s * st['h']
    bob = -abs(math.sin(p['walk'])) * 8 if p['walk'] is not None else 0
    breath = math.sin(t * 2.2 + x * 0.01) * 2
    ctx.save(); ctx.translate(x, y + bob * sc); ctx.scale(sc * f, sc)
    top, bot, skin = st['top'], st['bottom'], st['skin']
    (fa1, fa2), (ba1, ba2) = p['arms']
    hip_y = -230 if not p['sit'] else -150
    sh_y = hip_y - 175 + breath
    # back arm
    limb(ctx, -30, sh_y + 20, ba1, ba2, 95, 85, 38, dk(top, 0.8), dk(skin, 0.9), 19)
    # legs
    if p['sit']:
        for k, ox in enumerate((-8, 22)):
            col = bot if k else dk(bot, 0.85)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ox, hip_y + 10); ctx.line_to(ox + 150, hip_y + 10); ctx.line_to(ox + 150, -20)
            setc(ctx, col); ctx.set_line_width(48); ctx.stroke()
            ell(ctx, ox + 170, -16, 32, 16); fill(ctx, st['shoe'])
    else:
        for k, ox in enumerate((-14, 18)):
            sw = 0
            if p['walk'] is not None: sw = 0.35 * math.sin(p['walk'] + k * PI)
            col = bot if k else dk(bot, 0.85)
            fx, fy = limb(ctx, ox, hip_y + 10, sw, -abs(sw) * 0.4, 115, 110, 46, col)
            ell(ctx, fx + 16, fy + 4, 34, 16); fill(ctx, st['shoe'])
    # torso
    ctx.new_path(); ctx.move_to(-58, sh_y + 6); ctx.curve_to(-62, sh_y - 14, 62, sh_y - 14, 58, sh_y + 6)
    ctx.line_to(66, hip_y + 20); ctx.curve_to(30, hip_y + 34, -30, hip_y + 34, -66, hip_y + 20); ctx.close_path()
    fill(ctx, top)
    ctx.save(); ctx.new_path(); ctx.move_to(-58, sh_y + 6); ctx.curve_to(-62, sh_y - 14, 62, sh_y - 14, 58, sh_y + 6)
    ctx.line_to(66, hip_y + 20); ctx.curve_to(30, hip_y + 34, -30, hip_y + 34, -66, hip_y + 20); ctx.close_path(); ctx.clip()
    ctx.rectangle(-90, sh_y - 30, 52, 300); fill(ctx, dk(top, 0.88))
    if name == 'dede':
        ctx.move_to(-10, sh_y - 6); ctx.line_to(10, sh_y + 40); ctx.line_to(28, sh_y - 6); ctx.close_path(); fill(ctx, '#f6efe6')
        for k in range(3): circ(ctx, 10, sh_y + 60 + k * 40, 5); fill(ctx, '#f6efe6', 0.8)
    if p['jacket']:
        ctx.rectangle(-90, sh_y - 30, 80, 300); fill(ctx, p['jacket']); ctx.rectangle(30, sh_y - 30, 60, 300); fill(ctx, p['jacket'])
    ctx.restore()
    # neck & head
    ctx.rectangle(-12, sh_y - 34, 24, 30); fill(ctx, dk(skin, 0.92))
    hx, hy = 6, sh_y - 82
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(p['tilt'])
    head(ctx, st, p, t, name)
    ctx.restore()
    # front arm
    hand = limb(ctx, 34, sh_y + 20, fa1, fa2, 95, 85, 40, top, skin, 20)
    ctx.restore()
    return dict(hand=(x + f * sc * hand[0], y + bob * sc + sc * hand[1]), head=(x + f * sc * hx, y + bob * sc + sc * hy))

def head(ctx, st, p, t, name):
    skin, hc = st['skin'], st['hairc']; R = 50
    if st['hair'] == 'hijab':
        ell(ctx, -6, 8, 64, 74); fill(ctx, hc)
    if st['hair'] == 'bun':
        circ(ctx, -38, -40, 24); fill(ctx, hc)
    circ(ctx, 0, 0, R); fill(ctx, skin)
    ctx.save(); circ(ctx, 0, 0, R); ctx.clip(); ell(ctx, -40, 6, 30, 60); fill(ctx, dk(skin, 0.93)); ctx.restore()
    circ(ctx, -12, 6, 10); fill(ctx, dk(skin, 0.9))        # ear
    # hair
    if st['hair'] == 'grey':
        ctx.new_path(); ctx.arc(0, -4, R + 2, PI * 1.05, PI * 1.6); ctx.line_to(-10, -30); ctx.curve_to(-30, -20, -44, -4, -50, 10); ctx.close_path(); fill(ctx, hc)
        ctx.new_path(); ctx.arc(-2, -6, R + 1, PI * 1.6, PI * 1.85); ctx.line_to(20, -40); ctx.close_path(); fill(ctx, hc)
    elif st['hair'] in ('short', 'kid'):
        ctx.new_path(); ctx.arc(0, -2, R + 4, PI * 0.95, PI * 2.0); ctx.curve_to(40, -30, 10, -34, -20, -26); ctx.curve_to(-36, -16, -46, 0, -52, 12); ctx.close_path(); fill(ctx, hc)
    elif st['hair'] == 'bun':
        ctx.new_path(); ctx.arc(0, -2, R + 3, PI * 0.9, PI * 2.0); ctx.curve_to(36, -32, 0, -30, -30, -20); ctx.curve_to(-44, -8, -50, 10, -52, 22); ctx.close_path(); fill(ctx, hc)
    elif st['hair'] == 'hijab':
        ctx.new_path(); ctx.move_to(-56, 50); ctx.curve_to(-66, -30, -40, -62, 4, -62); ctx.curve_to(40, -62, 56, -40, 54, -10)
        ctx.curve_to(44, -30, 26, -40, 8, -40); ctx.curve_to(-20, -40, -32, -20, -34, 4); ctx.curve_to(-36, 30, -30, 50, -22, 60); ctx.close_path(); fill(ctx, hc)
    # face
    lx = 14 + 4 * p['look']
    for ex in (lx - 4, lx + 22):
        if p['eyes'] == 'closed' or ((t + len(name)) % 4.1) < 0.12:
            ctx.new_path(); ctx.arc(ex, 0, 6, 0.15 * PI, 0.85 * PI); setc(ctx, DARK); ctx.set_line_width(3.5); ctx.stroke()
        elif p['eyes'] == 'happy':
            ctx.new_path(); ctx.arc(ex, 4, 6, 1.15 * PI, 1.85 * PI); setc(ctx, DARK); ctx.set_line_width(3.5); ctx.stroke()
        else:
            ell(ctx, ex, 0, 4.5, 6); fill(ctx, DARK)
    b = p['brow']
    for ex, inner in ((lx - 4, 1), (lx + 22, -1)):
        ctx.move_to(ex - 7 * inner, -14 + b * 2); ctx.line_to(ex + 7 * inner, -16 - b * 5)
        setc(ctx, dk(hc, 0.7) if st['hair'] != 'hijab' else '#5a3a2a'); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ell(ctx, lx + 34, 12, 7, 6); fill(ctx, dk(skin, 0.86))
    if st.get('beard'):
        ctx.new_path(); ctx.arc(10, 6, R - 2, 0.05 * PI, 0.95 * PI); ctx.close_path(); fill(ctx, st['beard'], 0.9)
    mx, my = lx + 14, 28
    m = p['mouth']
    if m > 0.06:
        ell(ctx, mx, my + 2, 8, 3 + 9 * m); fill(ctx, '#8a2a3a')
    else:
        s_ = p['smile']; ctx.move_to(mx - 9, my); ctx.curve_to(mx - 3, my + 9 * s_, mx + 3, my + 9 * s_, mx + 9, my)
        setc(ctx, '#8a2a3a'); ctx.set_line_width(3.5); ctx.stroke()
    if st.get('mustache'):
        ctx.move_to(mx - 14, my - 6); ctx.curve_to(mx - 6, my - 14, mx + 6, my - 14, mx + 14, my - 6); ctx.curve_to(mx + 6, my - 8, mx - 6, my - 8, mx - 14, my - 6)
        fill(ctx, st['mustache'])
    if p['blush'] > 0 or True:
        ell(ctx, lx - 6, 16, 9, 5); fill(ctx, BLUSH, 0.45 + 0.4 * p['blush'])
    if st.get('glasses'):
        for ex in (lx - 4, lx + 22):
            circ(ctx, ex, 0, 11); setc(ctx, DARK); ctx.set_line_width(3); ctx.stroke()
        ctx.move_to(lx + 7, 0); ctx.line_to(lx + 11, 0); ctx.stroke(); ctx.move_to(lx - 15, -2); ctx.line_to(-20, -2); ctx.stroke()
    if p['tear'] > 0:
        for k in range(2):
            ph = (t * 0.7 + k * 0.5) % 1
            ell(ctx, lx - 4, 10 + ph * 50, 4, 6); fill(ctx, '#9fd8ef', p['tear'] * (1 - ph))

# ---------------------------------------------------------------- props (flat)
def plant(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for k, (a, c) in enumerate(((-0.6, SAGE2), (-0.2, SAGE), (0.25, SAGE2), (0.6, SAGE))):
        ctx.save(); ctx.rotate(a); ell(ctx, 0, -120, 30, 100); fill(ctx, c); ctx.restore()
    rrect(ctx, -55, -40, 110, 90, 14); fill(ctx, TERRA)
    ctx.restore()

def window(ctx, x, y, w, h, t, sky=SKY, sun=False):
    rrect(ctx, x - 14, y - 14, w + 28, h + 28, 16); fill(ctx, '#ffffff')
    rrect(ctx, x, y, w, h, 8); fill(ctx, sky)
    ctx.save(); rrect(ctx, x, y, w, h, 8); ctx.clip()
    if sun: circ(ctx, x + w * 0.7, y + h * 0.4, 50); fill(ctx, MUST)
    for k in range(2):
        cx_ = x + ((t * 12 + k * 220) % (w + 200)) - 100
        for dx, dy, r in ((0, 0, 30), (30, -12, 36), (64, 0, 28)): circ(ctx, cx_ + dx, y + 80 + k * 110 + dy, r)
        fill(ctx, '#ffffff', 0.9)
    ctx.rectangle(x, y + h - 70, w, 70); fill(ctx, SAGE2, 0.8)
    ctx.restore()
    ctx.rectangle(x + w / 2 - 5, y, 10, h); fill(ctx, '#ffffff')

def room(ctx, wall=CREAM, floor='#d9b99b'):
    ctx.rectangle(-600, -400, 2300, 1700); fill(ctx, wall)
    ctx.rectangle(-600, 1250, 2300, 1200); fill(ctx, floor)
    ctx.rectangle(-600, 1238, 2300, 14); fill(ctx, dk(floor, 0.9))

def sofa(ctx, x, y, s=1.0, front=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if not front:
        rrect(ctx, -230, -400, 400, 300, 50); fill(ctx, TEAL)
        rrect(ctx, -250, -150, 440, 120, 34); fill(ctx, dk(TEAL, 0.9))
        for lx in (-220, 150): rrect(ctx, lx, -40, 26, 40, 6); fill(ctx, '#7a5a40')
        rrect(ctx, -270, -260, 80, 220, 36); fill(ctx, dk(TEAL, 0.95))
    else:
        rrect(ctx, 150, -260, 80, 220, 36); fill(ctx, dk(TEAL, 0.95))
    ctx.restore()

def tea(ctx, x, y, s=1.0, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ell(ctx, 0, 6, 56, 12); fill(ctx, MUST2)
    ctx.move_to(-20, -56); ctx.curve_to(-8, -32, -8, -24, -20, 0); ctx.line_to(20, 0); ctx.curve_to(8, -24, 8, -32, 20, -56); ctx.close_path(); fill(ctx, TERRA2)
    ctx.rectangle(-20, -56, 40, 8); fill(ctx, '#ffffff', 0.5)
    for k in range(2):
        ph = (t * 0.7 + k / 2) % 1
        ctx.move_to(-6 + k * 12, -66 - ph * 60); ctx.curve_to(4 + k * 12, -80 - ph * 60, -14 + k * 12, -94 - ph * 60, -4 + k * 12, -108 - ph * 60)
        setc(ctx, '#ffffff', 0.7 * (1 - ph)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()

def baglama(ctx, x, y, s=1.0, rot=-0.5):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -10, -420, 20, 330, 6); fill(ctx, '#7a4a2a')
    rrect(ctx, -16, -470, 32, 60, 8); fill(ctx, '#5a3420')
    ctx.new_path(); ctx.move_to(0, -110); ctx.curve_to(-120, -90, -110, 80, 0, 90); ctx.curve_to(110, 80, 120, -90, 0, -110); ctx.close_path(); fill(ctx, '#b06a32')
    ctx.save(); ctx.new_path(); ctx.move_to(0, -110); ctx.curve_to(-120, -90, -110, 80, 0, 90); ctx.curve_to(110, 80, 120, -90, 0, -110); ctx.clip()
    ctx.rectangle(-130, -120, 60, 220); fill(ctx, '#9a5a28'); ctx.restore()
    ell(ctx, 0, 0, 70, 55); fill(ctx, '#e8c48a')
    for k in (-5, 0, 5): ctx.move_to(k, -440); ctx.line_to(k * 1.4, 40); setc(ctx, '#ffffff', 0.8); ctx.set_line_width(2); ctx.stroke()
    ctx.restore()

def badge(ctx, x, y, r, kind, t, a=1.0, ring=None, dashed=False):
    if a <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(a, a)
    circ(ctx, 0, 6, r); fill(ctx, '#000', 0.08)
    circ(ctx, 0, 0, r); fill(ctx, '#ffffff' if not dashed else CREAM)
    if ring: circ(ctx, 0, 0, r); setc(ctx, ring); ctx.set_line_width(8); ctx.stroke()
    if dashed:
        circ(ctx, 0, 0, r - 6); ctx.set_dash([16, 12]); setc(ctx, '#b8b0a6'); ctx.set_line_width(6); ctx.stroke(); ctx.set_dash([])
    icon(ctx, kind, 0, 0, r / 90, t)
    ctx.restore()

def icon(ctx, kind, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if kind == 'pill':
        rrect(ctx, -32, -40, 64, 90, 14); fill(ctx, '#e8eef2'); rrect(ctx, -36, -56, 72, 22, 8); fill(ctx, TERRA)
        rrect(ctx, -22, -10, 44, 26, 4); fill(ctx, SKY)
    elif kind == 'bill':
        rrect(ctx, -40, -52, 80, 104, 8); fill(ctx, '#e8eef2')
        for k in range(3): rrect(ctx, -26, -32 + k * 22, 52, 8, 4); fill(ctx, '#c8ccd4')
        circ(ctx, 18, 30, 16); fill(ctx, TERRA)
    elif kind == 'cloud':
        for dx, dy, r in ((-26, 0, 26), (6, -14, 32), (34, 4, 24)): circ(ctx, dx, dy, r)
        fill(ctx, '#9aa3b5')
        for k in range(3): rrect(ctx, -20 + k * 22, 34, 6, 22, 3); fill(ctx, '#6fa8dc')
    elif kind == 'school':
        rrect(ctx, -40, -36, 80, 84, 16); fill(ctx, MUST2); rrect(ctx, -26, -6, 52, 28, 6); fill(ctx, TERRA)
    elif kind == 'q':
        B.font(ctx, 110, black=True); e = ctx.text_extents('?'); ctx.move_to(-e[4] / 2, 38); ctx.show_text('?') if False else None
        ctx.text_path('?'); fill(ctx, '#b8b0a6')
    elif kind == 'mom':
        circ(ctx, 0, -16, 26); fill(ctx, '#f1c7a3'); ctx.new_path(); ctx.arc(0, -18, 28, PI, 2 * PI); ctx.close_path(); fill(ctx, '#d9d9de')
        ctx.new_path(); ctx.arc(0, 50, 40, PI, 2 * PI); ctx.close_path(); fill(ctx, '#9b7bb5')
    elif kind == 'ring':
        circ(ctx, 0, 8, 30); setc(ctx, MUST2); ctx.set_line_width(12); ctx.stroke()
        ctx.move_to(-12, -26); ctx.line_to(0, -42); ctx.line_to(12, -26); ctx.close_path(); fill(ctx, SKY)
    elif kind == 'kid':
        circ(ctx, 0, -12, 24); fill(ctx, '#f6d0ad'); ctx.new_path(); ctx.arc(0, 48, 36, PI, 2 * PI); ctx.close_path(); fill(ctx, MUST)
    elif kind == 'case':
        rrect(ctx, -46, -26, 92, 64, 10); fill(ctx, '#8a5a3a'); rrect(ctx, -16, -42, 32, 18, 6); setc(ctx, '#8a5a3a'); ctx.set_line_width(6); ctx.stroke()
    elif kind == 'self':
        circ(ctx, 0, -14, 26); fill(ctx, '#d8d0c6'); ctx.new_path(); ctx.arc(0, 50, 40, PI, 2 * PI); ctx.close_path(); fill(ctx, '#d8d0c6')
    elif kind == 'book':
        rrect(ctx, -44, -32, 88, 64, 6); fill(ctx, '#5b7db1'); ctx.rectangle(-2, -32, 4, 64); fill(ctx, '#ffffff', 0.7)
    elif kind == 'laptop':
        rrect(ctx, -40, -40, 80, 54, 6); fill(ctx, NAVY); rrect(ctx, -32, -33, 64, 40, 3); fill(ctx, SKY)
        rrect(ctx, -54, 16, 108, 12, 6); fill(ctx, '#b8bcc6')
    elif kind == 'coin':
        circ(ctx, 0, 0, 34); fill(ctx, MUST2); circ(ctx, 0, 0, 22); fill(ctx, MUST)
    elif kind == 'people':
        for dx, c in ((-24, TERRA), (24, TEAL)):
            circ(ctx, dx, -14, 18); fill(ctx, '#f1c7a3'); ctx.new_path(); ctx.arc(dx, 40, 28, PI, 2 * PI); ctx.close_path(); fill(ctx, c)
    elif kind == 'clock':
        circ(ctx, 0, 0, 40); fill(ctx, '#ffffff'); circ(ctx, 0, 0, 40); setc(ctx, NAVY); ctx.set_line_width(6); ctx.stroke()
        for ln, sp, wd in ((28, 3.0, 4), (18, 0.3, 6)):
            a = t * sp - PI / 2; ctx.move_to(0, 0); ctx.line_to(ln * math.cos(a), ln * math.sin(a)); setc(ctx, NAVY); ctx.set_line_width(wd); ctx.stroke()
    ctx.restore()

def textc(ctx, txt, x, y, size, col, a=1.0, bold=True, italic=False):
    B.font(ctx, size, italic=italic, black=False) if not bold else ctx.select_font_face('Inter', cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size); e = ctx.text_extents(txt); ctx.move_to(x - e[4] / 2, y); setc(ctx, col, a); ctx.show_text(txt)

def cam(ctx, fx, fy, z): ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-fx, -fy)
def ease_cam(t, t0, a, b):
    u = sm((t - t0) / 6.0); return tuple(lerp(x, y, u) for x, y in zip(a, b))

# ---------------------------------------------------------------- scenes
def sc_office(ctx, t):
    ctx.save(); cam(ctx, *ease_cam(t, 0, (540, 1000, 1.0), (520, 980, 1.08)))
    room(ctx, '#eef1f4', '#c9cfd8')
    window(ctx, 120, 430, 360, 430, t, sun=True); window(ctx, 600, 430, 360, 430, t)
    # garland + banner
    rrect(ctx, 150, 220, 780, 110, 55); fill(ctx, TERRA)
    textc(ctx, 'İyi emeklilikler!', 540, 295, 56, '#ffffff')
    for k in range(5):
        x = 80 + k * 230; y = 160 + 12 * math.sin(t * 2 + k)
        ell(ctx, x, y, 34, 42); fill(ctx, [MUST, SAGE, BLUSH, SKY, MUST2][k])
        ctx.move_to(x, y + 42); ctx.curve_to(x + 10, y + 80, x - 10, y + 100, x, y + 140); setc(ctx, '#b8b0a6'); ctx.set_line_width(2); ctx.stroke()
    rrect(ctx, 660, 1080, 400, 170, 12); fill(ctx, '#b9a48e')
    rrect(ctx, 760, 990, 150, 96, 8); fill(ctx, NAVY); rrect(ctx, 770, 1000, 130, 72, 4); fill(ctx, SKY)
    plant(ctx, 980, 1250, 0.9)
    clap = 0.25 * abs(math.sin(t * 8))
    person(ctx, 'cal2', 170, 1330, 0.95, P(face=1, smile=0.8, eyes='happy', arms=((1.2, 0.8 + clap), (1.0, 1.1 + clap))), t)
    give = 3.2 < t < 4.8
    person(ctx, 'cal1', 760, 1340, 1.0, P(face=-1, smile=0.7, mouth=mouth('cal1', t), arms=((1.3, -0.1), (-0.1, 0.1)) if give else ((0.6, 0.9), (-0.1, 0.1))), t)
    hold = t > 4.6
    r = person(ctx, 'dede', 460, 1340, 1.0, P(face=1, smile=0.7, eyes='happy' if hold else 'open', blush=0.6 if hold else 0,
                                           arms=((0.9, 1.0), (0.6, 1.4)) if hold else ((0.1, 0.1), (-0.1, 0.1))), t)
    if t > 3.2:
        u = seg(t, 3.6, 4.6); hx, hy = r['hand']
        px, py = lerp(680, hx + 10, u), lerp(1000, hy - 50, u)
        rrect(ctx, px - 62, py - 80, 124, 160, 12); fill(ctx, '#8a5a3a'); rrect(ctx, px - 46, py - 64, 92, 128, 8); fill(ctx, MUST)
        textc(ctx, '40', px, py + 18, 48, '#8a5a3a')
    ctx.restore()

def panel(ctx, x, y, w, h, a, draw):
    if a <= 0.01: return
    ctx.save(); ctx.translate(0, (1 - a) * 60)
    rrect(ctx, x, y + 10, w, h, 36); fill(ctx, '#000', 0.08 * a)
    rrect(ctx, x, y, w, h, 36); ctx.save(); ctx.clip(); ctx.push_group(); draw(x, y, w, h); ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    ctx.restore()

def sc_morning(ctx, t):
    ctx.rectangle(0, 0, W, H); fill(ctx, CREAM)
    def p_clock(x, y, w, h):
        ctx.rectangle(x, y, w, h); fill(ctx, '#fde2c4')
        circ(ctx, x + w / 2, y + h * 0.95, 160); fill(ctx, MUST)
        sh = 6 * math.sin(t * 50) if t < 9.4 else 0
        ctx.save(); ctx.translate(x + w / 2 + sh, y + h * 0.45)
        for sg in (-1, 1): circ(ctx, sg * 52, -60, 22); fill(ctx, TERRA)
        circ(ctx, 0, 0, 92); fill(ctx, TERRA); circ(ctx, 0, 0, 76); fill(ctx, '#ffffff')
        for ln, a, wd in ((54, -PI / 2, 6), (36, PI / 2, 8)): ctx.move_to(0, 0); ctx.line_to(ln * math.cos(a), ln * math.sin(a)); setc(ctx, NAVY); ctx.set_line_width(wd); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
        textc(ctx, '06:00', x + w / 2, y + h - 40, 54, NAVY)
    def p_shave(x, y, w, h):
        ctx.rectangle(x, y, w, h); fill(ctx, '#d6ecf3')
        rrect(ctx, x + 40, y + 40, w - 80, h - 60, 120); fill(ctx, '#ffffff')
        ctx.save(); ctx.translate(x + w / 2, y + h * 0.55); ctx.scale(2.0, 2.0)
        head(ctx, PEOPLE['dede'], P(face=1, smile=0.2), t, 'dede')
        for k in range(6): circ(ctx, 0 + k * 8, 34 + (k % 2) * 6, 10); fill(ctx, '#ffffff')
        ctx.restore()
        ctx.save(); ctx.translate(x + w * 0.82, y + h * 0.62 + 10 * math.sin(t * 6)); ctx.rotate(-0.6)
        rrect(ctx, -8, 0, 16, 90, 6); fill(ctx, NAVY); rrect(ctx, -26, -14, 52, 16, 4); fill(ctx, '#b8bcc6'); ctx.restore()
    def p_shirt(x, y, w, h):
        ctx.rectangle(x, y, w, h); fill(ctx, '#e3ecd8')
        cx_, cy_ = x + w / 2, y + h / 2 - 10
        ctx.move_to(cx_ - 30, cy_ - 150); ctx.curve_to(cx_ - 30, cy_ - 180, cx_ + 30, cy_ - 180, cx_ + 30, cy_ - 160); setc(ctx, '#8a8f98'); ctx.set_line_width(6); ctx.stroke()
        ctx.new_path(); ctx.move_to(cx_ - 120, cy_ - 110); ctx.line_to(cx_ + 120, cy_ - 110); ctx.line_to(cx_ + 170, cy_ - 40); ctx.line_to(cx_ + 120, cy_ - 10)
        ctx.line_to(cx_ + 110, cy_ + 160); ctx.line_to(cx_ - 110, cy_ + 160); ctx.line_to(cx_ - 120, cy_ - 10); ctx.line_to(cx_ - 170, cy_ - 40); ctx.close_path(); fill(ctx, '#5b7db1')
        ctx.move_to(cx_ - 40, cy_ - 110); ctx.line_to(cx_, cy_ - 60); ctx.line_to(cx_ + 40, cy_ - 110); ctx.close_path(); fill(ctx, '#ffffff')
        n = int(clamp((t - 11.4) / 1.4) * 4)
        for k in range(4): circ(ctx, cx_, cy_ - 40 + k * 46, 7); fill(ctx, '#ffffff' if k < n else '#3f5f93')
    def p_watch(x, y, w, h):
        ctx.rectangle(x, y, w, h); fill(ctx, '#f6dcd0')
        ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(-0.4)
        rrect(ctx, -220, -55, 440, 110, 55); fill(ctx, '#e9b892'); rrect(ctx, -240, -62, 70, 124, 30); fill(ctx, '#5b7db1')
        rrect(ctx, -10, -70, 70, 140, 12); fill(ctx, '#8a5a3a'); circ(ctx, 25, 0, 50); fill(ctx, MUST2); circ(ctx, 25, 0, 40); fill(ctx, '#ffffff')
        icon(ctx, 'clock', 25, 0, 0.9, t)
        ctx.restore()
    g = 34; w = (W - 3 * g) / 2; h = 640
    y0 = 200
    panel(ctx, g, y0, w, h, seg(t, 7.96, 8.4), p_clock)
    panel(ctx, g * 2 + w, y0, w, h, seg(t, 9.5, 9.9), p_shave)
    panel(ctx, g, y0 + h + g, w, h, seg(t, 11.2, 11.6), p_shirt)
    panel(ctx, g * 2 + w, y0 + h + g, w, h, seg(t, 13.1, 13.5), p_watch)

def sc_door(ctx, t):
    ctx.save(); cam(ctx, *ease_cam(t, 14.94, (600, 960, 1.1), (640, 900, 1.25)))
    room(ctx, '#f1e4d4', '#c8a587')
    rrect(ctx, 620, 360, 330, 880, 14); fill(ctx, '#8a5a3a')
    for k in range(2): rrect(ctx, 660, 410 + k * 420, 250, 360, 10); fill(ctx, '#7a4c30')
    circ(ctx, 670, 830, 18); fill(ctx, MUST2)
    rrect(ctx, 250, 600, 18, 40, 6); fill(ctx, '#7a5a40')
    ctx.move_to(259, 630); ctx.curve_to(200, 700, 200, 900, 230, 980); ctx.line_to(300, 980); ctx.curve_to(320, 900, 320, 700, 259, 630); fill(ctx, NAVY)
    plant(ctx, 1040, 1250, 0.8)
    x = kf(t, [(14.94, 300), (15.9, 470)])
    stop = t > 16.3
    arms = ((1.25, -0.2), (-0.1, 0.1)) if 15.3 < t < 17.5 else ((0.1, 0.1), (-0.1, 0.1))
    p = P(face=1, walk=t * 8 if 14.94 < t < 15.9 else None, arms=arms, smile=0.4 if not stop else -0.2, brow=0.6 if stop else 0)
    if t > 17.6: p['tilt'] = 0.12; p['look'] = -1
    person(ctx, 'dede', x, 1330, 1.0, p, t)
    ctx.restore()
    if t > 16.6:
        a = seg(t, 16.6, 17.0) * (1 - seg(t, 18.6, 19.0))
        for k in range(3):
            circ(ctx, 720 + k * 40, 600, 10 * clamp(a * 3 - k)); fill(ctx, NAVY, 0.7)

def sc_living(ctx, t):
    ctx.save(); cam(ctx, *ease_cam(t, 19.0, (560, 980, 1.05), (520, 940, 1.12)))
    room(ctx, '#f3e6d6', '#cfa984')
    window(ctx, 640, 420, 340, 420, t, sun=True)
    for fx_, fy_, c in ((110, 520, BLUSH), (300, 470, SKY)):
        rrect(ctx, fx_, fy_, 130, 160, 8); fill(ctx, '#ffffff'); rrect(ctx, fx_ + 14, fy_ + 14, 102, 132, 4); fill(ctx, c)
    ell(ctx, 540, 1420, 480, 90); fill(ctx, SAGE, 0.6)
    plant(ctx, 60, 1250, 0.9)
    sofa(ctx, 360, 1330)
    p = P(face=1, sit=True, arms=((0.9, 1.2), (0.6, 1.4)), smile=0.3)
    if t < 21.0:
        p = P(face=1, arms=((0.5, 2.4), (-0.4, 2.4)), jacket=NAVY, smile=0.2)
        r = person(ctx, 'dede', kf(t, [(19, 520), (20.5, 380)]), 1330, 1.0, p, t)
    else:
        if t >= 24.42: p['smile'] = -0.1; p['brow'] = 0.5; p['look'] = -1 if t < 32 else 0.5
        r = person(ctx, 'dede', 300, 1330, 1.0, p, t)
    sofa(ctx, 360, 1330, front=True)
    if t >= 21.24:
        ex = kf(t, [(21.24, 1250), (22.6, 780)])
        er = person(ctx, 'es', ex, 1340, 1.0, P(face=-1, walk=t * 8 if 21.24 < t < 22.6 else None, mouth=mouth('es', t), smile=0.6, arms=((1.0, 0.6), (-0.1, 0.1))), t)
        if t < 23.2: tea(ctx, er['hand'][0] - 8, er['hand'][1] - 4, 0.9, t)
    if t >= 23.2:
        rrect(ctx, 500, 1180, 180, 18, 8); fill(ctx, '#8a5a3a'); rrect(ctx, 580, 1196, 18, 54, 4); fill(ctx, '#8a5a3a')
        tea(ctx, 590, 1180, 0.9, t)
    ctx.restore()
    if t >= 25.62:
        spots = [(240, 520), (540, 430), (840, 520), (690, 760)]
        for k, (kind, t0) in enumerate((('pill', 25.8), ('bill', 27.6), ('cloud', 29.2), ('school', 30.6))):
            a = seg(t, t0, t0 + 0.4) * (1 - seg(t, 33.4, 33.9))
            x, y = spots[k]; y += 8 * math.sin(t * 1.5 + k)
            badge(ctx, x, y, 100, kind, t, a)
        if t > 31.9:
            badge(ctx, 330, 790, 100, 'q', t, seg(t, 31.9, 32.3) * (1 - seg(t, 33.6, 34.0)), dashed=True)

def sc_roles(ctx, t):
    ctx.rectangle(0, 0, W, H); fill(ctx, CREAM)
    circ(ctx, 540, 1000, 420); fill(ctx, '#f1e2cf')
    roles = [('mom', 'evlat', 34.3), ('ring', 'eş', 35.7), ('kid', 'baba', 37.0), ('case', 'çalışan', 38.5)]
    for k, (kind, label, t0) in enumerate(roles):
        a = seg(t, t0, t0 + 0.4)
        ang = -PI / 2 + k * PI / 2 + 0.12 * (t - 34)
        x, y = 540 + 340 * math.cos(ang), 960 + 340 * math.sin(ang)
        badge(ctx, x, y, 92, kind, t, a, ring=[TERRA, MUST2, TEAL, '#5b7db1'][k])
        if a > 0.5: textc(ctx, label, x, y + 140, 40, NAVY, a)
    if t > 40.5:
        a = seg(t, 40.6, 41.2)
        badge(ctx, 540, 380, 92, 'self', t, a, dashed=True)
        if a > 0.5: textc(ctx, 'kendisi', 540, 520, 40, '#b8b0a6', a)
    person(ctx, 'dede', 540, 1220, 0.8, P(face=1, smile=0.5 if t < 40.5 else -0.1, brow=0 if t < 40.5 else 0.6, eyes='happy' if t < 40.5 else 'open'), t)

def sc_attic(ctx, t):
    if t >= 48.1:
        ctx.rectangle(0, 0, W, H); fill(ctx, '#e9dccb')
        a = seg(t, 48.1, 48.6)
        ctx.save(); ctx.translate(540, 820); ctx.scale(lerp(0.9, 1.0, a), lerp(0.9, 1.0, a))
        rrect(ctx, -440, -330, 880, 660, 30); fill(ctx, '#000', 0.08)
        rrect(ctx, -430, -340, 860, 650, 28); fill(ctx, '#7a3b4a')
        for sg in (-1, 1):
            rrect(ctx, -410 if sg < 0 else 6, -320, 404, 610, 16); fill(ctx, '#fbf5ea')
            for k in range(9): ctx.rectangle(-380 if sg < 0 else 36, -240 + k * 62, 344, 2); fill(ctx, '#e3d8c6')
        ctx.restore()
        lines = [('Evladım,', -200, 600), ('ekmeğini', -200, 680), ('kazanırken', -200, 760), ('kendini', 200, 640), ('kaybetme.', 200, 720)]
        ta = seg(t, 50.6, 52.4)
        for k, (ln, dx, y) in enumerate(lines):
            aa = clamp(ta * 5 - k)
            ctx.select_font_face('Inter', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(50)
            e = ctx.text_extents(ln); ctx.move_to(540 + dx - e[4] / 2, y); setc(ctx, '#5a3a6a', aa); ctx.show_text(ln)
        ell(ctx, 760, 960, 26, 18); fill(ctx, TERRA, 0.25 * ta)
        return
    ctx.save(); cam(ctx, *ease_cam(t, 43.3, (540, 1000, 1.0), (520, 980, 1.08)))
    ctx.rectangle(-600, -400, 2300, 1700); fill(ctx, '#6d5a7a')
    ctx.move_to(-600, 700); ctx.line_to(540, -60); ctx.line_to(1700, 700); ctx.line_to(1700, -400); ctx.line_to(-600, -400); ctx.close_path(); fill(ctx, '#4f4060')
    circ(ctx, 540, 380, 110); fill(ctx, '#fde2c4'); ctx.rectangle(534, 270, 12, 220); fill(ctx, '#4f4060'); ctx.rectangle(430, 374, 220, 12); fill(ctx, '#4f4060')
    ctx.move_to(450, 410); ctx.line_to(630, 410); ctx.line_to(860, 1500); ctx.line_to(260, 1500); ctx.close_path(); fill(ctx, '#fff4dc', 0.18)
    ctx.rectangle(-600, 1250, 2300, 1200); fill(ctx, '#8a6a58')
    for bx, by, bw, bh in ((-40, 1050, 260, 200), (60, 900, 200, 150), (850, 1080, 260, 170), (900, 950, 180, 130)):
        rrect(ctx, bx, by, bw, bh, 10); fill(ctx, '#d4b48c'); ctx.rectangle(bx, by + bh / 2 - 6, bw, 12); fill(ctx, '#c49c70')
    baglama(ctx, 760, 1250, 0.7, 0.25)
    a = seg(t, 45.5, 46.2)
    hold = t > 46.0
    r = person(ctx, 'dede', 420, 1330, 1.0, P(face=1, smile=0.6, arms=((0.9, 1.0), (0.6, 1.4)) if hold else ((0.6, 0.5), (-0.1, 0.1))), t)
    hx, hy = r['hand']
    nx, ny = lerp(280, hx + 6, a), lerp(1300, hy - 10, a)
    rrect(ctx, nx - 40, ny - 55, 80, 110, 8); fill(ctx, '#7a3b4a'); rrect(ctx, nx - 26, ny - 30, 52, 20, 4); fill(ctx, MUST)
    ctx.restore()

def sc_play(ctx, t):
    if t < 62.42: cfg = ease_cam(t, 54.54, (460, 980, 1.25), (440, 960, 1.32))
    else: cfg = ease_cam(t, 62.42, (580, 980, 1.0), (600, 970, 1.04))
    ctx.save(); cam(ctx, *cfg)
    room(ctx, '#efe0d6', '#cfa984')
    window(ctx, 640, 420, 340, 420, t, sky='#f7c9a8', sun=True)
    ell(ctx, 540, 1420, 480, 90); fill(ctx, SAGE, 0.6)
    if t >= 62.42:
        rrect(ctx, 760, 520, 300, 740, 10); fill(ctx, '#e5d2c0')
        person(ctx, 'es', 900, 1340, 1.0, P(face=-1, mouth=mouth('es', t), smile=0.7, eyes='happy' if t > 66 else 'open', arms=((0.5, 2.1), (0.4, 2.1)), blush=0.6), t)
    sofa(ctx, 360, 1330)
    strum = 0.18 * math.sin(t * 9)
    cry = t > 58.5
    r = person(ctx, 'dede', 300, 1330, 1.0, P(face=1, sit=True, arms=((0.9, 1.0 + strum), (1.0, 1.5)), eyes='closed' if cry else 'open',
                                           smile=-0.1 if cry else 0.4, mouth=0.25 * abs(math.sin(t * 5)) if cry else 0, tear=1 if cry else 0, brow=0.5 if cry else 0), t)
    baglama(ctx, 380, 1090, 0.6, -1.0)
    sofa(ctx, 360, 1330, front=True)
    for k in range(5):
        ph = (t * 0.35 + k / 5) % 1
        x = 520 + k * 50 + 30 * math.sin(t * 1.6 + k); y = 1000 - ph * 520
        al = math.sin(ph * PI)
        col = [TERRA, '#5b7db1', MUST2, TEAL, BLUSH][k]
        ctx.save(); ctx.translate(x, y); ctx.rotate(-0.35); ell(ctx, 0, 0, 15, 11); ctx.restore(); fill(ctx, col, al)
        ctx.rectangle(x + 10, y - 66, 6, 64); fill(ctx, col, al)
        if k % 2: ctx.move_to(x + 16, y - 66); ctx.curve_to(x + 40, y - 56, x + 42, y - 40, x + 32, y - 26); setc(ctx, col, al); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()

def sc_age(ctx, t):
    ctx.save(); cam(ctx, *ease_cam(t, 69.4, (540, 980, 1.05), (540, 960, 1.1)))
    room(ctx, '#f3e6d6', '#cfa984')
    window(ctx, 640, 420, 340, 420, t, sun=True)
    plant(ctx, 60, 1250, 0.9)
    person(ctx, 'torun', 760, 1340, 1.0, P(face=-1, mouth=mouth('torun', t), smile=0.7, arms=((2.2, 0.2), (-0.1, 0.1)) if t < 72 else ((0.1, 0.1), (-0.1, 0.1))), t)
    person(ctx, 'dede', 420, 1340, 1.0, P(face=1, mouth=mouth('dede', t), smile=0.8, eyes='happy' if t > 72.2 else 'open', arms=((0.9, 0.9), (-0.1, 0.1)) if t > 72.2 else ((0.1, 0.1), (-0.1, 0.1))), t)
    ctx.restore()
    if t > 72.6:
        a = seg(t, 72.6, 73.1)
        ctx.save(); ctx.translate(300, 560 + (1 - a) * 40)
        rrect(ctx, -170, -110, 340, 220, 22); fill(ctx, '#000', 0.08 * a)
        rrect(ctx, -170, -120, 340, 220, 22); fill(ctx, '#ffffff', a)
        rrect(ctx, -146, -92, 100, 124, 10); fill(ctx, SKY, a)
        for k in range(3): rrect(ctx, -30, -80 + k * 36, 160, 14, 7); fill(ctx, '#d8dde5', a)
        textc(ctx, '63', 0, 200, 96, NAVY, a)
        ctx.restore()
    if t > 74.6:
        a = seg(t, 74.6, 75.2)
        ctx.save(); ctx.translate(790, 560 + (1 - a) * 40)
        circ(ctx, 0, 0, 130); fill(ctx, '#ffffff', a)
        ell(ctx, 0, 70, 90, 22); fill(ctx, '#8a6a58', a)
        ctx.move_to(0, 70); ctx.curve_to(0, 20, -6, -10, -10, -40); setc(ctx, SAGE2, a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.save(); ctx.translate(-34, -40); ctx.rotate(-0.5); ell(ctx, 0, 0, 30, 14); ctx.restore(); fill(ctx, SAGE, a)
        ctx.save(); ctx.translate(18, -20); ctx.rotate(0.4); ell(ctx, 0, 0, 28, 13); ctx.restore(); fill(ctx, SAGE, a)
        textc(ctx, 'yeni doğdum', 0, 200, 52, TERRA2, a)
        ctx.restore()

def sc_lesson(ctx, t):
    ctx.rectangle(0, 0, W, H); fill(ctx, CREAM)
    if t < 85.1:
        rrect(ctx, -40, 1300, W + 80, 80, 40); fill(ctx, '#d8cbbb')
        for k in range(12):
            x = (k * 120 - t * 260) % 1440 - 180; rrect(ctx, x, 1330, 60, 20, 10); fill(ctx, '#c4b6a4')
        kinds = ['book', 'laptop', 'bill', 'coin', 'people', 'case']
        for k in range(6):
            x = (k * 260 - t * 220) % 1560 - 240
            badge(ctx, x, 760 + 40 * math.sin(k), 86, kinds[k], t, 1.0)
        person(ctx, 'gen', 540, 1310, 1.0, P(face=1, walk=t * 10, smile=0.0, brow=0.4, arms=((0.6 * math.sin(t * 10), 0.3), (-0.6 * math.sin(t * 10), 0.3))), t)
        return
    if t < 89.5:
        rrect(ctx, -40, 1300, W + 80, 80, 40); fill(ctx, '#d8cbbb')
        person(ctx, 'gen', 540, 1310, 1.0, P(face=1, smile=-0.1, brow=0.7, look=0.5, arms=((0.1, 0.1), (-0.1, 0.1))), t)
        badge(ctx, 540, 560, 120, 'q', t, seg(t, 85.4, 85.9), dashed=True)
        return
    circ(ctx, 540, 1250, 300); fill(ctx, MUST, 0.7); circ(ctx, 540, 1250, 220); fill(ctx, MUST2, 0.6)
    ctx.rectangle(0, 1250, W, 700); fill(ctx, SAGE)
    a1 = seg(t, 90.8, 91.3); a2 = seg(t, 91.9, 92.4)
    textc(ctx, 'Doğdun, tamam.', 540, 560, 72, NAVY, a1)
    textc(ctx, 'Peki ne zaman', 540, 740, 88, TERRA2, a2)
    textc(ctx, 'kendin oldun?', 540, 850, 88, TERRA2, a2)

def sc_end(ctx, t):
    ctx.rectangle(0, 0, W, H); fill(ctx, CREAM)
    circ(ctx, 540, 1250, 300); fill(ctx, MUST, 0.7); ctx.rectangle(0, 1250, W, 700); fill(ctx, SAGE)
    a = seg(t, 93.3, 93.9)
    title(ctx, a, 640)
    textc(ctx, '@animasyonhikayeai', 540, 900, 44, NAVY, a)

def title(ctx, a, y):
    if a <= 0: return
    textc(ctx, 'Yeni', 540, y, 120, NAVY, a)
    textc(ctx, 'Doğdum', 540, y + 130, 140, TERRA2, a)

# ---------------------------------------------------------------- subtitles (white, black outline)
TEXTS = json.load(open(os.path.join(HERE, 'texts.json')))
_tr = json.load(open(os.path.join(HERE, 'transcript.json')))
assert len(_tr) == len(TEXTS)
def build_cues():
    cues = []
    for s, text in zip(_tr, TEXTS):
        words = text.split(); chunks = []; cur = []
        for wd in words:
            cand = ' '.join(cur + [wd])
            if cur and len(cand) > 52: chunks.append(' '.join(cur)); cur = [wd]
            else:
                cur.append(wd)
                if len(cand) > 26 and wd[-1] in '.,?!:”': chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        tot = sum(len(c) for c in chunks); t0 = s['start']; d = s['end'] - s['start']
        for c in chunks:
            dd = d * len(c) / tot; cues.append((t0, t0 + dd, c)); t0 += dd
    return cues
CUES = build_cues()
def draw_subs(ctx, t):
    if t > 89.4: return
    txt = None
    for i, (a, b, c) in enumerate(CUES):
        nxt = CUES[i + 1][0] if i + 1 < len(CUES) else DUR
        if a <= t < min(b + 0.35, nxt): txt = c
    if not txt: return
    ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(54)
    lines = B.wrap(ctx, txt, 900); lh = 70
    y0 = 1560 - (len(lines) - 1) * lh / 2
    for i, ln in enumerate(lines):
        e = ctx.text_extents(ln); ctx.move_to(540 - e[4] / 2, y0 + i * lh + 18); ctx.text_path(ln)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    setc(ctx, '#111111'); ctx.set_line_width(11); ctx.stroke_preserve(); setc(ctx, '#ffffff'); ctx.fill()

# ---------------------------------------------------------------- render with crossfades
SCENES = [(0, sc_office), (7.96, sc_morning), (14.94, sc_door), (19.0, sc_living), (34.04, sc_roles), (43.3, sc_attic),
          (54.54, sc_play), (69.4, sc_age), (77.6, sc_lesson), (93.2, sc_end)]
XF = 0.45
def scene_at(t):
    idx = 0
    for i, (t0, _) in enumerate(SCENES):
        if t >= t0: idx = i
    return idx

def render(ctx, t):
    i = scene_at(t)
    t0, fn = SCENES[i]
    if i > 0 and t - t0 < XF:
        ctx.save(); SCENES[i - 1][1](ctx, t); ctx.restore()
        ctx.push_group(); ctx.save(); fn(ctx, t); ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(sm((t - t0) / XF))
    else:
        ctx.save(); fn(ctx, t); ctx.restore()

def frame(surf, t):
    ctx = cairo.Context(surf); setc(ctx, CREAM); ctx.paint(); render(ctx, t)
    a = max(1 - t / 0.5, (t - (DUR - 0.6)) / 0.6, 0)
    if a > 0: setc(ctx, CREAM, clamp(a)); ctx.paint()
    if t < 3.2:
        a = seg(t, 0.2, 0.7) * (1 - seg(t, 2.6, 3.2))
        if a > 0:
            rrect(ctx, 190, 470, 700, 330, 40); setc(ctx, '#ffffff', 0.85 * a); ctx.fill()
            title(ctx, a, 600)
    draw_subs(ctx, t)
    surf.flush(); return bytes(surf.get_data())

if __name__ == '__main__':
    import subprocess
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if sys.argv[1] == 'png':
        for ts in sys.argv[3:]:
            frame(surf, float(ts)); surf.write_to_png(os.path.join(sys.argv[2], f'f_{float(ts):07.2f}.png'))
    else:
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fr in range(f0, f1): ff.stdin.write(frame(surf, fr / FPS))
        ff.stdin.close(); ff.wait()
