#!/usr/bin/env python3
"""Build one Cast It clip from a calendar row.

Usage: python3 build/build_clip.py <day-number> [--out clips]
Reads calendar.json (repo root), writes:
  clips/dayNN-<slug>.mp4
  clips/dayNN.json         (the row plus caption text for Instagram and TikTok)
"""
import json, math, os, re, subprocess, sys, textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
import numpy as np
import scenes

W, H, FPS = scenes.W, scenes.H, 30
FONTS = os.path.join(ROOT, "assets", "fonts")
AUDIO = os.path.join(ROOT, "assets", "audio", "worship_bed.wav")
FONT = {
    "fr_b": "fraunces-latin-700-normal.ttf",
    "fr_i": "fraunces-latin-400-italic.ttf",
    "nu_b": "nunito-latin-700-normal.ttf",
    "nu_s": "nunito-latin-600-normal.ttf",
    "cav": "caveat-latin-700-normal.ttf",
}
OVERLAY = {"Anxiety": 0.06, "Panic": 0.06, "Burnout": 0.06, "Depression": 0.06}
CREAM, GOLD = "0xFCF6E6", "0xF0C878"
HASHTAGS = {
    "Anxiety": "#anxiety #anxietyrelief #bibleverse #christianmentalhealth #faith #castit",
    "Panic": "#panicattack #anxiety #bibleverse #christianmentalhealth #faith #castit",
    "Burnout": "#burnout #rest #bibleverse #christianmentalhealth #faith #castit",
    "Depression": "#depression #mentalhealth #bibleverse #christianmentalhealth #faith #castit",
}


def wrap(text, width):
    return textwrap.wrap(text, width=width, break_long_words=False)


def words(s):
    return len(s.split())


