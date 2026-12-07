#!/usr/bin/env python3
"""Waterline demo film compositor (ffmpeg base track + PIL overlay frames).
Run on a burst VM:  python3 render.py IN OUT [--preview]
IN holds src/ (clips + stills), fonts/, mix.wav, plan.json. Writes OUT/final.mp4."""
import json, os, subprocess, sys, math
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

IN, OUT = sys.argv[1], sys.argv[2]
PREVIEW = "--preview" in sys.argv
P = json.load(open(f"{IN}/plan.json"))
FPS, W, H = 30, 1920, 1080
DUR = P["dur"]; NF = int(round(DUR * FPS))
os.makedirs(f"{OUT}/base", exist_ok=True); os.makedirs(f"{OUT}/ov", exist_ok=True)

BG = (7, 18, 25); CYAN = (95, 227, 255); AMBER = (255, 179, 71); GREEN = (140, 245, 168); WHITE = (242, 247, 249)
PX, PY, PH, PWMAX = 1440, 40, 1000, 880     # panel centre x, top, height, max width


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(" ".join(cmd)); print(r.stderr[-2000:]); sys.exit(1)


def probe_wh(path):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path]).decode().split(",")
    return int(o[0]), int(o[1])


def panel_rect(src, crop_top):
    w, h = probe_wh(f"{IN}/src/{src}"); h -= crop_top
    ph = PH; pw = round(w * ph / h)
    if pw > PWMAX: pw = PWMAX; ph = round(h * pw / w)
    pw -= pw % 2; ph -= ph % 2
    return PX - pw // 2, PY + (PH - ph) // 2, pw, ph


# ---------- 1. base track, one mp4 per shot ----------
def base(i, s):
    d = s["t1"] - s["t0"]; out = f"{OUT}/base/{i:02d}.mp4"
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "-an"]
    if s["kind"] == "none":
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x071219:s={W}x{H}:r=30:d={d}"] + enc + ["-t", str(d), out]); return
    ct = s.get("crop_top", 0); x, y, pw, ph = panel_rect(s["src"], ct)
    if s["kind"] == "still":
        inp = ["-loop", "1", "-framerate", "30", "-t", str(d), "-i", f"{IN}/src/{s['src']}"]; pre = "fps=30"
    else:
        use = s.get("use", d); inp = ["-ss", str(s["in"]), "-t", str(use), "-i", f"{IN}/src/{s['src']}"]
        pre = f"fps=30,tpad=stop_mode=clone:stop_duration={max(0, d - use) + 0.2}"
    push = s.get("push", 0)   # slow 1.00 -> 1+push zoom on held frames
    fg = f"scale={pw}:{ph}"
    if push: fg = f"scale={pw*2}:{ph*2},zoompan=z='1+{push}*on/{int(d*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={pw}x{ph}:fps=30"
    f = (f"[0:v]{pre},crop=iw:ih-{ct}:0:{ct},format=yuv420p,split[a][b];"
         f"[a]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,boxblur=14:2,eq=brightness=-0.22:saturation=1.15,scale={W}:{H}[bg];"
         f"[b]{fg}[fg];[bg][fg]overlay={x}:{y},trim=duration={d},setpts=PTS-STARTPTS[v]")
    run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", f, "-map", "[v]"] + enc + ["-t", str(d), out])


# ---------- 2. overlay frames ----------
FD = f"{IN}/fonts"
_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc:
        path = {"num": "BebasNeue.ttf", "mono": "JBMono.ttf", "sans": "AtkinsonHyperlegible-Bold.ttf", "serif": "InstrumentSerif-Regular.ttf",
                "serif_i": "InstrumentSerif-Italic.ttf", "body": "AtkinsonHyperlegible-Regular.ttf"}[name]
        ft = ImageFont.truetype(f"{FD}/{path}", size)
        if name == "mono":
            try: ft.set_variation_by_name("Medium")
            except Exception: pass
        _fc[k] = ft
    return _fc[k]

ease = lambda u: 1 - (1 - max(0, min(1, u))) ** 3
def fade(t, a, b, fi=0.2, fo=0.2):
    if t < a or t > b: return 0.0
    return max(0, min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1))

def col(c, a): return c + (int(255 * a),)

def tag(d, x, y, text, c, a, outline=True):
    f = F("mono", 24); tw = d.textlength(text, font=f)
    if outline: d.rounded_rectangle([x, y, x + tw + 24, y + 40], 8, outline=col(c, a * 0.9), width=2)
    d.text((x + 12, y + 6), text, font=f, fill=col(c, a))

