"""Build the site's media from the artist's source folders.

    python build_media.py images        WebP sizes, face focus, colour, blur placeholder
    python build_media.py clips         highlight loops + posters for every catalog `src`
    python build_media.py reel-sheet    shot sheet of the showreel (to pick hero shots)
    python build_media.py hero          hero montage from HERO_SHOTS
    python build_media.py og            og.jpg share image
    python build_media.py favicon       favicon.svg monogram
    python build_media.py all           everything except reel-sheet

Options: --only key1,key2   --force

Outputs go to assets/ and _tools/media_manifest.json. Verification sheets go to
_tools/_sheets/ (git-ignored). Source files are never modified.
"""
import base64
import io
import json
import re
import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
import pillow_heif
from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps

import catalog as C
import images as I

sys.stdout.reconfigure(encoding="utf-8")
pillow_heif.register_heif_opener()

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_IMG = os.path.join(ROOT, "assets", "img")
OUT_POSTER = os.path.join(OUT_IMG, "poster")
OUT_VID = os.path.join(ROOT, "assets", "video")
SHEETS = os.path.join(HERE, "_sheets")
MANIFEST = os.path.join(HERE, "media_manifest.json")
SHOWREEL = os.path.join(C.SRC_ROOT, "0630_Showreel邱采妮(台灣演員).mp4")
FONT_CJK = r"C:\Windows\Fonts\msjh.ttc"

IMG_WIDTHS = [480, 960, 1600]
BIG_WIDTHS = [480, 960, 1600, 2400]          # full-bleed portraits
BIG_SLUGS = {"p-cape-1", "p-cape-2", "p-rouge-1", "p-white-full"}
POSTER_WIDTHS = [480, 960]                   # fixed file names the front end builds URLs from
LOOP_SECONDS = 5.0
IVORY = (243, 238, 231)

# Hero montage: (start second, length) in the showreel, picked from _sheets/reel_*.jpg.
# Shots with on-screen copy, split screens and the letterboxed opener are left out;
# the last shot is the same set as the first so the loop seam is soft.
# start + length + 0.45 s crossfade must end before the next cut (reel_shots.txt).
HERO_SHOTS = [
    (122.4, 2.0),   # #72 hair dryer, window light
    (23.0, 1.6),    # #15 dance leap, white room
    (38.8, 1.8),    # #26 rain, umbrella
    (97.58, 1.0),   # #60 smile close-up
    (3.45, 1.55),   # #1  city walk
    (71.4, 1.5),    # #44 beach yoga
    (76.55, 1.0),   # #47 sofa, reading with her husband
    (33.3, 1.45),   # #22 office, white shirt
    (124.3, 1.5),   # #72 again, later in the take: the loop seam stays in one shot (#73 fades out)
]
HERO_KEEP_H = 0.88  # crop the bottom 12%: the reel burns in a name watermark there
HERO_CUT_L = 0.14   # and the left 14%: brand logos sit in the top-left corner

# Contact background: only the EVA Sky Shop shots where she is on screen, with the ad's own
# subtitles kept. (start, length) in the source, cross-faded like the hero.
CONTACT_SRC = "eva_skyshop"
CONTACT_SHOTS = [
    (0.0, 1.7),     # close-up at the counter
    (4.2, 2.1),     # pink dress by the window
    (11.9, 2.7),    # orange lounge
    (17.0, 2.4),    # teddy bear
    (22.2, 2.2),    # perfume room
]

CASCADE_FILES = ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml",
                 "haarcascade_profileface.xml")
_local = threading.local()


def cascades():
    """CascadeClassifier is not thread-safe: one set per worker thread."""
    if not hasattr(_local, "cascades"):
        _local.cascades = [cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, n))
                           for n in CASCADE_FILES]
    return _local.cascades
SRGB = ImageCms.createProfile("sRGB")


# ------------------------------------------------------------------ helpers
def load_manifest():
    if os.path.isfile(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as f:
            return json.load(f)
    return {"images": {}, "clips": {}, "hero": None}


def save_manifest(m):
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)


def rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def to_srgb(im):
    """Convert to plain sRGB RGB, flattening alpha onto ivory and honouring ICC profiles."""
    icc = im.info.get("icc_profile")
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, IVORY + (255,))
        im = Image.alpha_composite(bg, im)
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            im = ImageCms.profileToProfile(im.convert("RGB"), src, SRGB, outputMode="RGB")
        except (ImageCms.PyCMSError, OSError) as e:
            print("  icc skipped:", e)
    out = im.convert("RGB")
    out.info = {}
    return out


def load_image(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    return to_srgb(im)


def face_focus(im):
    """Return (x%, y%) of the largest face, or None."""
    small = im.copy()
    small.thumbnail((800, 800))
    gray = cv2.equalizeHist(cv2.cvtColor(np.asarray(small), cv2.COLOR_RGB2GRAY))
    best = None
    for casc in cascades():
        faces = casc.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6,
                                      minSize=(max(24, small.width // 25),) * 2)
        for (x, y, w, h) in faces:
            if best is None or w * h > best[2] * best[3]:
                best = (x, y, w, h)
        if best is not None:
            break
    if best is None:
        return None
    x, y, w, h = best
    return [round(100 * (x + w / 2) / small.width, 1), round(100 * (y + h / 2) / small.height, 1)]


def avg_color(im):
    r, g, b = im.resize((1, 1), Image.BOX).getpixel((0, 0))
    return "#%02x%02x%02x" % (r, g, b)


def lqip(im):
    t = im.copy()
    t.thumbnail((24, 24))
    buf = io.BytesIO()
    t.save(buf, "WEBP", quality=40, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def widths_for(orig_w, targets):
    out = [t for t in targets if t < orig_w]
    if not out or orig_w < targets[-1] and orig_w > out[-1] * 1.15:
        out.append(orig_w)
    return out


def save_webp(im, path, width, quality=80):
    t = im if im.width <= width else im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    t.save(path, "WEBP", quality=quality, method=6, exif=b"")


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace") if isinstance(r.stderr, bytes) else r.stderr
        raise RuntimeError(f"{cmd[0]} failed: {err[-400:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", path],
            text=True, encoding="utf-8")
    d = json.loads(r.stdout)
    s = d["streams"][0]
    w, h = s["width"], s["height"]
    rot = 0
    for sd in s.get("side_data_list", []):
        rot = int(sd.get("rotation", 0) or 0)
    if abs(rot) == 90:
        w, h = h, w
    return w, h, float(d["format"]["duration"])


def grab_frame(path, t, crop=None):
    vf = ["-vf", crop] if crop else []
    r = run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, *vf, "-frames:v", "1",
             "-f", "image2pipe", "-vcodec", "png", "-"])
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


# ------------------------------------------------------------------ images
def patch_and_crop(im, slug):
    """Apply images.PATCH (inpaint) then images.CROP, both given in source percent."""
    boxes = I.PATCH.get(slug)
    if boxes:
        arr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        mask = np.zeros(arr.shape[:2], np.uint8)
        for l, t, r, b in boxes:
            mask[int(im.height * t / 100):int(im.height * b / 100),
                 int(im.width * l / 100):int(im.width * r / 100)] = 255
        arr = cv2.inpaint(arr, mask, 9, cv2.INPAINT_TELEA)
        im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))
    box = I.CROP.get(slug)
    if box:
        l, t, r, b = box
        im = im.crop((round(im.width * l / 100), round(im.height * t / 100),
                      round(im.width * r / 100), round(im.height * b / 100)))
    return im


def focus_override(slug):
    """images.FOCUS converted from source percent to cropped-image percent."""
    f = I.FOCUS.get(slug)
    if not f:
        return None
    l, t, r, b = I.CROP.get(slug, (0, 0, 100, 100))
    return [round((f[0] - l) / (r - l) * 100, 1), round((f[1] - t) / (b - t) * 100, 1)]


