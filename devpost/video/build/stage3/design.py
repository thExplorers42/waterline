# v2 design system, exec'd inside render.py (shares F, ease, fade, col, wrap, img, P, W, H, IN).
# Type: Instrument Serif (display) + Atkinson Hyperlegible (body) + JetBrains Mono (cue labels).
# Colour: night blue, warm black, one water-cyan accent, warm ivory text. Grain + vignette on every designed frame.
import numpy as _np
NIGHT = (9, 19, 30); WARM = (15, 12, 10); IVORY = (238, 233, 222); AQUA = (95, 227, 255)
CARD = (22, 19, 17); EX = P["extra"]
_G = {}

def design_init():
    y = _np.linspace(0, 1, H)[:, None, None]; x = _np.linspace(-1, 1, W)[None, :, None]
    top = _np.array(NIGHT, float); bot = _np.array(WARM, float)
    g = top * (1 - y ** 0.8) + bot * (y ** 0.8)
    yy = _np.linspace(-1, 1, H)[:, None, None]
    vig = _np.clip(1 - 0.55 * ((x * 0.85) ** 2 + (yy * 1.0) ** 2) ** 1.2, 0.25, 1)
    g = g * vig
    _G["ground"] = Image.fromarray(_np.clip(g, 0, 255).astype(_np.uint8), "RGB").convert("RGBA")
    vg = _np.clip((1 - vig[..., 0]) * 255 * 0.85, 0, 255).astype(_np.uint8)
    v = Image.new("RGBA", (W, H), (0, 0, 0, 255)); v.putalpha(Image.fromarray(vg, "L")); _G["vig"] = v
    rng = _np.random.default_rng(7); _G["grain"] = []
    for i in range(6):
        n = rng.normal(0, 1, (H // 2, W // 2))
        a = _np.clip(_np.abs(n) * 15, 0, 40).astype(_np.uint8)
        c = _np.where(n > 0, 255, 0).astype(_np.uint8)
        im = Image.merge("RGBA", [Image.fromarray(c)] * 3 + [Image.fromarray(a)]).resize((W, H), Image.BILINEAR)
        _G["grain"].append(im)
    sh = Image.new("RGBA", (1010 + 120, 740 + 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([60, 74, 1070, 814], 18, fill=(0, 0, 0, 170)); _G["shadow"] = sh.filter(ImageFilter.GaussianBlur(26))
    _G["cards"] = {}

def ground(o, a=1.0, fi=0):
    g = _G["ground"]
    if a < 1: g = g.copy(); g.putalpha(int(255 * a))
    o.alpha_composite(g)

def finish(o, t, a=1.0):
    gr = _G["grain"][int(t * 24) % 6]
    if a < 1:
        gr = gr.copy(); gr.putalpha(gr.getchannel("A").point(lambda v: int(v * a)))
    o.alpha_composite(gr)

def T(d, xy, s, font, c, a, **k):
    if a > 0.002: d.text(xy, s, font=font, fill=col(c, a), **k)

def rise(t, t0, t1, fi=0.6, fo=0.5):
    a = fade(t, t0, t1, fi, fo); dy = (1 - ease((t - t0) / (fi * 1.3))) * 22
    return ease(a) if a < 1 else 1.0, dy

def para(d, x, y, text, font, c, a, maxw, lh):
    for ln in wrap(d, text, font, maxw):
        T(d, (x, y), ln, font, c, a); y += lh
    return y

# ---------------- 0:00 the night ----------------
def d_pain(o, d, t, a, c):
    ground(o, a)
    # a quiet shelf on the right; water rises to just over the bottom shelf
    sx0, sx1 = 1210, 1730; rows = [930, 742, 560, 378]; sa = a * min(1, t / 1.2) * 0.55
    for yy in rows: d.line([sx0, yy, sx1, yy], fill=col(IVORY, sa), width=3)
    d.line([sx0, 250, sx0, 930], fill=col(IVORY, sa), width=3); d.line([sx1, 250, sx1, 930], fill=col(IVORY, sa), width=3)
    for i, (w_, h_) in enumerate([(120, 150), (96, 128), (140, 112)]):     # files and boxes on the bottom shelf
        bx = sx0 + 40 + i * 160; d.rectangle([bx, 742 - h_, bx + w_, 739], outline=col(IVORY, sa * 0.9), width=2)
    for i, (w_, h_) in enumerate([(110, 120), (150, 90)]):
        bx = sx0 + 60 + i * 220; d.rectangle([bx, 560 - h_, bx + w_, 557], outline=col(IVORY, sa * 0.5), width=2)
    wy = 1080 - (1080 - 700) * ease((t - 0.6) / 6.0)
    if t > 0.6:
        wl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(wl)
        wd.rectangle([1120, wy, 1820, 1080], fill=col(AQUA, a * 0.10))
        for k_ in range(3):
            ph = t * 1.6 + k_ * 2.1; pts = [(1120 + x, wy + 4 * math.sin(x / 90 + ph) + k_ * 9) for x in range(0, 701, 20)]
            wd.line(pts, fill=col(AQUA, a * (0.75 if k_ == 0 else 0.18)), width=3 if k_ == 0 else 2)
        o.alpha_composite(wl)
    a1, dy1 = rise(t, 1.0, 6.9); a2, dy2 = rise(t, 3.6, 6.9)
    T(d, (150, 300 + dy1), "The water came in at night.", F("serif", 96), IVORY, a * a1)
    y = 300 + 96 * 1.25
    for ln in wrap(d, "The documents were on the bottom shelf.", F("serif_i", 96), 900):
        T(d, (150, y + dy2), ln, F("serif_i", 96), AQUA, a * a2); y += 110
    a3, dy3 = rise(t, 7.6, 14.1, 0.7, 0.6)
    if a3:
        v = 1.81 * ease((t - 7.7) / 1.3)
        T(d, (150, 236 + dy3), "THE SCALE", F("mono", 22), AQUA, a * a3)
        T(d, (140, 262 + dy3), f"{v:.2f} billion", F("serif", 220), IVORY, a * a3)
        para(d, 152, 520 + dy3, "people directly exposed to a 1-in-100-year flood.", F("body", 42), IVORY, a * a3 * 0.92, 900, 54)
        T(d, (152, 660 + dy3), "WORLD BANK  ·  RENTSCHLER, SALHAB & JAFINO  ·  NATURE COMMUNICATIONS, 2022", F("mono", 19), IVORY, a * a3 * 0.55)
    finish(o, t, a)

# ---------------- the turn ----------------
def d_whatif(o, d, t, a, c):
    a1, dy = rise(t, c["t"][0], c["t"][1], 0.6, 0.5)
    T(d, (110, 360 + dy), "What if…", F("serif_i", 150), IVORY, a1)
    para(d, 118, 540 + dy, "you could see it, right where you stand?", F("body", 44), AQUA, a1 * 0.95, 700, 58)

# ---------------- the vision ----------------
STRIP = ["w-T1-3.png", "8-street-heat.png", "w-T2-2.png", "9-street-all-layers.png", "w-T2-11.png", "w-T3-4.png"]
from PIL import ImageOps as _IO
def cell(n, w, h):
    k = ("cell", n, w, h)
    if k not in _img: _img[k] = _IO.fit(Image.open(f"{IN}/src/{n}").convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.45))
    return _img[k]
def d_vision(o, d, t, a, c):
    t0 = c["t"][0]; lt = t - t0
    ground(o, min(1, lt / 0.6) if lt < 1 else 1.0)
    # contact strip drifting left, low in the frame
    x = 150 - lt * 14; sa = a * 0.78 * min(1, lt / 1.5)
    for i, n in enumerate(STRIP * 2):
        im = cell(n, 300, 220)
        if x > W: break
        if x + im.width > 0:
            fr = im.copy(); fr.putalpha(int(255 * sa)); o.alpha_composite(fr, (int(x), 780))
            d.rectangle([int(x) - 6, 774, int(x) + im.width + 5, 780 + im.height + 5], outline=col(IVORY, sa * 0.5), width=1)
            T(d, (int(x), 780 + im.height + 12), f"W-{i + 1:02d}   STREET · PREVIEW", F("mono", 16), IVORY, sa * 0.7)
        x += im.width + 28
    a1, dy1 = rise(t, t0 + 0.3, t0 + 5.9); a2, dy2 = rise(t, t0 + 6.0, t0 + 14.6); a3, dy3 = rise(t, t0 + 14.8, t0 + 23.6, 0.7, 0.8)
    T(d, (150, 170 + dy1), "WHAT COMES NEXT", F("mono", 22), AQUA, a * a1)
    T(d, (150, 214 + dy1), "Risk you can see where you stand.", F("serif", 100), IVORY, a * a1)
    T(d, (150, 340 + dy1), "Before it arrives.", F("serif_i", 100), AQUA, a * a1)
    T(d, (150, 170 + dy2), "THE MISSION", F("mono", 22), AQUA, a * a2)
    for j, ln in enumerate(["Make the invisible threats around us", "impossible to ignore,"]):
        T(d, (150, 210 + j * 106 + dy2), ln, F("serif", 92), IVORY, a * a2)
    T(d, (150, 422 + dy2), "with every citizen a sensor.", F("serif_i", 92), AQUA, a * a2)
    T(d, (150, 170 + dy3), "AND THEN", F("mono", 22), AQUA, a * a3)
    T(d, (150, 210 + dy3), "The next time the water comes at night,", F("serif", 92), IVORY, a * a3)
    T(d, (150, 316 + dy3), "no one has to guess how high.", F("serif_i", 92), AQUA, a * a3)
    finish(o, t, a)

# ---------------- process montage: cue sheet + framed artifacts ----------------
CUES = [("The brief", "Done criteria first. Every one mapped to a test."),
        ("Before, after", "The room redone until the water read as water."),
        ("Props from code", "The street is a Blender script: 9,289 triangles."),
        ("Tested end to end", "Three LEAF scenarios, three runs each, in Preview."),
        ("CLAD skills", "Followed from the skill files, step by step.")]
CW, CH, CX, CY = 1010, 740, 770, 200

def card_img(k):
    if k in _G["cards"]: return _G["cards"][k]
    im = Image.new("RGBA", (CW, CH), CARD + (255,)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], 16, outline=col(IVORY, 0.16), width=2)
    def head(title, path):
        d.text((44, 34), title, font=F("serif", 54), fill=col(IVORY, 1))
        tw = d.textlength(path, font=F("mono", 17)); d.text((CW - 44 - tw, 56), path, font=F("mono", 17), fill=col(IVORY, 0.45))
        d.line([44, 112, CW - 44, 112], fill=col(IVORY, 0.14), width=1)
    if k == 0:
        head("Done criteria", "devpost/design-brief.md"); y = 140
        for rid, txt in EX["brief"]:
            ls = wrap(d, txt, F("body", 23), CW - 190)[:2]
            if y + 30 * len(ls) > CH - 30: break
            d.text((44, y + 2), rid, font=F("mono", 20), fill=col(AQUA, 1))
            for j, ln in enumerate(ls):
                d.text((120, y), ln + ("…" if j == 1 and len(wrap(d, txt, F("body", 23), CW - 190)) > 2 else ""), font=F("body", 23), fill=col(IVORY, 0.86)); y += 30
            y += 16
    elif k == 1:
        head("Contact sheet", "evidence/visual-upgrade/"); names = ["1-tabletop", "3-room-rising-eye-level", "5-room-sample-b-flooded", "6-room-sample-b-complete"]
        cw, chh = 188, 250; x0 = 150
        for r, (pre, lab, cc) in enumerate([("b-", "BEFORE", IVORY), ("a-", "AFTER", AQUA)]):
            y = 140 + r * (chh + 46)
            d.text((44, y + chh // 2 - 12), lab, font=F("mono", 20), fill=col(cc, 0.9))
            for i, n in enumerate(names):
                th = img(pre + n + ".png", cw, chh); cx = x0 + i * (cw + 16)
                d.rectangle([cx, y, cx + cw, y + chh], fill=(8, 8, 8, 255))
                im.paste(th, (cx + (cw - th.width) // 2, y + (chh - th.height) // 2))
                d.rectangle([cx, y, cx + cw, y + chh], outline=col(cc, 0.55 if r else 0.2), width=2)
                d.text((cx, y + chh + 8), f"{pre[0].upper()}{n.split('-')[0]}", font=F("mono", 15), fill=col(IVORY, 0.5))
    elif k == 2:
        head("build_street.py", "prototype/tools/  ·  Blender"); y = 136
        for ln in EX["code"]:
            if y > CH - 34: break
            s = ln.strip(); cc, al = (AQUA, 1) if s.startswith("def ") else ((IVORY, 0.42) if s.startswith(("#", '"""')) else (IVORY, 0.85))
            d.text((44, y), ln[:84], font=F("mono", 18), fill=col(cc, al)); y += 24
    elif k == 3:
        head("LEAF  ·  final pass", "evidence/winning-pass/leaf-final/"); y = 146
        for r in EX["leaf"]:
            p = r.split(); d.text((44, y), p[0], font=F("mono", 19), fill=col(IVORY, 0.5)); d.text((120, y), p[1], font=F("mono", 19), fill=col(IVORY, 0.88))
            d.text((560, y), p[-1], font=F("mono", 19), fill=col(IVORY, 0.5)); d.text((640, y), "PASS", font=F("mono", 19), fill=col(AQUA, 1)); y += 38
        d.text((CW - 44, CH - 20), "9/9", font=F("serif", 230), fill=col(AQUA, 1), anchor="rs")
    else:
        head("Skills followed", "CLAD  ·  README"); y = 140
        for i, (s, note) in enumerate(EX["skills"]):
            d.text((44, y + 12), f"{i + 1:02d}", font=F("mono", 18), fill=col(AQUA, 0.9))
            d.text((100, y), s, font=F("serif", 40), fill=col(IVORY, 1))
            tw = d.textlength(note, font=F("body", 22)); d.text((CW - 44 - tw, y + 14), note, font=F("body", 22), fill=col(IVORY, 0.55))
            d.line([100, y + 62, CW - 44, y + 62], fill=col(IVORY, 0.10), width=1); y += 72
    _G["cards"][k] = im; return im

def d_montage2(o, d, t, a, c):
    t0, t1 = c["t"]; lt = t - t0; n = len(CUES); beat = (t1 - t0) / n
    ground(o, min(1, lt / 0.5) if lt < 1 else 1.0)
    T(d, (150, 92), "HOW WE MADE IT  ·  THE FIRST REAL STEP", F("mono", 20), IVORY, a * 0.7)
    d.line([150, 136, 1780, 136], fill=col(IVORY, a * 0.16), width=1)
    cur = min(n - 1, int(lt / beat))
    for k in range(n):
        xk = 150 + k * (1630 / n); on = k == cur
        d.line([xk, 128, xk, 144], fill=col(AQUA if on else IVORY, a * (1 if on else 0.3)), width=2)
        tc = t0 + k * beat
        T(d, (xk + 10, 146), f"CUE {k + 1:02d}  {int(tc // 60):02d}:{tc % 60:05.2f}", F("mono", 15), AQUA if on else IVORY, a * (0.95 if on else 0.35))
    pr = (lt - cur * beat) / beat; d.line([150 + cur * 1630 / n, 136, 150 + (cur + pr) * 1630 / n, 136], fill=col(AQUA, a * 0.9), width=2)
    for k in range(n):
        b0 = t0 + k * beat; b1 = b0 + beat + (0.35 if k < n - 1 else 0)
        ak, dy = rise(t, b0 - (0.0 if k == 0 else 0.35), b1, 0.55, 0.45); ak *= a
        if ak <= 0.002: continue
        sh = _G["shadow"].copy(); sh.putalpha(sh.getchannel("A").point(lambda v: int(v * ak)))
        o.alpha_composite(sh, (CX - 60, int(CY - 60 + dy)))
        ci = card_img(k)
        if ak < 1: ci = ci.copy(); ci.putalpha(int(255 * ak))
        o.alpha_composite(ci, (CX, int(CY + dy)))
        al, dl = rise(t, b0 + (0.0 if k == 0 else 0.05), b0 + beat - (0.05 if k < n - 1 else 0), 0.4, 0.3); al *= a
        if al <= 0.002: continue
        T(d, (150, 330 + dl), f"CUE {k + 1:02d}", F("mono", 20), AQUA, al)
        y = para(d, 150, 366 + dl, CUES[k][0], F("serif", 84), IVORY, al, 560, 92)
        para(d, 152, y + 24 + dl, CUES[k][1], F("body", 30), IVORY, al * 0.8, 520, 42)
    finish(o, t, a)

def d_end2(o, d, t, a, c):
    ground(o, a)
    T(d, (W // 2, 440), "Waterline", F("serif", 190), IVORY, a, anchor="mm")
    T(d, (W // 2, 580), "See the flood before it finds you.", F("serif_i", 64), AQUA, a, anchor="mm")
    T(d, (W // 2, 700), "A LENS FOR SPECS  ·  BUILT IN LENS STUDIO WITH CLAD", F("mono", 22), IVORY, a * 0.6, anchor="mm")
    finish(o, t, a)

DESIGN = {"pain": d_pain, "whatif": d_whatif, "vision": d_vision, "montage2": d_montage2, "end2": d_end2}

# ======================= v3: papercraft craft (Skills Atlas `papercraft` look) =======================
# Paper sheet ground with engraved map hatching, cream die-cut cards with torn edges, ink + water-blue type.
PAPER = (238, 231, 216); CREAM = (244, 231, 200); INKC = (58, 36, 22); WATER = (31, 106, 138); RED = (200, 64, 46); MAPLINE = (122, 96, 74)
IVORY = INKC; AQUA = WATER; CARD = CREAM

def design_init():
    rng = _np.random.default_rng(3)
    y = _np.linspace(0, 1, H)[:, None]; x = _np.linspace(-1, 1, W)[None, :]
    base = _np.array(PAPER, float)[None, None, :] * _np.ones((H, W, 1))
    fib = Image.fromarray((rng.normal(128, 40, (H // 3, W // 3))).clip(0, 255).astype(_np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    f = (_np.asarray(fib, float) - 128) / 128
    base = base + f[..., None] * 7
    yy = _np.linspace(-1, 1, H)[:, None]
    vig = _np.clip(1 - 0.30 * ((x * 0.9) ** 2 + yy ** 2) ** 1.4, 0.55, 1)
    base = base * vig[..., None] + (1 - vig[..., None]) * _np.array([58, 34, 16]) * 0.6
    g = Image.fromarray(base.clip(0, 255).astype(_np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(g)
    # engraved hatching: map contour lines of a flood plain, faint ink
    for k in range(0, 46):
        y0 = 40 + k * 24; amp = 18 + 10 * math.sin(k * 0.7)
        pts = [(xx, y0 + amp * math.sin(xx / 260 + k * 0.45) + 9 * math.sin(xx / 71 + k)) for xx in range(-20, W + 21, 12)]
        d.line(pts, fill=MAPLINE + (26 if k % 5 else 46,), width=1)
    _G["ground"] = g
    _G["grain"] = []
    for i in range(6):
        n = rng.normal(0, 1, (H // 2, W // 2)); a = _np.clip(_np.abs(n) * 9, 0, 24).astype(_np.uint8)
        c = _np.where(n > 0, 255, 60).astype(_np.uint8)
        _G["grain"].append(Image.merge("RGBA", [Image.fromarray(c)] * 3 + [Image.fromarray(a)]).resize((W, H), Image.BILINEAR))
    _G["cards"] = {}; _G["torn"] = {}; _G["fam"] = {}

def torn_mask(w, h, seed):
    k = (w, h, seed)
    if k in _G["torn"]: return _G["torn"][k]
    r = _np.random.default_rng(seed); pts = []
    j = lambda s: float(r.normal(0, s))
    for xx in range(0, w + 1, 9): pts.append((xx, 6 + abs(j(2.6))))
    for yy in range(0, h + 1, 9): pts.append((w - 5 - abs(j(1.4)), yy))
    for xx in range(w, -1, -9): pts.append((xx, h - 6 - abs(j(3.2))))
    for yy in range(h, -1, -9): pts.append((5 + abs(j(1.4)), yy))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    _G["torn"][k] = m; return m

def paper_card(w, h, seed=1, fill=CREAM):
    im = Image.new("RGBA", (w, h), fill + (255,))
    fib = Image.fromarray((_np.random.default_rng(seed).normal(128, 30, (h // 3 + 1, w // 3 + 1))).clip(0, 255).astype(_np.uint8)).resize((w, h), Image.BICUBIC)
    tex = Image.new("RGBA", (w, h), (90, 60, 30, 0)); tex.putalpha(fib.point(lambda v: max(0, (v - 128)) // 4))
    im.alpha_composite(tex); im.putalpha(torn_mask(w, h, seed)); return im

def place_card(o, im, x, y, a, reveal):
    """die-cut reveal: the card hinges up from its bottom edge, with a soft contact shadow."""
    s = max(0.02, ease(reveal)); w, h = im.size; hh = max(2, int(h * s))
    c = im.resize((w, hh), Image.BILINEAR) if hh != h else im
    yy = int(y + h - hh)
    sh = Image.new("RGBA", (w + 80, hh + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([40, 52, w + 40, hh + 46], fill=(58, 30, 10, int(110 * a)))
    o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (int(x) - 40, yy - 40))
    if a < 1:
        c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
    o.alpha_composite(c, (int(x), yy))

def card_img(k):
    if k in _G["cards"]: return _G["cards"][k]
    im = paper_card(CW, CH, seed=11 + k); d = ImageDraw.Draw(im)
    def head(title, path):
        d.text((48, 36), title, font=F("serif", 50), fill=col(INKC, 1))
        tw = d.textlength(path, font=F("mono", 16)); d.text((CW - 48 - tw, 56), path, font=F("mono", 16), fill=col(INKC, 0.5))
        for q in range(3): d.line([48, 112 + q * 4, CW - 48, 112 + q * 4], fill=col(MAPLINE, 0.35 - q * 0.1), width=1)
    if k == 0:
        head("Done criteria", "devpost/design-brief.md"); y = 140
        for rid, txt in EX["brief"]:
            ls = wrap(d, txt, F("body", 23), CW - 200)
            sh_ = ls[:2]
            if y + 30 * len(sh_) > CH - 30: break
            d.text((48, y + 2), rid, font=F("mono", 20), fill=col(RED, 1))
            for j, ln in enumerate(sh_):
                d.text((124, y), ln + ("…" if j == 1 and len(ls) > 2 else ""), font=F("body", 23), fill=col(INKC, 0.88)); y += 30
            y += 16
    elif k == 1:
        head("Contact sheet", "evidence/visual-upgrade/"); names = ["1-tabletop", "3-room-rising-eye-level", "5-room-sample-b-flooded", "6-room-sample-b-complete"]
        cw, chh = 184, 246; x0 = 152
        for r, (pre, lab, cc) in enumerate([("b-", "BEFORE", INKC), ("a-", "AFTER", WATER)]):
            y = 140 + r * (chh + 46)
            d.text((48, y + chh // 2 - 12), lab, font=F("mono", 20), fill=col(cc, 0.95))
            for i, n in enumerate(names):
                th = cell(pre + n + ".png", cw - 12, chh - 12); cx = x0 + i * (cw + 18)
                d.rectangle([cx, y, cx + cw, y + chh], fill=(252, 248, 238, 255), outline=col(MAPLINE, 0.5))
                im.paste(th, (cx + 6, y + 6))
                d.text((cx, y + chh + 8), f"{pre[0].upper()}{n.split('-')[0]}", font=F("mono", 15), fill=col(INKC, 0.55))
    elif k == 2:
        head("build_street.py", "prototype/tools/  ·  Blender"); y = 136
        for ln in EX["code"]:
            if y > CH - 34: break
            s = ln.strip(); cc, al = (WATER, 1) if s.startswith("def ") else ((INKC, 0.45) if s.startswith(("#", '"""')) else (INKC, 0.88))
            d.text((48, y), ln[:80], font=F("mono", 18), fill=col(cc, al)); y += 24
    elif k == 3:
        head("LEAF  ·  final pass", "evidence/winning-pass/leaf-final/"); y = 146
        for r_ in EX["leaf"]:
            p = r_.split(); d.text((48, y), p[0], font=F("mono", 19), fill=col(INKC, 0.55)); d.text((124, y), p[1], font=F("mono", 19), fill=col(INKC, 0.9))
            d.text((560, y), p[-1], font=F("mono", 19), fill=col(INKC, 0.55)); d.text((640, y), "PASS", font=F("mono", 19), fill=col(WATER, 1)); y += 38
        d.text((CW - 48, CH - 24), "9/9", font=F("serif", 220), fill=col(RED, 0.92), anchor="rs")
    else:
        head("Skills followed", "CLAD  ·  README"); y = 140
        for i, (s, note) in enumerate(EX["skills"]):
            d.text((48, y + 12), f"{i + 1:02d}", font=F("mono", 18), fill=col(RED, 0.9))
            d.text((104, y), s, font=F("serif", 36), fill=col(INKC, 1))
            tw = d.textlength(note, font=F("body", 22)); d.text((CW - 48 - tw, y + 14), note, font=F("body", 22), fill=col(INKC, 0.6))
            d.line([104, y + 62, CW - 48, y + 62], fill=col(MAPLINE, 0.25), width=1); y += 72
    _G["cards"][k] = im; return im

def d_montage2(o, d, t, a, c):
    t0, t1 = c["t"]; lt = t - t0; n = len(CUES); beat = (t1 - t0) / n
    ground(o, min(1, lt / 0.5) if lt < 1 else 1.0)
    T(d, (150, 92), "HOW WE MADE IT  ·  THE FIRST REAL STEP", F("mono", 20), INKC, a * 0.75)
    d.line([150, 136, 1780, 136], fill=col(MAPLINE, a * 0.5), width=1)
    cur = min(n - 1, int(lt / beat))
    for k in range(n):
        xk = 150 + k * (1630 / n); on = k == cur
        d.line([xk, 128, xk, 144], fill=col(RED if on else MAPLINE, a * (1 if on else 0.5)), width=2)
        tc = t0 + k * beat
        T(d, (xk + 10, 146), f"CUE {k + 1:02d}  {int(tc // 60):02d}:{tc % 60:05.2f}", F("mono", 15), RED if on else INKC, a * (0.95 if on else 0.4))
    pr = (lt - cur * beat) / beat; d.line([150 + cur * 1630 / n, 136, 150 + (cur + pr) * 1630 / n, 136], fill=col(RED, a * 0.9), width=2)
    for k in range(n):
        b0 = t0 + k * beat; b1 = b0 + beat + (0.3 if k < n - 1 else 0)
        if not (b0 - 0.01 <= t <= b1): continue
        ak = fade(t, b0, b1, 0.01, 0.3) * a; rv = (t - b0) / 0.6
        place_card(o, card_img(k), CX + (k % 2) * 6, CY + (k % 3) * 4, ak, rv)
        al, dl = rise(t, b0 + (0.0 if k == 0 else 0.05), b0 + beat - (0.05 if k < n - 1 else 0), 0.4, 0.3); al *= a
        if al <= 0.002: continue
        T(d, (150, 330 + dl), f"CUE {k + 1:02d}", F("mono", 20), RED, al)
        y = para(d, 150, 366 + dl, CUES[k][0], F("serif", 80), INKC, al, 560, 88)
        para(d, 152, y + 24 + dl, CUES[k][1], F("body", 30), INKC, al * 0.82, 520, 42)
    finish(o, t, a)

FAM = [("f1.png", 0.0, 3.6), ("f2.png", 3.2, 8.0), ("f3.png", 7.6, 15.0)]
def fam(n, z, cx, cy):
    base = _G["fam"].get(n)
    if base is None:
        base = _IO.fit(Image.open(f"{IN}/src/{n}").convert("RGB"), (W, H), Image.LANCZOS); _G["fam"][n] = base
    w2, h2 = W / z, H / z; x0 = (W - w2) * cx; y0 = (H - h2) * cy
    return base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w2, y0 + h2)).convert("RGBA")

def d_pain(o, d, t, a, c):
    for i, (n, s, e) in enumerate(FAM):
        if not (s <= t <= e): continue
        al = fade(t, s, e, 0.6 if i else 0.9, 0.6) * a
        u = (t - s) / (e - s); z = 1.02 + 0.07 * u
        im = fam(n, z, [0.35, 0.55, 0.5][i], [0.45, 0.6, 0.4][i])
        if al < 1: im.putalpha(int(255 * al))
        o.alpha_composite(im)
    # warm vignette over the photographs
    if "pv" not in _G:
        yy = _np.linspace(-1, 1, H)[:, None]; xx = _np.linspace(-1, 1, W)[None, :]
        v = _np.clip(((xx * 0.8) ** 2 + yy ** 2) ** 1.3 * 150, 0, 200).astype(_np.uint8)
        pv = Image.new("RGBA", (W, H), (20, 10, 4, 255)); pv.putalpha(Image.fromarray(v)); _G["pv"] = pv
    pv = _G["pv"]
    if a < 1: pv = pv.copy(); pv.putalpha(pv.getchannel("A").point(lambda v: int(v * a)))
    o.alpha_composite(pv)
    # the stat, on a torn paper slip that hinges up over the family on the stairs
    if 8.0 <= t <= 14.2:
        ak = fade(t, 8.0, 14.2, 0.01, 0.5) * a
        if "slip" not in _G:
            s = paper_card(860, 380, seed=5); sd = ImageDraw.Draw(s)
            sd.text((52, 44), "THE SCALE", font=F("mono", 20), fill=col(RED, 1))
            sd.text((46, 70), "1.81 billion", font=F("serif", 140), fill=col(INKC, 1))
            sd.text((54, 232), "people directly exposed to a 1-in-100-year flood.", font=F("body", 30), fill=col(INKC, 0.9))
            for q in range(2): sd.line([54, 290 + q * 4, 806, 290 + q * 4], fill=col(MAPLINE, 0.35), width=1)
            sd.text((54, 308), "WORLD BANK · RENTSCHLER, SALHAB & JAFINO · NATURE COMMS, 2022", font=F("mono", 15), fill=col(INKC, 0.6))
            _G["slip"] = s
        place_card(o, _G["slip"], 110, 620, ak, (t - 8.0) / 0.6)
    finish(o, t, a * 0.8)

def d_whatif(o, d, t, a, c):
    t0, t1 = c["t"]; ak = fade(t, t0, t1, 0.01, 0.5)
    if "wslip" not in _G:
        s = paper_card(720, 300, seed=9); sd = ImageDraw.Draw(s)
        sd.text((50, 34), "What if…", font=F("serif_i", 120), fill=col(INKC, 1))
        for ln_i, ln in enumerate(wrap(sd, "you could see it, right where you stand?", F("body", 36), 620)):
            sd.text((54, 186 + ln_i * 46), ln, font=F("body", 36), fill=col(WATER, 1))
        _G["wslip"] = s
    place_card(o, _G["wslip"], 110, 360, ak, (t - t0) / 0.6)

def d_vision(o, d, t, a, c):
    t0 = c["t"][0]; lt = t - t0
    ground(o, min(1, lt / 0.6) if lt < 1 else 1.0)
    x = 150 - lt * 14; sa = a * min(1, lt / 1.2)
    for i, n in enumerate(STRIP * 2):
        im = cell(n, 300, 220)
        if x > W: break
        if x + 330 > 0:
            ph = Image.new("RGBA", (324, 270), (252, 248, 238, 255)); ph.paste(im, (12, 12))
            ImageDraw.Draw(ph).text((14, 240), f"W-{i + 1:02d}  STREET · PREVIEW", font=F("mono", 14), fill=col(INKC, 0.7))
            ph = ph.rotate([-1.6, 1.1, -0.6, 1.8, -1.2, 0.7][i % 6], resample=Image.BICUBIC, expand=True)
            place_card(o, ph, x, 770 + (i % 2) * 14, sa, 1)
        x += 352
    a1, dy1 = rise(t, t0 + 0.3, t0 + 5.9); a2, dy2 = rise(t, t0 + 6.0, t0 + 14.6); a3, dy3 = rise(t, t0 + 14.8, t0 + 23.6, 0.7, 0.8)
    T(d, (150, 170 + dy1), "WHAT COMES NEXT", F("mono", 22), RED, a * a1)
    T(d, (150, 214 + dy1), "Risk you can see where you stand.", F("serif", 92), INKC, a * a1)
    T(d, (150, 334 + dy1), "Before it arrives.", F("serif_i", 92), WATER, a * a1)
    T(d, (150, 170 + dy2), "THE MISSION", F("mono", 22), RED, a * a2)
    for j, ln in enumerate(["Make the invisible threats around us", "impossible to ignore,"]):
        T(d, (150, 210 + j * 104 + dy2), ln, F("serif", 86), INKC, a * a2)
    T(d, (150, 418 + dy2), "with every citizen a sensor.", F("serif_i", 86), WATER, a * a2)
    T(d, (150, 170 + dy3), "AND THEN", F("mono", 22), RED, a * a3)
    T(d, (150, 210 + dy3), "The next time the water comes at night,", F("serif", 86), INKC, a * a3)
    T(d, (150, 314 + dy3), "no one has to guess how high.", F("serif_i", 86), WATER, a * a3)
    finish(o, t, a)

def d_end2(o, d, t, a, c):
    ground(o, a)
    if "eslip" not in _G:
        s = paper_card(1100, 460, seed=21); sd = ImageDraw.Draw(s)
        sd.text((550, 150), "Waterline", font=F("serif", 170), fill=col(INKC, 1), anchor="mm")
        sd.line([300, 262, 800, 262], fill=col(WATER, 1), width=4)
        sd.text((550, 320), "See the flood before it finds you.", font=F("serif_i", 56), fill=col(WATER, 1), anchor="mm")
        sd.text((550, 400), "A LENS FOR SPECS  ·  BUILT IN LENS STUDIO WITH CLAD", font=F("mono", 20), fill=col(INKC, 0.6), anchor="mm")
        _G["eslip"] = s
    place_card(o, _G["eslip"], 410, 300, a, (t - c["t"][0]) / 0.7)
    finish(o, t, a)

DESIGN = {"pain": d_pain, "whatif": d_whatif, "vision": d_vision, "montage2": d_montage2, "end2": d_end2}