def label(d, x, y, text, c, a, size=28):
    d.text((x, y), text, font=F("mono", size), fill=col(c, a))

def bignum(d, x, y, num, unit, c, a, size=300, dy=0):
    f = F("num", size); fu = F("num", int(size * 0.4))
    d.text((x, y + dy), num, font=f, fill=col(c, a))
    w = d.textlength(num, font=f)
    if unit: d.text((x + w + 14, y + dy + size * 0.52), unit, font=fu, fill=col(c, a))

def card_num(d, t, c0, c1, x, y, val, unit, c, tags, count=True, size=300, slam=False):
    a = fade(t, c0, c1)
    if not a: return
    u = (t - c0) / 0.7
    v = round(val * ease(u)) if count else val
    dy = (1 - ease((t - c0) / 0.2)) * (-40 if slam else 30)
    bignum(d, x, y, str(v) if isinstance(val, int) else val, unit, c, a, size, dy)
    ty = y + size + 10
    for txt, tc in tags:
        tag(d, x + 6, ty, txt, tc, a); ty += 54

LEFT_GRAD = None
def left_grad():
    g = Image.new("L", (W, 1), 0)
    for x in range(W): g.putpixel((x, 0), int(170 * max(0, 1 - x / 1150) ** 1.3))
    return g.resize((W, H))

def ruler(d, t, a, level, x=880, y0=180, y1=960):
    if not a: return
    scale = lambda cm: y1 - (y1 - y0) * cm / 120
    d.line([x, y0, x, y1], fill=col(WHITE, a * 0.6), width=3)
    for cm in range(0, 121, 10):
        d.line([x - (16 if cm % 20 == 0 else 8), scale(cm), x, scale(cm)], fill=col(WHITE, a * 0.6), width=2)
    for cm in (42, 80, 116):
        yy = scale(cm); d.line([x - 40, yy, x + 10, yy], fill=col(WHITE, a), width=3)
        d.text((x - 150, yy - 16), f"{cm} cm", font=F("mono", 24), fill=col(WHITE, a))
    ly = scale(level); c = AMBER if level > 42 else CYAN
    d.rectangle([x + 6, ly, x + 26, y1], fill=col(c, a * 0.55))
    d.line([x - 40, ly, x + 40, ly], fill=col(c, a), width=5)
    d.text((x + 34, ly - 40), f"{round(level)}", font=F("num", 56), fill=col(c, a))
    d.text((x - 150, y1 + 14), "SHELF ROWS", font=F("mono", 20), fill=col(WHITE, a * 0.7))

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        tst = (cur + " " + w_).strip()
        if d.textlength(tst, font=font) > maxw and cur: lines.append(cur); cur = w_
        else: cur = tst
    return lines + [cur]

_img = {}
def img(name, w, h):
    k = (name, w, h)
    if k not in _img:
        im = Image.open(f"{IN}/src/{name}").convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); _img[k] = im
    return _img[k]

CODE = open(f"{IN}/code.txt").read().splitlines()
exec(open(f"{IN}/design.py").read())