def build_images(only=None, force=False):
    m = load_manifest()
    os.makedirs(OUT_IMG, exist_ok=True)
    for src, slug, st, key, cap in I.IMAGES:
        if only and slug not in only:
            continue
        path = os.path.join(C.SRC_ROOT, src)
        sig = os.path.getsize(path)
        if slug in I.PATCH or slug in I.CROP:
            sig = f"{sig}|{I.PATCH.get(slug)}|{I.CROP.get(slug)}"
        old = m["images"].get(slug)
        if old and old.get("sig") == sig and not force and all(
                os.path.isfile(os.path.join(OUT_IMG, f"{slug}-{w}.webp")) for w in old["widths"]):
            old.update(set=st, key=key, cap=cap)
            old.setdefault("auto_focus", old.get("focus"))
            old["focus"] = focus_override(slug) or old["auto_focus"]
            continue
        im = patch_and_crop(load_image(path), slug)
        widths = widths_for(im.width, BIG_WIDTHS if slug in BIG_SLUGS else IMG_WIDTHS)
        for w in widths:
            save_webp(im, os.path.join(OUT_IMG, f"{slug}-{w}.webp"), w)
        auto = face_focus(im)
        m["images"][slug] = {
            "sig": sig, "w": im.width, "h": im.height, "widths": widths,
            "focus": focus_override(slug) or auto, "auto_focus": auto,
            "color": avg_color(im), "lqip": lqip(im),
            "set": st, "key": key, "cap": cap,
        }
        print("img", slug, im.size, widths, m["images"][slug]["focus"])
    known = {i[1] for i in I.IMAGES}
    for slug in [s for s in m["images"] if s not in known]:
        del m["images"][slug]
    save_manifest(m)
    print("images:", len(m["images"]))


# ------------------------------------------------------------------ clips
def analyse(path, w, h, dur, hand):
    """Score 2 fps samples and return (start, seconds, best_t, cuts)."""
    aw = 320
    ah = max(2, round(aw * h / w / 2) * 2)
    r = run(["ffmpeg", "-v", "error", "-i", path, "-an", "-sn", "-vf",
             f"fps=2,scale={aw}:{ah},format=gray", "-f", "rawvideo", "-"])
    frames = np.frombuffer(r.stdout, np.uint8).reshape(-1, ah, aw)
    n = len(frames)
    face = np.zeros(n)
    sharp = np.zeros(n)
    bright = np.zeros(n)
    flat = np.zeros(n, bool)
    diff = np.zeros(n)
    casc = cascades()[0]
    for i, f in enumerate(frames):
        sharp[i] = cv2.Laplacian(f, cv2.CV_64F).var()
        bright[i] = f.mean()
        flat[i] = f.std() < 14
        if i:
            diff[i] = np.abs(f.astype(np.int16) - frames[i - 1]).mean()
        if not hand:
            faces = casc.detectMultiScale(f, scaleFactor=1.12, minNeighbors=5, minSize=(16, 16))
            if len(faces):
                a = max(fw * fh for (_, _, fw, fh) in faces) / (aw * ah)
                face[i] = min(1.0, (a * 25) ** 0.5)
    sharp_n = np.clip(sharp / (np.percentile(sharp, 90) + 1e-6), 0, 1)
    bright_n = np.clip(1 - np.abs(bright - 125) / 125, 0, 1)
    score = (0.7 * sharp_n + 0.3 * bright_n) if hand else (0.45 * face + 0.35 * sharp_n + 0.2 * bright_n)
    score[flat] = -1
    cuts = np.where(diff > 28)[0]

    length = min(LOOP_SECONDS, max(2.0, dur - 1.0))
    head, tail = (1.0, 3.5) if dur > 15 else (0.3, 1.2)
    lo = head
    hi = max(lo, dur - tail - length)
    win = int(length * 2)
    best = (-9, lo)
    for k in range(int(lo * 2), int(hi * 2) + 1):
        seg = score[k:k + win]
        if len(seg) < win:
            break
        s = seg.mean() - 0.6 * (seg < 0).any()
        ncut = ((cuts > k) & (cuts < k + win)).sum()
        s -= 0.05 * max(0, ncut - 3)
        if s > best[0]:
            best = (s, k / 2)
    start = best[1]
    near = [c / 2 for c in cuts if start <= c / 2 <= start + 1.0 and c / 2 + length <= dur - tail * 0.5]
    if near:
        start = near[0]
    k = int(start * 2)
    seg = score[k:k + win]
    best_t = start + (int(np.argmax(seg)) / 2 if len(seg) else 0)
    return round(start, 2), round(length, 2), round(best_t, 2), round(float(best[0]), 3)


