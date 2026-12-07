#!/usr/bin/env python3
"""Render the "Where the Water Reaches" demo film from edl.json + narration/lines.json.

Standard library only (runs on a burst VM or the Mac). One ffmpeg pass:
  trim + fit each raw segment -> concat -> captions, title, tags -> end card
  narration placed by film_start_s -> Lens audio (and optional music) ducked under it -> loudnorm.

  python3 render.py --recording DIR --narration DIR --fonts DIR --out DIR [--music FILE] [--placeholder] [--preview]

--placeholder  stand in a labeled slate for every shot whose in/out is TBD or whose file is missing
               (checks timing, captions and mix before any footage exists).
--preview      960x540, ultrafast: a quick check, not the delivery.
Outputs in --out: film.mp4, narration_mix.wav (voice only), captions.srt, filter.txt.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def ffmpeg_major():
    out = subprocess.check_output(["ffmpeg", "-version"]).decode()
    m = re.search(r"ffmpeg version n?(\d+)", out)
    return int(m.group(1)) if m else 6


def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return bool(out.strip())


def esc_path(p):
    # drawtext option value inside single quotes: escape backslash, quote and colon
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def srt_time(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edl", default=os.path.join(HERE, "edl.json"))
    ap.add_argument("--recording", required=True)
    ap.add_argument("--narration", required=True)
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--music")
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--no-tags", action="store_true", help="drop the corner label overlays")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    for need in ("drawtext", "sidechaincompress", "loudnorm"):
        if not re.search(r"\s%s\s" % need, filters):
            sys.exit("this ffmpeg has no %s filter (drawtext needs --enable-libfreetype); use the burst VM "
                     "or a full build, e.g. brew install ffmpeg-full" % need)
    edl = json.load(open(a.edl))
    lines = json.load(open(os.path.join(a.narration, "lines.json")))["lines"]
    W, H, FPS, AR = (edl["canvas"][k] for k in ("width", "height", "fps", "audio_rate"))
    os.makedirs(a.out, exist_ok=True)
    txtdir = os.path.join(a.out, "text")
    os.makedirs(txtdir, exist_ok=True)
    reg = esc_path(os.path.join(a.fonts, "AtkinsonHyperlegible-Regular.ttf"))
    bold = esc_path(os.path.join(a.fonts, "AtkinsonHyperlegible-Bold.ttf"))

    def textfile(name, s):
        p = os.path.join(txtdir, name + ".txt")
        with open(p, "w") as f:
            f.write(s)
        return esc_path(p)

    inputs, chains, warn = [], [], []
    t = 0.0
    starts = []
    for i, s in enumerate(edl["shots"]):
        dur = float(s["film_s"])
        src = os.path.join(a.recording, s["src"])
        tbd = s["in"] == "TBD" or s["out"] == "TBD" or not os.path.exists(src)
        starts.append(t)
        vi = inputs.count("-i")
        if tbd:
            if not a.placeholder:
                sys.exit("shot %s: in/out TBD or %s missing (use --placeholder to test)" % (s["shot"], src))
            inputs += ["-f", "lavfi", "-t", str(dur), "-i", "color=c=0x1d3442:s=%dx%d:r=%d" % (W, H, FPS)]
            inputs += ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=%d:cl=stereo" % AR]
            label = textfile("slate_" + s["shot"], "%s  ·  %s  ·  %gs\n%s" % (s["shot"], s["src"], dur, s["what"][:70]))
            v = ("[%d:v]drawtext=fontfile='%s':textfile='%s':fontsize=34:fontcolor=white@0.8:line_spacing=12:"
                 "x=(w-tw)/2:y=h*0.3,setsar=1,format=yuv420p[v%d]" % (vi, reg, label, i))
            au = "[%d:a]anull[a%d]" % (vi + 1, i)
        else:
            tin, tout = float(s["in"]), float(s["out"])
            span = tout - tin
            speed = span / dur
            if abs(speed - 1) > 0.02:
                warn.append("%s retimed x%.2f (%.2fs -> %gs)%s" % (s["shot"], speed, span, dur,
                            "  DISCLOSE speed-up" if speed > 1.02 else ""))
            if not 0.5 <= speed <= 2.0:
                sys.exit("shot %s: speed x%.2f out of range; fix in/out" % (s["shot"], speed))
            inputs += ["-ss", "%.3f" % tin, "-t", "%.3f" % span, "-i", src]
            # fit inside the canvas over a blurred fill of the same frame (portrait or odd window sizes)
            v = ("[%d:v]fps=%d,setpts=(PTS-STARTPTS)/%.5f,split[f%d][b%d];"
                 "[b%d]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=30:2,eq=brightness=-0.12[bb%d];"
                 "[f%d]scale=%d:%d:force_original_aspect_ratio=decrease[ff%d];"
                 "[bb%d][ff%d]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p,trim=duration=%g[v%d]"
                 % (vi, FPS, speed, i, i, i, W, H, W, H, i, i, W, H, i, i, i, dur, i))
            if has_audio(src):
                au = ("[%d:a]aresample=%d,aformat=channel_layouts=stereo,atempo=%.5f,apad,atrim=duration=%g,"
                      "afade=t=in:d=0.08,afade=t=out:st=%g:d=0.12[a%d]" % (vi, AR, speed, dur, dur - 0.12, i))
            else:
                inputs += ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=%d:cl=stereo" % AR]
                au = "[%d:a]anull[a%d]" % (vi + 1, i)
        fades = []
        if s.get("fade_in"):
            fades.append("fade=t=in:d=%g" % s["fade_in"])
        if s.get("fade_out"):
            fades.append("fade=t=out:st=%g:d=%g" % (dur - s["fade_out"], s["fade_out"]))
        if fades:
            v = v[: v.rindex("[")] + "," + ",".join(fades) + "[v%d]" % i
        chains += [v, au]
        t += dur

    body_end = t
    card = float(edl["end_card_s"])
    n = len(edl["shots"])
    vi = inputs.count("-i")
    inputs += ["-f", "lavfi", "-t", str(card), "-i", "color=c=0x0b1a24:s=%dx%d:r=%d" % (W, H, FPS)]
    inputs += ["-f", "lavfi", "-t", str(card), "-i", "anullsrc=r=%d:cl=stereo" % AR]
    c1 = textfile("card_title", "Where the Water Reaches")
    c2 = textfile("card_tag1", "See the invisible:")
    c3 = textfile("card_tag2", "climate risk made visible where you stand")
    c4 = textfile("card_foot1", "A Lens for Snap Spectacles · built in Lens Studio")
    c5 = textfile("card_foot2", "Recorded in Lens Studio Preview · all data is fictional sample data")
    chains.append(
        "[%d:v]drawtext=fontfile='%s':textfile='%s':fontsize=92:fontcolor=white:x=(w-tw)/2:y=h*0.30,"
        "drawtext=fontfile='%s':textfile='%s':fontsize=48:fontcolor=0x7fe0ff:x=(w-tw)/2:y=h*0.30+140,"
        "drawtext=fontfile='%s':textfile='%s':fontsize=48:fontcolor=0x7fe0ff:x=(w-tw)/2:y=h*0.30+205,"
        "drawtext=fontfile='%s':textfile='%s':fontsize=30:fontcolor=white@0.75:x=(w-tw)/2:y=h*0.80,"
        "drawtext=fontfile='%s':textfile='%s':fontsize=26:fontcolor=white@0.55:x=(w-tw)/2:y=h*0.80+48,"
        "fade=t=in:d=0.6,setsar=1,format=yuv420p[v%d]" % (vi, bold, c1, reg, c2, reg, c3, reg, c4, reg, c5, n))
    chains.append("[%d:a]anull[a%d]" % (vi + 1, n))
    chains.append("".join("[v%d][a%d]" % (k, k) for k in range(n + 1)) + "concat=n=%d:v=1:a=1[vcat][acat]" % (n + 1))
    total = body_end + card

    # captions, title, corner tags
    draws, srt = [], []
    for k, ln in enumerate(lines):
        st, en = ln["film_start_s"] + 0.15, ln["film_end_s"] + 0.35
        rows = ln["caption"]
        ys = ["h-150"] if len(rows) == 1 else ["h-212", "h-150"]
        for r, (row, y) in enumerate(zip(rows, ys)):
            tf = textfile("cap%s_%d" % (ln["n"], r), row)
            draws.append("drawtext=fontfile='%s':textfile='%s':fontsize=46:fontcolor=white:box=1:boxcolor=black@0.55:"
                         "boxborderw=14:x=(w-tw)/2:y=%s:enable='between(t,%.2f,%.2f)'" % (reg, tf, y, st, en))
        srt.append("%d\n%s --> %s\n%s\n" % (k + 1, srt_time(st), srt_time(en), "\n".join(rows)))
    to = edl["title_overlay"]
    ts, te = to["start"], to["end"]
    alpha = "if(lt(t,%g),0,if(lt(t,%g),(t-%g)/0.5,if(lt(t,%g),1,if(lt(t,%g),(%g-t)/0.5,0))))" % (
        ts, ts + 0.5, ts, te - 0.5, te, te)
    draws.append("drawtext=fontfile='%s':textfile='%s':fontsize=72:fontcolor=white:shadowcolor=black@0.6:shadowx=2:"
                 "shadowy=2:x=(w-tw)/2:y=90:alpha='%s'" % (bold, textfile("title", "Where the Water Reaches"), alpha))
    draws.append("drawtext=fontfile='%s':textfile='%s':fontsize=34:fontcolor=0x7fe0ff:shadowcolor=black@0.6:shadowx=2:"
                 "shadowy=2:x=(w-tw)/2:y=185:alpha='%s'" % (reg, textfile("title_sub", "A Lens for Snap Spectacles"), alpha))
    if not a.no_tags:
        for k, tg in enumerate(edl["tags"]):
            draws.append("drawtext=fontfile='%s':textfile='%s':fontsize=28:fontcolor=white@0.85:box=1:"
                         "boxcolor=0x0b1a24@0.6:boxborderw=10:x=40:y=40:enable='between(t,%g,%g)'"
                         % (reg, textfile("tag%d" % k, tg["text"]), tg["start"], tg["end"]))
    vout = "[vcat]" + ",".join(draws)
    if a.preview:
        vout += ",scale=960:540"
    chains.append(vout + "[vout]")

    # narration
    first_vo = inputs.count("-i")
    for ln in lines:
        inputs += ["-i", os.path.join(a.narration, ln["file"])]
    vo_labels = []
    for k, ln in enumerate(lines):
        ms = int(round(ln["film_start_s"] * 1000))
        chains.append("[%d:a]aresample=%d,aformat=channel_layouts=stereo,adelay=%d|%d[n%d]" % (first_vo + k, AR, ms, ms, k))
        vo_labels.append("[n%d]" % k)
    chains.append("".join(vo_labels) + "amix=inputs=%d:normalize=0:dropout_transition=0,apad,atrim=duration=%g,"
                  "asplit=3[vo1][vo2][vo3]" % (len(lines), total))
    mx = edl["mix"]
    d = mx["duck"]
    duck = "threshold=%g:ratio=%g:attack=%g:release=%g" % (d["threshold"], d["ratio"], d["attack_ms"], d["release_ms"])
    bed = "[acat]volume=%g[lens]" % mx["lens_audio_gain"]
    if a.music:
        mi = inputs.count("-i")
        inputs += ["-stream_loop", "-1", "-i", a.music]
        chains.append(bed)
        chains.append("[%d:a]aresample=%d,aformat=channel_layouts=stereo,atrim=duration=%g,volume=%g,"
                      "afade=t=in:d=2,afade=t=out:st=%g:d=4[mus]" % (mi, AR, total, mx["music_gain"], total - 4))
        chains.append("[lens][mus]amix=inputs=2:normalize=0[beds]")
    else:
        chains.append(bed.replace("[lens]", "[beds]"))
    lu = mx["loudness"]
    chains.append("[beds][vo1]sidechaincompress=%s[ducked]" % duck)
    chains.append("[ducked][vo2]amix=inputs=2:normalize=0,loudnorm=I=%g:TP=%g:LRA=%g,aresample=%d[aout]"
                  % (lu["I"], lu["TP"], lu["LRA"], AR))
    chains.append("[vo3]loudnorm=I=%g:TP=%g:LRA=%g,aresample=%d[voonly]" % (lu["I"], lu["TP"], lu["LRA"], AR))

    fpath = os.path.join(a.out, "filter.txt")
    with open(fpath, "w") as f:
        f.write(";\n".join(chains) + "\n")
    with open(os.path.join(a.out, "captions.srt"), "w") as f:
        f.write("\n".join(srt))

    fc = ["-/filter_complex", fpath] if ffmpeg_major() >= 7 else ["-filter_complex_script", fpath]
    venc = (["-c:v", "libx264", "-preset", "ultrafast", "-crf", "30"] if a.preview else
            ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-tune", "film"])
    cmd = (["ffmpeg", "-hide_banner", "-y"] + (["-threads", str(a.threads)] if a.threads else []) + inputs + fc +
           ["-map", "[vout]", "-map", "[aout]"] + venc +
           ["-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-t", "%g" % total, os.path.join(a.out, "film.mp4"),
            "-map", "[voonly]", "-c:a", "pcm_s16le", "-t", "%g" % total, os.path.join(a.out, "narration_mix.wav")])
    for w in warn:
        print("WARN", w)
    print("film length %.1fs (body %.1fs + end card %.1fs), %d shots, %d VO lines" % (total, body_end, card, n, len(lines)))
    if a.dry_run:
        print(" ".join(cmd))
        return
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