def montage(o, d, t, m0):
    lt = t - m0; a_all = min(1, lt / 0.4) * min(1, (P["montage"][1] - t) / 0.4)
    d.text((100, 64), "BUILT WITH CLAD  ·  LENS STUDIO MCP  ·  BLENDER  ·  LEAF", font=F("mono", 30), fill=col(CYAN, a_all))
    tiles = [(100, "BEFORE → AFTER"), (530, "BLENDER BUILD SCRIPT"), (960, "LEAF · 3 SCENARIOS × 3 RUNS"), (1390, "CLAD SKILLS FOLLOWED")]
    starts = [0, 3.5, 7.0, 10.5]; TW, TH, TY = 410, 780, 160
    for k, (x, cap) in enumerate(tiles):
        on = lt >= starts[k]; lit = (k == max(i for i, s in enumerate(starts) if lt >= s))
        if not on: continue
        ta = a_all * min(1, (lt - starts[k]) / 0.3) * (1.0 if lit else 0.45)
        tile = Image.new("RGBA", (TW, TH), (13, 28, 38, 255)); td = ImageDraw.Draw(tile)
        lk = lt - starts[k]
        if k == 0:
            b = img("before-5.png", TW - 20, TH - 20); af = img("after-5.png", TW - 20, TH - 20)
            ca = Image.new("RGBA", (TW, TH), (13, 28, 38, 255)); ca.paste(b, ((TW - b.width) // 2, (TH - b.height) // 2))
            cb = Image.new("RGBA", (TW, TH), (13, 28, 38, 255)); cb.paste(af, ((TW - af.width) // 2, (TH - af.height) // 2))
            wipe = ease((lk - 0.8) / 1.6); cw = int(TW * wipe)
            tile = ca
            if cw > 0: tile.paste(cb.crop((0, 0, cw, TH)), (0, 0))
            td = ImageDraw.Draw(tile)
            if 0 < wipe < 1: td.line([cw, 0, cw, TH], fill=CYAN + (255,), width=4)
            td.text((14, 14), "BEFORE" if wipe < 0.5 else "AFTER", font=F("mono", 24), fill=WHITE + (255,))
        elif k == 1:
            scroll = int(lk * 30); f = F("mono", 15)
            for j, line in enumerate(CODE):
                yy = 16 + j * 22 - scroll
                if -22 < yy < TH: td.text((14, yy), line[:46], font=f, fill=(180, 220, 235, 255))
        elif k == 2:
            rows = P["leaf_rows"]; f = F("mono", 18)
            n = min(len(rows), int(lk / 0.25) + 1)
            for j in range(n):
                td.text((16, 24 + j * 40), rows[j], font=f, fill=(200, 230, 240, 255))
                td.text((TW - 110, 24 + j * 40), "PASS", font=f, fill=GREEN + (255,))
            if n == len(rows):
                td.text((30, 420), "9/9", font=F("num", 260), fill=GREEN + (255,))
                td.text((36, 690), "LEAF RUNS PASSED", font=F("mono", 26), fill=GREEN + (255,))
        else:
            f = F("mono", 22)
            for j, s in enumerate(P["skills"]):
                if lk < j * 0.25: break
                yy = 24 + j * 62; tw_ = td.textlength(s, font=f)
                td.rounded_rectangle([16, yy, 16 + tw_ + 28, yy + 46], 10, outline=CYAN + (255,), width=2, fill=(18, 52, 66, 255))
                td.text((30, yy + 9), s, font=f, fill=WHITE + (255,))
        tile.putalpha(int(255 * ta))
        o.alpha_composite(tile, (x, TY))
        d.text((x, TY + TH + 16), cap, font=F("mono", 22), fill=col(WHITE, ta))

def frame(fi):
    t = fi / FPS
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    shot = next((s for s in P["shots"] if s["t0"] <= t < s["t1"]), P["shots"][-1])
    if shot["kind"] != "none":
        g = Image.new("RGBA", (W, H), BG + (0,)); g.putalpha(LEFT_GRAD); o.alpha_composite(g)
        x, y, pw, ph = shot["_rect"]
        d.rounded_rectangle([x - 2, y - 2, x + pw + 1, y + ph + 1], 6, outline=col(CYAN, 0.35), width=2)
        d.text((100, 1010), shot.get("slug", "LENS STUDIO PREVIEW · SPECS 27 · EVENING ROOM"), font=F("mono", 22), fill=col(WHITE, 0.7))
    for c in P["cards"]:
        k = c["type"]; c0, c1 = c["t"]
        if not (c0 <= t <= c1): continue
        a = fade(t, c0, c1, c.get("fi", 0.2), c.get("fo", 0.2)); x, y = c.get("xy", (110, 200))
        if k == "num":
            card_num(d, t, c0, c1, x, y, c["val"], c.get("unit"), tuple(c["color"]), [(tx, tuple(tc)) for tx, tc in c.get("tags", [])],
                     c.get("count", True), c.get("size", 300), c.get("slam", False))
        elif k == "text":
            fn = c.get("font", "sans"); fn = "serif" if fn == "sans" and c.get("size", 64) >= 60 else fn
            f = F(fn, int(c.get("size", 64) * (1.12 if fn == "serif" else 1))); yy = y + (1 - ease((t - c0) / 0.2)) * 20
            for j, (line, lc) in enumerate(c["lines"]):
                for wl in wrap(d, line, f, c.get("maxw", 760)):
                    d.text((x, yy), wl, font=f, fill=col(tuple(lc), a)); yy += c.get("size", 64) * 1.2
                yy += c.get("gap", 6)
        elif k == "ruler":
            lv = c["from"] + (c["to"] - c["from"]) * ease((t - c["rise"][0]) / (c["rise"][1] - c["rise"][0]))
            ruler(d, t, a, lv)
        elif k == "bars":
            u1 = ease((t - c0 - 0.2) / 0.6); u2 = ease((t - c0 - 1.0) / 1.2); bx, by, bw = x, y, 700
            d.text((bx, by), "BOTTOM SHELF ROW", font=F("mono", 26), fill=col(WHITE, a))
            d.rectangle([bx, by + 44, bx + bw * 42 / 60 * u1, by + 104], fill=col(WHITE, a * 0.9))
            d.text((bx + bw * 42 / 60 * u1 + 16, by + 34), "42 cm", font=F("num", 80), fill=col(WHITE, a))
            d.text((bx, by + 160), "SAMPLE B · WATER", font=F("mono", 26), fill=col(AMBER, a))
            d.rectangle([bx, by + 204, bx + bw * 55 / 60 * u2, by + 264], fill=col(AMBER, a * 0.9))
            d.text((bx + bw * 55 / 60 * u2 + 16, by + 194), "55 cm", font=F("num", 80), fill=col(AMBER, a))
            if u2 > 0.98:
                gx = bx + bw * 42 / 60; d.line([gx, by + 30, gx, by + 280], fill=col(WHITE, a), width=2)
                d.text((bx, by + 300), "+13 cm OVER THE ROW", font=F("mono", 28), fill=col(AMBER, a))
        elif k == "montage":
            montage(o, d, t, c0)
        elif k == "glyph":   # shelf glyph with the water line and a tick on the top row
            gx, gy, gw, gh = x, y, 260, 330
            for r, cm in enumerate((0, 42, 80, 116)):
                yy = gy + gh - gh * cm / 150; d.line([gx, yy, gx + gw, yy], fill=col(WHITE, a), width=4)
            d.line([gx, gy + gh - gh * 150 / 150, gx, gy + gh], fill=col(WHITE, a), width=4)
            d.line([gx + gw, gy, gx + gw, gy + gh], fill=col(WHITE, a), width=4)
            wy = gy + gh - gh * 55 / 150; d.rectangle([gx - 20, wy, gx + gw + 20, gy + gh], fill=col(CYAN, a * 0.3))
            d.line([gx - 20, wy, gx + gw + 20, wy], fill=col(CYAN, a), width=4)
            ty = gy + gh - gh * 133 / 150; d.line([gx + gw + 30, ty, gx + gw + 46, ty + 16, gx + gw + 76, ty - 16], fill=col(GREEN, a), width=6)
        elif k in ("pain", "whatif", "vision", "montage2", "end2"):
            DESIGN[k](o, d, t, a, c)
        elif k == "end":
            d.text((W // 2, 430), "Waterline", font=F("sans", 150), fill=col(WHITE, a), anchor="mm")
            d.text((W // 2, 560), "See the flood before it finds you.", font=F("sans", 52), fill=col(CYAN, a), anchor="mm")
            d.text((W // 2, 680), "A LENS FOR SPECS  ·  BUILT IN LENS STUDIO WITH CLAD", font=F("mono", 26), fill=col(WHITE, a * 0.75), anchor="mm")
    o.save(f"{OUT}/ov/{fi:05d}.png", compress_level=1)

def init():
    global LEFT_GRAD; LEFT_GRAD = left_grad(); design_init()

if __name__ == "__main__":
    for s in P["shots"]:
        if s["kind"] != "none": s["_rect"] = panel_rect(s["src"], s.get("crop_top", 0))
    with Pool(os.cpu_count()) as pool:
        r1 = pool.starmap_async(base, list(enumerate(P["shots"])))
        r1.get(); print("base done", flush=True)
    with Pool(os.cpu_count(), initializer=init) as pool:
        pool.map(frame, range(NF), chunksize=20)
    print("overlay done", flush=True)
    open(f"{OUT}/base/list.txt", "w").write("".join(f"file '{i:02d}.mp4'\n" for i in range(len(P["shots"]))))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/base/list.txt", "-c", "copy", f"{OUT}/base.mp4"])
    vf = "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p"
    if PREVIEW: vf += ",scale=1280:720"
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/base.mp4", "-framerate", "30", "-i", f"{OUT}/ov/%05d.png", "-i", f"{IN}/mix.wav",
         "-filter_complex", vf + "[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "slow", "-crf", "18" if not PREVIEW else "26",
         "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", f"{OUT}/final.mp4"])
    # contact sheet: one frame every 4 s
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/final.mp4", "-vf", "fps=1/4,scale=384:-1,tile=6x7", "-frames:v", "1", f"{OUT}/contact.png"])
    print("done", flush=True)