def detect_crop(path, start, length, vw, vh):
    """Crop filter for the black bars inside the loop window: the box around every non-black pixel
    (burned-in subtitles in a bar stay in). None when the bars cover under 2% of the frame."""
    r = run(["ffmpeg", "-v", "info", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", path, "-an", "-sn",
             "-vf", "cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"])
    hits = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r.stderr.decode("utf-8", "replace"))
    if not hits:
        return None
    w, h, x, y = map(int, hits[-1])
    return f"crop={w}:{h}:{x}:{y}" if w * h < 0.98 * vw * vh else None


def encode_loop(path, out, start, length, box, crf, crop=None):
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", path,
         "-an", "-sn", "-dn", "-map_metadata", "-1",
         "-vf", (f"{crop}," if crop else "") + f"scale=w='min({box},iw)':h='min({box},ih)':force_original_aspect_ratio=decrease:"
                f"force_divisible_by=2:flags=lanczos,fps=24,format=yuv420p",
         "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high",
         "-g", "48", "-movflags", "+faststart", out])


def clip_strip(loop_path):
    r = run(["ffmpeg", "-v", "error", "-i", loop_path, "-vf", "fps=1,scale=240:-2,tile=5x1",
             "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"])
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def build_one_clip(w, old, force):
    key = w["key"]
    import glob
    hits = glob.glob(os.path.join(C.SRC_ROOT, w["src"]))
    if len(hits) != 1:
        raise RuntimeError(f"{key}: src glob matched {len(hits)} files")
    path = hits[0]
    sig = os.path.getsize(path)
    vw, vh, dur = probe(path)
    hand = "hand" in w["types"] and not w["roles"]
    cover = w["cover"]
    if not w["preview"] and not w["clip"]:
        # still only: no loop, so no need to score the whole video
        t0 = cover[0] if isinstance(cover, tuple) else cover if isinstance(cover, float) else 0.0
        start, length, best_t, score = t0, 0, t0, None
    elif w["clip"]:
        start, length = w["clip"]
        best_t, score = start + length / 2, None
    elif old and old.get("sig") == sig and not force:
        start, length, best_t, score = old["start"], old["dur"], old["best_t"], old.get("score")
    else:
        start, length, best_t, score = analyse(path, vw, vh, dur, hand)
    loop = os.path.join(OUT_VID, f"{key}.mp4")
    hd = os.path.join(OUT_VID, f"{key}-hd.mp4")
    if w["preview"]:
        crop = detect_crop(path, start, length, vw, vh)
        same = old and old.get("sig") == sig and old.get("start") == start and old.get("dur") == length and old.get("crop") == crop
        if force or not same or not os.path.isfile(loop):
            encode_loop(path, loop, start, length, 640, 28, crop)
        if w["feat"]:
            if force or not same or not os.path.isfile(hd):
                encode_loop(path, hd, start, length, 1280, 26, crop)
        else:
            hd = None
    else:
        crop = None
        for f in (loop, hd):
            if os.path.isfile(f):
                os.remove(f)
        loop = hd = None
    # cover: float = frame time, (t, l, top, r, b) = frame cropped in source percent,
    # str = an images.py slug (a still from the shoot); default = middle of the loop
    focus = None
    if isinstance(cover, str):
        src = next(i[0] for i in I.IMAGES if i[1] == cover)
        frame = patch_and_crop(load_image(os.path.join(C.SRC_ROOT, src)), cover)
        focus = focus_override(cover)
        best_t = None
    elif isinstance(cover, tuple):
        t, l, top, r, b = cover
        frame = grab_frame(path, t)
        frame = frame.crop((round(frame.width * l / 100), round(frame.height * top / 100),
                            round(frame.width * r / 100), round(frame.height * b / 100)))
        best_t = t
    else:
        if cover is not None:
            best_t = cover
        frame = grab_frame(path, best_t, crop)
    # The front end always asks for -480 and -960: a source under 960 px wide is saved at its own
    # width under the -960 name (a missing file shows as a broken image on high-DPR phones).
    for stale in glob.glob(os.path.join(OUT_POSTER, f"{key}-*.webp")):
        if not stale.endswith(("-480.webp", "-960.webp")):
            os.remove(stale)
    pws = POSTER_WIDTHS
    for pw in pws:
        save_webp(frame, os.path.join(OUT_POSTER, f"{key}-{pw}.webp"), pw, 78)
    entry = {
        "sig": sig, "src_w": vw, "src_h": vh, "src_dur": round(dur, 2),
        "start": start, "dur": length, "best_t": best_t, "score": score, "crop": crop,
        "loop": rel(loop) if loop else None, "hd": rel(hd) if hd else None,
        "loop_kb": round(os.path.getsize(loop) / 1024) if loop else 0, "poster_widths": pws,
        "pw": frame.width, "ph": frame.height, "focus": focus or face_focus(frame),
        "color": avg_color(frame), "lqip": lqip(frame),
    }
    print(f"clip {key:16} {start:7.2f}s +{length}s  score={score}  {entry['loop_kb']}KB")
    return key, entry


