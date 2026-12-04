"""Merge catalog.py, images.py, yt.json and media_manifest.json into assets/js/data.js.

data.js is a classic script (window.SITE / LABELS / WORKS / IMAGES), so the site
also works when index.html is opened straight from disk.

    python _tools/build_data.py            # uses the cached thumbs.json
    python _tools/build_data.py --recheck  # HEAD-checks every YouTube thumbnail again
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import catalog as C  # noqa: E402
import images as I  # noqa: E402

YT_JSON = os.path.join(HERE, "yt.json")
MANIFEST = os.path.join(HERE, "media_manifest.json")
THUMBS = os.path.join(HERE, "thumbs.json")
OUT = os.path.join(ROOT, "assets", "js", "data.js")
INDEX = os.path.join(ROOT, "index.html")

# Best first. maxresdefault (1280x720) is missing on older uploads (404).
# sddefault (640x480) and hqdefault (480x360, always there) are letterboxed 4:3:
# the front end scales them by 4/3 inside a 16:9 frame to drop the bars.
THUMB_VARIANTS = ["maxresdefault", "sddefault", "hqdefault"]

# ------------------------------------------------------------------ site copy
# Every line below is taken from the artist's DOCX / PPT / PDF (see GAPS.md for
# the facts the sources disagree on).
SITE = {
    "name": "邱彩妮",
    "nameEn": "Shiny Chiu",
    "nameRoman": "CHIU TSAI NI",
    "roles": ["廣告演員", "平面模特兒", "手部模特兒"],
    "rolesEn": "Actress & Hand Model",
    "tagline": "Natural Luxury • Elegant • Warm Presence",
    "bio": [
        "從大學開始已擁有 15 年以上幕前及幕後產業經驗，橫跨戲劇、廣告、活動合作。",
        "具備高度鏡頭適應力與現場溝通力，能快速融入不同角色與商業需求。",
        "愛好大自然、瑜珈、爬山、高爾夫及羽球，活潑外向好相處（客家人）。",
    ],
    "quote": "人生是一連串的巧遇，當你珍惜著那些巧遇，人生就會充滿好的緣份。",
    "selfLine": ["幕前幕後十五年", "「懂產業的演員」"],
    "profile": {
        # Set showBody to false to hide weight and measurements on the public site.
        "showBody": True,
        "height": 165, "weight": 50, "bust": "34C", "waist": 26, "hips": 36, "shoe": 37,
        "eyes": "深棕色", "hair": "深棕色",
        "base": "台北市",
        "drive": "有駕照・會開車",
        "certs": ["美容丙級", "美髮丙級", "麵包丙級"],
        "certNote": "台灣丙級技術士證照，妝髮可自理",
        "education": "輔仁大學 應用統計研究所 碩士",
        "hobbies": ["瑜珈 15 年", "空中環", "高爾夫", "印度舞蹈", "烹飪", "爬山", "羽球"],
        "heritage": "客家人",
    },
    "skills": ["即興反應", "台詞能力", "現場配合度", "品牌理解能力", "演員溝通"],
    "positioning": {
        "types": ["都會女性", "輕奢保養", "精品生活感", "成熟感情戲", "高級親和感", "時尚品牌活動"],
        "camera": ["笑容自然", "素顏肌膚好", "五官有記憶點", "可冷可暖", "鏡頭穩定感高"],
        "castAs": ["大學生", "上班族", "專業人士", "運動女", "人妻"],
        "scenes": ["運動類型", "消費型商品", "體育競賽"],
    },
    "timeline": [
        {"year": "2006–2009", "text": "旅居加拿大溫哥華"},
        {"year": "2014", "text": "輔仁大學 應用統計研究所 碩士畢業"},
        {"year": "2016", "text": "電影《真相禁區》飾演女警"},
        {"year": "2018", "text": "台灣世界和平慈愛形象美后 冠軍"},
        {"year": "2019", "text": "華視演員培訓班 結業"},
        {"year": "2024", "text": "Netflix《影后》第一集 照片露出"},
        {"year": "2026", "text": "中華電信 HiNet 光世代 人妻角色"},
    ],
    "reel": {"yt": "K7n1tvd8sgE", "title": "Showreel", "dur": 128},
    "reels": [
        {"yt": "K7n1tvd8sgE", "label": "Showreel 作品精華", "dur": 128},
        {"yt": "dJZo_NKfHFk", "label": "Showreel 2019", "dur": 126},
        {"yt": "-P0Xv2p5u4s", "label": "自我介紹 2026", "dur": 9},
        {"yt": "EFPJXdN8ty8", "label": "自我介紹 2026.08", "dur": 11},
    ],
    "playlists": {
        "all": {"id": "PLGVy5Xxferf2IDQAAZXmtPLjoeLvjhPW1", "label": "完整動態作品集"},
        "hand": {"id": "PLGVy5Xxferf01D7hQi32YUESc01GhGenh", "label": "手部模特兒動態作品"},
    },
    "drive": "https://drive.google.com/drive/folders/1E79E6HnZkS0_5UUTT2wolCKelDwWXn8Z",
    "contact": {
        "email": "Chiutsai777@gmail.com",
        "instagram": {"handle": "shiny.c611", "url": "https://instagram.com/shiny.c611"},
        "facebook": {"label": "邱彩妮", "url": "https://www.facebook.com/christina.chiu.7"},
        # Fill in to show an agency block: {"name": "...", "email": "...", "phone": "..."}
        "agent": None,
    },
    "picks": {
        "hero": "p-cape-1",
        "profile": ["p-white-full", "p-rouge-1", "p-profile-side"],
        "compFront": "p-cape-2",
        "compBack": ["p-rouge-1", "p-camel-full", "p-profile-side", "s-yoga-dancer", "h-emerald", "q-fan"],
        "handLead": "h-mono",
    },
    # Stills shown with each casting role in the roles section (role loops come from the works)
    "roleImages": {
        "mom": ["x-centrum", "x-px-hotpot"],
        "ol": ["x-exec", "x-uniqlo", "x-uniqlo-2"],
        "pro": ["x-blouse"],
        "sport": ["s-yoga-red", "s-golf-swing", "s-yoga-dancer"],
        "period": ["q-headpiece"],
        "special": ["c-rouge", "c-blonde", "c-night"],
    },
    # Public site URL, printed on the comp card once known (e.g. "https://<user>.github.io/<repo>/")
    "url": "https://nice923boss.github.io/shiny-chiu/",
    "credit": "製作者：黃政文",
}

SET_LABELS = {
    "portrait": "形象照",
    "editorial": "時尚・形象平面",
    "sport": "運動・瑜珈・高爾夫",
    "qipao": "旗袍平面",
    "bridal": "婚紗・花藝造型",
    "stage": "選美・印度舞蹈",
    "character": "特殊造型",
    "hand": "手部模特兒",
    "still": "廣告劇照",
}

# Captions from the PPT (S30–S35): where each print series was shot.
SET_NOTES = {
    "sport": "運動器材拍攝 美國／台北・高爾夫球服飾拍攝與終身贊助商 台南／台北",
    "qipao": "中國服飾拍攝 上海／台北",
    "bridal": "婚紗拍攝 台灣／台北",
    "hand": "飾品拍攝 新加坡／台北",
}

# The 「我在找…」 selector: what a casting director picks, and what it opens.
INTENTS = [
    {"id": "ad", "label": "廣告演員", "en": "Commercial", "desc": "電視廣告、品牌形象片、微電影",
     "types": ["tvc", "film"], "roles": [], "sets": ["still"], "anchor": "works"},
    {"id": "hand", "label": "手部模特兒", "en": "Hand Model", "desc": "保養、家電、珠寶，與藝人雙手替身",
     "types": ["hand"], "roles": [], "sets": ["hand"], "anchor": "hands"},
    {"id": "print", "label": "平面・時尚", "en": "Print & Fashion", "desc": "形象平面、旗袍、婚紗、品牌型錄",
     "types": ["print"], "roles": [], "sets": ["portrait", "editorial", "qipao", "bridal"], "anchor": "gallery"},
    {"id": "screen", "label": "MV・戲劇", "en": "Music Video & Drama", "desc": "音樂 MV、八點檔、影集、電影",
     "types": ["mv", "drama"], "roles": [], "sets": [], "anchor": "works"},
    {"id": "special", "label": "才藝・特殊造型", "en": "Talent & Character", "desc": "瑜珈、高爾夫、印度舞蹈、古裝與特殊造型",
     "types": [], "roles": ["sport", "period", "special"], "sets": ["sport", "stage", "character"], "anchor": "roles"},
]


# ------------------------------------------------------------------ helpers
def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def yt_info(yt, vid):
    """meta by id, else the search entry with that id."""
    if vid in yt["meta"]:
        m = yt["meta"][vid]
        return {"date": m.get("date"), "dur": float(m["dur"]) if m.get("dur") else None,
                "views": int(m["views"]) if m.get("views") else None, "channel": m.get("channel")}
    for s in yt["search"].values():
        if s.get("id") == vid:
            return {"date": s.get("date"), "dur": s.get("dur"),
                    "views": int(s["views"]) if s.get("views") else None, "channel": s.get("channel")}
    return None


def head_ok(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except urllib.error.HTTPError:
        return False


def best_thumb(vid):
    for v in THUMB_VARIANTS[:-1]:
        if head_ok(f"https://i.ytimg.com/vi/{vid}/{v}.jpg"):
            return v
    return THUMB_VARIANTS[-1]


def check_thumbs(ids, recheck):
    cache = load_json(THUMBS, {}) if not recheck else {}
    todo = sorted(i for i in ids if i not in cache)
    if todo:
        print(f"HEAD-checking {len(todo)} thumbnails …")
        with ThreadPoolExecutor(12) as ex:
            for vid, v in zip(todo, ex.map(best_thumb, todo)):
                cache[vid] = v
        with open(THUMBS, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(cache.items())), f, ensure_ascii=False, indent=0)
    return cache


def rank(w):
    """Sort key for intent picks: featured rank, then has a loop, then views."""
    return (w["feat"] or 999, 0 if w.get("loop") else 1, -(w.get("views") or 0))


# ------------------------------------------------------------------ build
# The artist asked that every other performer's name show with its last character hidden.
MASK_EXTRA = ["吳念真"]


def mask_names(works):
    """Names of celebs, co-stars and MV singers, longest first."""
    names = {w["celeb"] for w in works if w["celeb"]} | {w["cast"] for w in works if w["cast"]}
    names |= {w["brand"] for w in works if "mv" in w["types"]}
    names |= set(MASK_EXTRA)
    return sorted(names, key=len, reverse=True)


def masked(text, names):
    if not text:
        return text
    for n in names:
        text = text.replace(n, n[:-1] + "○")
    return text


def build(recheck=False):
    yt = load_json(YT_JSON)
    man = load_json(MANIFEST)
    clips, imgs = man["clips"], man["images"]
    thumbs = check_thumbs({w["yt"] for w in C.WORKS if w["yt"]}, recheck)

    linked = {}
    for _src, slug, _set, key, _cap in I.IMAGES:
        if key:
            linked.setdefault(key, []).append(slug)

    names = mask_names(C.WORKS)
    works, problems = [], []
    for w in C.WORKS:
        o = {
            "key": w["key"], "brand": masked(w["brand"], names), "title": masked(w["title"], names),
            "year": w["year"], "yearSrc": "doc" if w["year"] else None,
            "types": w["types"], "ind": w["ind"], "roles": w["roles"],
            "yt": w["yt"], "t": w["t"] or 0,
        }
        if w["yt"]:
            info = yt_info(yt, w["yt"])
            if info is None:
                problems.append(f"{w['key']}: yt {w['yt']} not in yt.json")
            else:
                o["dur"], o["views"] = info["dur"], info["views"]
                if not w["year"] and info["date"]:
                    o["year"], o["yearSrc"] = int(info["date"][:4]), "yt"
            o["thumb"] = thumbs.get(w["yt"], THUMB_VARIANTS[-1])
        c = clips.get(w["key"])
        if c:
            if c["loop"]:
                o["loop"] = c["loop"]
            if c.get("hd"):
                o["hd"] = c["hd"]
            o["poster"] = f"assets/img/poster/{w['key']}"
            o["pw"], o["ph"] = c["pw"], c["ph"]
            o["focus"], o["color"], o["lqip"] = c["focus"], c["color"], c["lqip"]
        elif w["src"] and w["live"]:
            problems.append(f"{w['key']}: has src but no built clip")
        if w["key"] in linked:
            o["images"] = linked[w["key"]]
            if "poster" not in o and not w["yt"]:
                first = imgs[linked[w["key"]][0]]
                o["color"], o["lqip"] = first["color"], first["lqip"]
        for f in ("celeb", "cast", "note"):
            if w[f]:
                o[f] = masked(w[f], names)
        if w["alt"]:
            o["alt"] = [[masked(a[0], names), a[1]] for a in w["alt"]]
        if w["more"]:
            o["more"] = [[masked(m[0], names), m[1]] for m in w["more"]]
        o["live"] = w["live"]
        o["feat"] = w["feat"]
        works.append(o)

    images = []
    for _src, slug, set_, key, cap in I.IMAGES:
        m = imgs.get(slug)
        if not m:
            problems.append(f"image {slug}: not built")
            continue
        images.append({"slug": slug, "set": set_, "key": key, "cap": masked(cap, names), "w": m["w"], "h": m["h"],
                       "widths": m["widths"], "focus": m["focus"], "color": m["color"], "lqip": m["lqip"]})

    # celebrities whose hands she doubled, most works first
    celebs = {}
    for o in works:
        if o.get("celeb"):
            celebs.setdefault(o["celeb"], []).append(o["key"])
    celeb_list = [{"name": n, "works": ks} for n, ks in sorted(celebs.items(), key=lambda kv: -len(kv[1]))]

    by_type = {t: sum(t in o["types"] for o in works) for t in C.TYPES}
    years = [o["year"] for o in works if o["year"]]
    as_of = dt.date.fromtimestamp(os.path.getmtime(YT_JSON)).isoformat()
    stats = {
        "works": len(works), "live": sum(o["live"] for o in works),
        "brands": len({o["brand"] for o in works}), "byType": by_type,
        "celebs": len(celeb_list), "yearFrom": min(years), "yearTo": max(years),
        "asOf": as_of,  # per-work YouTube views were fetched on this date
    }

    key_ok = {o["key"] for o in works}
    intents = []
    for it in INTENTS:
        hits = [o for o in works if o["live"] and (set(it["types"]) & set(o["types"]) or set(it["roles"]) & set(o["roles"]))]
        hits.sort(key=rank)
        intents.append({**it, "count": len(hits), "picks": [o["key"] for o in hits[:4]]})

    slugs = {i["slug"] for i in images}
    p = SITE["picks"]
    role_imgs = [s for v in SITE["roleImages"].values() for s in v]
    for s in [p["hero"], p["compFront"], p["handLead"], *p["profile"], *p["compBack"], *role_imgs]:
        if s not in slugs:
            problems.append(f"picks: {s} is not an image slug")
    for c in celeb_list:
        for k in c["works"]:
            assert k in key_ok

    site = {**SITE, "hero": man["hero"], "celebs": celeb_list, "stats": stats, "setNotes": SET_NOTES}
    labels = {"types": C.TYPES, "ind": C.IND, "roles": C.ROLES, "sets": SET_LABELS, "intents": intents}

    def js(name, value, rows=False):
        if rows:
            body = ",\n".join(json.dumps(v, ensure_ascii=False, separators=(",", ":")) for v in value)
            return f"window.{name} = [\n{body}\n];\n"
        return f"window.{name} = {json.dumps(value, ensure_ascii=False, indent=1)};\n"

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* Generated by _tools/build_data.py. Edit the sources there, not this file. */\n")
        f.write(js("SITE", site))
        f.write(js("LABELS", labels))
        f.write(js("WORKS", works, rows=True))
        f.write(js("IMAGES", images, rows=True))

    inject_html(site, works)

    print(f"wrote {os.path.relpath(OUT, ROOT)}  {os.path.getsize(OUT) // 1024} KB")
    print(f"works {len(works)} (live {stats['live']}), images {len(images)}, celebs {len(celeb_list)}")
    print("by type", by_type)
    print(f"years {stats['yearFrom']}–{stats['yearTo']}, YouTube data as of {as_of}")
    print("year from YouTube:", [o["key"] for o in works if o["yearSrc"] == "yt"])
    print("no year:", [o["key"] for o in works if not o["year"]])
    from collections import Counter
    print("thumbs", Counter(o["thumb"] for o in works if o.get("thumb")))
    for it in intents:
        print(f"intent {it['id']}: {it['count']} works, picks {it['picks']}")
    for w in C.WORKS:
        if w.get("check"):
            print(f"to verify (not published): {w['key']}: {w['check']}")
    if problems:
        print("PROBLEMS:")
        for line in problems:
            print("  " + line)
    return not problems


def _esc(s):
    return (str(s if s is not None else "").replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _replace_block(text, name, body):
    start, end = f"<!-- build:{name} -->", f"<!-- /build:{name} -->"
    i, j = text.index(start) + len(start), text.index(end)
    return text[:i] + "\n" + body + "\n" + text[j:]


def inject_html(site, works):
    """Write share meta tags and a no-JS profile + works list into index.html."""
    st = site["stats"]
    url = (site.get("url") or "").rstrip("/")
    roles = "・".join(site["roles"])
    title = f"{site['name']} {site['nameEn']}｜{roles}"
    desc = (f"{st['works']} 件作品紀錄、{st['brands']} 個合作品牌、{st['celebs']} 位藝人手部替身。"
            "Showreel、作品庫、Comp Card 一站看完。")
    og_img = f"{url}/og.jpg" if url else "og.jpg"
    meta = [
        '<meta property="og:type" content="profile">',
        f'<meta property="og:title" content="{_esc(title)}">',
        f'<meta property="og:description" content="{_esc(desc)}">',
        f'<meta property="og:image" content="{_esc(og_img)}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if url:
        meta += [f'<meta property="og:url" content="{_esc(url)}/">', f'<link rel="canonical" href="{_esc(url)}/">']

    c = site["contact"]
    links = []
    if c.get("email"):
        links.append(f'<a href="mailto:{_esc(c["email"])}">{_esc(c["email"])}</a>')
    if c.get("instagram"):
        links.append(f'<a href="{_esc(c["instagram"]["url"])}">Instagram @{_esc(c["instagram"]["handle"])}</a>')
    if c.get("facebook"):
        links.append(f'<a href="{_esc(c["facebook"]["url"])}">Facebook</a>')
    links.append('<a href="comp.html">Comp Card</a>')

    rows = sorted(works, key=lambda o: (-(o["year"] or 0), o["brand"]))
    items = []
    for o in rows:
        kinds = "・".join(C.TYPES[t] for t in o["types"])
        link = f' <a href="https://www.youtube.com/watch?v={_esc(o["yt"])}">觀看</a>' if o.get("yt") and o.get("live") else ""
        items.append(f'<li>{_esc(o["year"] or "年份未標")}｜{_esc(o["brand"])}｜{_esc(o["title"])}（{_esc(kinds)}）{link}</li>')

    static = "\n".join([
        '<noscript><section class="static wrap" aria-label="網站文字版">',
        f'<h2>{_esc(site["name"])} {_esc(site["nameEn"])}</h2>',
        f'<p>{_esc(roles)}｜{_esc(site["profile"].get("base", ""))}</p>',
        *[f"<p>{_esc(t)}</p>" for t in site["bio"]],
        f'<p>{"・".join(links)}</p>',
        f'<h3>作品紀錄（{len(rows)} 件，依年份排列）</h3>',
        "<ul>", *items, "</ul>",
        "</section></noscript>",
    ])

    with open(INDEX, encoding="utf-8") as f:
        text = f.read()
    text = _replace_block(text, "meta", "\n".join(meta))
    text = _replace_block(text, "static", static)
    with open(INDEX, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recheck", action="store_true", help="ignore thumbs.json and HEAD-check again")
    sys.exit(0 if build(ap.parse_args().recheck) else 1)