def make_spec(row):
    cat = row["Category"]
    topic = wrap(row["Topic word"], 18)
    scenes_ = []

    # headline: a question the viewer recognizes themselves in, wrapped, all lines appear together
    scenes_.append(dict(lines=topic, start=0.3, end=3.2, size=92, gap=0.15, y=800, font="fr_b", color=CREAM))

    # hook
    hook = wrap(row["Hook"], 22)
    gap = 0.9
    hs = 3.2
    he = hs + (len(hook) - 1) * gap + max(2.0, words(row["Hook"]) * 0.28)
    scenes_.append(dict(lines=hook, start=hs, end=he, size=68, gap=gap, y=800, font="fr_b", color=CREAM))

    # verse
    verse = row["WEB verse"]
    n = len(verse)
    if n <= 90:
        vsize, vw = 58, 28
    elif n <= 160:
        vsize, vw = 50, 32
    else:
        vsize, vw = 44, 36
    vl = wrap(verse, vw)
    vl[0] = "“" + vl[0]
    vl[-1] = vl[-1] + "”"
    vgap = 0.6
    vs = he + 0.5
    ve = vs + (len(vl) - 1) * vgap + max(2.5, words(verse) * 0.22)
    scenes_.append(dict(lines=vl, start=vs, end=ve, size=vsize, gap=vgap, y=780, font="fr_i", color=CREAM))
    scenes_.append(dict(lines=[row["Reference"] + " WEB"], start=vs + (len(vl) - 1) * vgap + 0.5, end=ve,
                        size=40, font="nu_s", y=1120, color=GOLD))

    # translation
    tl = ["What it means:"] + wrap(row["Plain-language translation"], 26)
    tgap = 0.9
    ts = ve + 0.5
    te = ts + (len(tl) - 1) * tgap + max(2.0, words(row["Plain-language translation"]) * 0.2)
    scenes_.append(dict(lines=tl, start=ts, end=te, size=54, gap=tgap, y=800, font="nu_b", color=CREAM))

    # ask, safety line, wordmark
    al = wrap(row["Soft ask"], 24)
    asx = te + 0.5
    safety = row.get("Safety line")
    # safety clips run longer so the 988 line has time to be read
    ae = asx + (len(al) - 1) * 0.6 + (4.5 if safety else 2.8)
    D = int(math.ceil(ae + 0.15))
    scenes_.append(dict(lines=al, start=asx, end=ae, size=58, gap=0.6, y=700 if safety else 800, font="nu_b", color=CREAM))
    if safety:
        sl = ["Call or text 988 (US)", "if it feels too heavy."]
        scenes_.append(dict(lines=sl, start=asx + 0.6, end=D + 1.0, size=42, gap=0.3, y=930, font="nu_s", color=GOLD))
    # Wordmark and URL stay fully visible through the very last frame (end is past D so no fade-out)
    scenes_.append(dict(lines=["Cast It"], start=asx + 0.6, end=D + 1.0, size=120, font="cav", color=GOLD, y=1090))
    scenes_.append(dict(lines=["castitprayer.com"], start=asx + 1.0, end=D + 1.0, size=50, font="nu_b", color=CREAM, y=1235))
    return dict(duration=D, bg=row["Scene"], overlay=OVERLAY[cat], variant=((row["Day"] - 1) // 4) % 6, scenes=scenes_)


def fade(a, b, f=0.5):
    return f"if(lt(t,{a}),0,if(lt(t,{a+f}),(t-{a})/{f},if(lt(t,{b-f}),1,if(lt(t,{b}),({b}-t)/{f},0))))"


def render(spec, out):
    D = spec["duration"]
    parts = ["[0:v]scale=1080:1920:flags=bicubic,drawbox=x=0:y=0:w=iw:h=ih:color=0x16253B@%s:t=fill,format=yuv420p[bg]" % spec["overlay"]]
    last, n = "bg", 0
    wm = None
    for sc in spec["scenes"]:
        if sc.get("font") == "cav":
            wm = sc  # drawn as an image overlay: drawtext clips Caveat's italic overhang
            continue
        font = os.path.join(FONTS, FONT[sc.get("font", "nu_b")])
        sz = sc["size"]
        gap = sc.get("gap", 1.0)
        lh = int(sz * 1.35)
        y0 = sc.get("y", 800) - len(sc["lines"]) * lh // 2
        for i, l in enumerate(sc["lines"]):
            a = sc["start"] + i * gap
            l = l.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")
            parts.append(
                f"[{last}]drawtext=fontfile={font}:text='{l}':fontsize={sz}:fontcolor={sc.get('color','white')}"
                f":x=(w-text_w)/2:y={y0+i*lh}+max(0\\,(1-min(1\\,(t-{a})/0.5))*24)"
                f":borderw=2:bordercolor=0x0A1020@0.5:shadowcolor=0x0A1020@0.8:shadowx=0:shadowy=5:alpha='{fade(a, sc['end'])}'[t{n}]")
            last = f"t{n}"
            n += 1
    wm_png = out + ".wm.png"
    if wm:
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(os.path.join(FONTS, FONT["cav"]), wm["size"])
        txt = wm["lines"][0]
        l, t, r, b = f.getbbox(txt)
        pad = 40
        im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
        from PIL import ImageFilter
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((pad - l, pad - t + 4), txt, font=f, fill=(10, 16, 32, 235))
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(9)))
        d = ImageDraw.Draw(im)
        d.text((pad - l, pad - t + 4), txt, font=f, fill=(10, 16, 32, 200))
        d.text((pad - l, pad - t), txt, font=f, fill=(0xE0, 0xB7, 0x66, 255))
        im.save(wm_png)
        a = wm["start"]
        parts.append(f"[1:v]format=rgba,fade=t=in:st={a}:d=0.5:alpha=1[wm]")
        parts.append(f"[{last}][wm]overlay=x=(W-w)/2:y={wm['y']}-h/2[out]")
    else:
        parts[-1] = parts[-1].rsplit("[", 1)[0] + "[out]"
    fs = out + ".filter"
    open(fs, "w").write(";\n".join(parts))
    tmp = out.replace(".mp4", "_tmp.mp4")
    pr = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-"] + (["-loop", "1", "-framerate", "30", "-i", wm_png] if wm else []) + ["-filter_complex_script", fs, "-map", "[out]", "-an", "-t", str(D), "-c:v", "libx264", "-crf", "19", "-preset", "veryfast",
         "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart", tmp],
        stdin=subprocess.PIPE)
    fn = scenes.SC[spec["bg"]]
    scenes.VAR = spec.get("variant", 0)
    for k in range(int(D * FPS)):
        pr.stdin.write((np.clip(fn(k / FPS, D) * scenes.SCRIM, 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close()
    assert pr.wait() == 0
    os.rename(tmp, out)
    os.remove(fs)
    if wm:
        os.remove(wm_png)


def captions(row):
    base = f"{row['Hook']}\n\n{row['Reference']} (WEB)\n\n{row['Plain-language translation']}\n\n{row['Soft ask']}"
    if row.get("Safety line"):
        base += f"\n\n{row['Safety line']}"
    tags = HASHTAGS[row["Category"]]
    return {
        "instagram": base + "\n\nFree worry-to-peace tool: link in bio.\n\n" + tags,
        "tiktok": base + "\n\n" + tags,
    }


def main():
    day = int(sys.argv[1])
    outdir = os.path.join(ROOT, "clips")
    if "--out" in sys.argv:
        outdir = sys.argv[sys.argv.index("--out") + 1]
    os.makedirs(outdir, exist_ok=True)
    rows = json.load(open(os.path.join(ROOT, "calendar.json")))
    row = next(r for r in rows if r["Day"] == day)
    slug = re.sub(r"[^a-z0-9]+", "-", row["Topic word"].lower()).strip("-")
    base = f"day{day:02d}-{slug}"
    out = os.path.join(outdir, base + ".mp4")
    spec = make_spec(row)
    render(spec, out)
    meta = dict(row, file=base + ".mp4", duration=spec["duration"], caption=captions(row))
    json.dump(meta, open(os.path.join(outdir, f"day{day:02d}.json"), "w"), indent=1)
    print(out, spec["duration"])


if __name__ == "__main__":
    main()