def build_clips(only=None, force=False):
    m = load_manifest()
    os.makedirs(OUT_VID, exist_ok=True)
    os.makedirs(OUT_POSTER, exist_ok=True)
    todo = [w for w in C.WORKS if w["src"] and (not only or w["key"] in only)]
    with ThreadPoolExecutor(3) as ex:
        futs = [ex.submit(build_one_clip, w, m["clips"].get(w["key"]), force) for w in todo]
        for f in futs:
            key, entry = f.result()
            m["clips"][key] = entry
            save_manifest(m)
    known = {w["key"] for w in C.WORKS if w["src"]}
    for key in [k for k in m["clips"] if k not in known]:
        del m["clips"][key]
    save_manifest(m)
    if any(m["clips"][w["key"]]["loop"] for w in todo):
        clip_sheets(m, todo)
    total = sum(e["loop_kb"] for e in m["clips"].values())
    print("clips:", len(m["clips"]), f"loops {total / 1024:.1f} MB")


def clip_sheets(m, works, per=10):
    os.makedirs(SHEETS, exist_ok=True)
    font = ImageFont.truetype(FONT_CJK, 18)
    rows = []
    for w in works:
        e = m["clips"][w["key"]]
        if not e["loop"]:
            continue
        strip = clip_strip(os.path.join(ROOT, e["loop"]))
        label = f"{w['key']}  {w['brand']}｜{w['title']}  [{' '.join(w['types'] + w['roles'])}]  @{e['start']}s"
        rows.append((label, strip))
    for n in range(0, len(rows), per):
        chunk = rows[n:n + per]
        width = max(s.width for _, s in chunk)
        height = sum(s.height + 30 for _, s in chunk)
        sheet = Image.new("RGB", (width, height), (20, 18, 16))
        d = ImageDraw.Draw(sheet)
        y = 0
        for label, strip in chunk:
            d.text((6, y + 4), label, fill=(235, 225, 210), font=font)
            sheet.paste(strip, (0, y + 30))
            y += strip.height + 30
        sheet.save(os.path.join(SHEETS, f"clips_{n // per + 1:02d}.jpg"), quality=82)


# ------------------------------------------------------------------ showreel
def reel_sheet():
    from scenedetect import ContentDetector, detect
    shots = detect(SHOWREEL, ContentDetector(threshold=27))
    os.makedirs(SHEETS, exist_ok=True)
    font = ImageFont.truetype(FONT_CJK, 16)
    thumbs = []
    for i, (a, b) in enumerate(shots):
        s, e = a.get_seconds(), b.get_seconds()
        fr = grab_frame(SHOWREEL, (s + e) / 2)
        fr.thumbnail((320, 180))
        thumbs.append((f"#{i} {s:.1f}-{e:.1f} ({e - s:.1f}s)", fr))
    cols = 6
    th = 180 + 24
    for n in range(0, len(thumbs), 36):
        chunk = thumbs[n:n + 36]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 320, rows * th), (20, 18, 16))
        d = ImageDraw.Draw(sheet)
        for j, (label, fr) in enumerate(chunk):
            x, y = (j % cols) * 320, (j // cols) * th
            sheet.paste(fr, (x, y + 24))
            d.text((x + 4, y + 3), label, fill=(235, 225, 210), font=font)
        sheet.save(os.path.join(SHEETS, f"reel_{n // 36 + 1}.jpg"), quality=85)
    with open(os.path.join(SHEETS, "reel_shots.txt"), "w", encoding="utf-8") as f:
        for i, (a, b) in enumerate(shots):
            f.write(f"{i}\t{a.get_seconds():.2f}\t{b.get_seconds():.2f}\n")
    print("shots:", len(shots))


def build_hero():
    if not HERO_SHOTS:
        raise SystemExit("HERO_SHOTS is empty: run reel-sheet and pick shots first")
    m = load_manifest()
    xf = 0.45
    outs = {}
    for name, box, crf in (("hero", 1920, 25), ("hero-m", 960, 27)):
        inputs, parts = [], []
        for i, (s, d) in enumerate(HERO_SHOTS):
            tail = xf if i < len(HERO_SHOTS) - 1 else 0   # only shots that fade out need the overlap
            inputs += ["-ss", f"{s:.3f}", "-t", f"{d + tail:.3f}", "-i", SHOWREEL]
            parts.append(f"[{i}:v]crop=trunc(iw*{1 - HERO_CUT_L}/2)*2:trunc(ih*{HERO_KEEP_H}/2)*2:"
                         f"trunc(iw*{HERO_CUT_L}/2)*2:0,"
                         f"scale=w='min({box},iw)':h=-2:flags=lanczos,fps=24,"
                         f"setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
        chain, last, t = [], "v0", 0.0
        for i in range(1, len(HERO_SHOTS)):
            t += HERO_SHOTS[i - 1][1]
            chain.append(f"[{last}][v{i}]xfade=transition=fade:duration={xf}:offset={t:.3f}[x{i}]")
            last = f"x{i}"
        graph = ";".join(parts + chain)
        out = os.path.join(OUT_VID, f"{name}.mp4")
        run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", graph, "-map", f"[{last}]",
             "-an", "-map_metadata", "-1", "-pix_fmt", "yuv420p",  # xfade outputs 4:4:4
             "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
             "-profile:v", "high", "-g", "48", "-movflags", "+faststart", out])
        outs[name] = rel(out)
        print(name, round(os.path.getsize(out) / 1024), "KB")
    first = grab_frame(SHOWREEL, HERO_SHOTS[0][0] + 0.3)
    first = first.crop((int(first.width * HERO_CUT_L) // 2 * 2, 0, first.width,
                        int(first.height * HERO_KEEP_H) // 2 * 2))
    save_webp(first, os.path.join(OUT_POSTER, "hero-1600.webp"), 1600, 80)
    m["hero"] = {"src": outs["hero"], "mobile": outs["hero-m"], "poster": "assets/img/poster/hero-1600.webp",
                 "shots": HERO_SHOTS, "color": avg_color(first), "lqip": lqip(first)}
    save_manifest(m)


def build_contact():
    import glob
    w = next(w for w in C.WORKS if w["key"] == CONTACT_SRC)
    src, = glob.glob(os.path.join(C.SRC_ROOT, w["src"]))
    xf = 0.4
    inputs, parts = [], []
    for i, (s, d) in enumerate(CONTACT_SHOTS):
        tail = xf if i < len(CONTACT_SHOTS) - 1 else 0
        inputs += ["-ss", f"{s:.3f}", "-t", f"{d + tail:.3f}", "-i", src]
        parts.append(f"[{i}:v]scale=w='min(1280,iw)':h=-2:flags=lanczos,fps=24,"
                     f"setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
    chain, last, t = [], "v0", 0.0
    for i in range(1, len(CONTACT_SHOTS)):
        t += CONTACT_SHOTS[i - 1][1]
        chain.append(f"[{last}][v{i}]xfade=transition=fade:duration={xf}:offset={t:.3f}[x{i}]")
        last = f"x{i}"
    out = os.path.join(OUT_VID, "contact-bg.mp4")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(parts + chain),
         "-map", f"[{last}]", "-an", "-map_metadata", "-1", "-pix_fmt", "yuv420p",
         "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-profile:v", "high",
         "-g", "48", "-movflags", "+faststart", out])
    print("contact-bg", round(os.path.getsize(out) / 1024), "KB")


# ------------------------------------------------------------------ og + favicon
def build_og():
    W, H = 1200, 630
    ink, ivory, camel = (14, 11, 10), IVORY, (203, 180, 143)
    og = Image.new("RGB", (W, H), ink)
    pic = load_image(os.path.join(C.SRC_ROOT, r"試鏡照_\0U3A2780.jpg"))
    focus = face_focus(pic) or [50, 35]
    pw = 520
    scale = max(H / pic.height, pw / pic.width)   # cover the 520 x 630 panel
    pic = pic.resize((round(pic.width * scale), round(pic.height * scale)), Image.LANCZOS)
    cx = int(pic.width * focus[0] / 100)
    cy = int(pic.height * focus[1] / 100)
    left = min(max(0, cx - pw // 2), pic.width - pw)
    top = min(max(0, cy - H // 3), pic.height - H)
    og.paste(pic.crop((left, top, left + pw, top + H)), (0, 0))
    grad = Image.linear_gradient("L").rotate(90).resize((180, H))
    og.paste(Image.new("RGB", (180, H), ink), (pw - 180, 0), grad)
    d = ImageDraw.Draw(og)
    bod = ImageFont.truetype(r"C:\Windows\Fonts\BOD_R.TTF", 88)
    bodi = ImageFont.truetype(r"C:\Windows\Fonts\BOD_I.TTF", 30)
    serif = ImageFont.truetype(r"C:\Windows\Fonts\NotoSerifTC-VF.ttf", 46)
    sans = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansTC-VF.ttf", 22)
    serif.set_variation_by_axes([500])
    sans.set_variation_by_axes([400])
    x = 590
    d.text((x, 150), "SHINY CHIU", font=bod, fill=ivory)
    d.text((x, 262), "邱 彩 妮", font=serif, fill=camel)
    d.line((x, 345, x + 64, 345), fill=camel, width=2)
    d.text((x, 370), "Actress  ·  Hand Model  ·  Commercial", font=bodi, fill=ivory)
    d.text((x, 430), "廣告演員｜手部模特兒｜平面｜MV｜戲劇", font=sans, fill=(190, 180, 168))
    d.text((x, 520), "Showreel  /  Works  /  Comp Card", font=sans, fill=(150, 140, 130))
    og.save(os.path.join(ROOT, "og.jpg"), quality=88, optimize=True, progressive=True)
    print("og.jpg", og.size)


def build_favicon():
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    font = TTFont(r"C:\Windows\Fonts\BOD_R.TTF")
    gs = font.getGlyphSet()
    name = font.getBestCmap()[ord("S")]
    upm = font["head"].unitsPerEm
    glyph = gs[name]
    pen = SVGPathPen(gs)
    size = 64
    s = size * 0.78 / upm
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs)
    glyph.draw(bp)
    x0, y0, x1, y1 = bp.bounds
    tx = (size - (x1 - x0) * s) / 2 - x0 * s
    ty = (size + (y1 - y0) * s) / 2 + y0 * s
    glyph.draw(TransformPen(pen, (s, 0, 0, -s, tx, ty)))
    d = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.2f}".rstrip("0").rstrip("."),
               pen.getCommands())
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">'
           f'<rect width="{size}" height="{size}" rx="14" fill="#14110F"/>'
           f'<path fill="#CBB48F" d="{d}"/></svg>\n')
    with open(os.path.join(ROOT, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    print("favicon.svg", len(svg), "bytes")


if __name__ == "__main__":
    args = sys.argv[1:]
    force = "--force" in args
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    cmd = args[0] if args else "all"
    if cmd in ("images", "all"):
        build_images(only, force)
    if cmd in ("clips", "all"):
        build_clips(only, force)
    if cmd == "reel-sheet":
        reel_sheet()
    if cmd == "hero" or cmd == "all" and HERO_SHOTS:
        build_hero()
    if cmd == "contact":  # the artist asked to drop the contact background; kept for reuse
        build_contact()
    if cmd in ("og", "all"):
        build_og()
    if cmd in ("favicon", "all"):
        build_favicon()
