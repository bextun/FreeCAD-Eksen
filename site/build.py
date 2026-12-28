"""Builds the web page: one static HTML file per language in site/text, everything it needs beside it.   python3 site/build.py OUT [PICTURES]
English stands at the root, the others in folders of their own (tr/, de/, …). PICTURES is a folder of tools/pictures.sh; without it the pictures in site/img are used."""
import glob
import hashlib
import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EKSEN = os.path.join(ROOT, "freecad", "eksen")
sys.path[:0] = [EKSEN, os.path.join(ROOT, "tools")]
import logo
import presets

URL = "https://bextun.github.io/FreeCAD-Eksen/"
CODE = "https://github.com/bextun/FreeCAD-Eksen"
SETUP = CODE + "/releases/latest/download/FreeCAD-Eksen-Setup.exe"
ORDER = ["en", "tr", "de", "fr", "es", "pt-BR", "it", "pl", "ru", "zh-CN", "ja"]
LOCALE = {"en": "en_US", "tr": "tr_TR", "de": "de_DE", "fr": "fr_FR", "es": "es_ES", "pt-BR": "pt_BR", "it": "it_IT", "pl": "pl_PL", "ru": "ru_RU", "zh-CN": "zh_CN", "ja": "ja_JP"}
PICTURES = ("extrude", "sketch", "fillet", "search", "drawing", "print", "purposes")
e = html.escape
read = lambda *p: open(os.path.join(*p), encoding="utf-8").read()
SUPPORT = json.loads(read(HERE, "support.json"))       # tools/support.py puts the same into the READMEs
VERSION = re.search(r'__version__ = "([^"]+)"', read(EKSEN, "__init__.py"))[1]


# ---------------------------------------------------------------- what the program itself knows
def layouts():
    """Mouse and keys of every program people come from, out of the program's own table."""
    text = read(EKSEN, "layouts.py")
    space = {}
    exec(text[text.index("ALWAYS = "):text.index("# FreeCAD's own mouse styles")], space)
    keys = ["search", "y.sketch", "y.extrude", "PartDesign_Fillet", "PartDesign_Hole", "y.move", "Std_Measure", "Sketcher_Dimension", "Std_ViewFitAll", "y.home", "y.visible"]
    out = {}
    for id, x in space["LAYOUTS"].items():
        mouse = dict(x.mouse) if id != "freecad" else {"M": "pan", "M+L": "orbit", "Shift+R": "orbit", "Ctrl+R": "pan"}
        found = {}
        for table in (x.solid, x.sketch):
            for k, c in table.items():
                if c in keys and c not in found:
                    found[c] = k
        out[id] = {"mouse": {"R": "ring", **mouse, "L": x.left}, "near": x.forward == "in", "keys": [[c, found[c]] for c in keys if c in found][:9]}
    return out


ICONS = json.loads(read(EKSEN, "data", "icons.json"))


def symbols(names, lines):
    """The icons used on the page, once; their colours follow the theme."""
    def tool(text):
        def colours(m):
            tag = m[0]
            found = re.findall(r' (fill|stroke)="\{(\w+)\}"', tag)
            tag = re.sub(r' (fill|stroke)="\{\w+\}"', "", tag)
            return tag.replace("<" + m[1], f'<{m[1]} class="{" ".join(f"{a[0]}-{c}" for a, c in found)}"', 1) if found else tag
        return re.sub(r"<(\w+)[^>]*>", colours, text)
    return ('<svg hidden><defs>' + "".join(f'<symbol id="t-{n}" viewBox="0 0 24 24">{tool(ICONS["tools"][n])}</symbol>' for n in names)
            + "".join(f'<symbol id="l-{n}" viewBox="0 0 24 24"><path d="{ICONS["lines"][n]}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></symbol>' for n in lines)
            + "".join(f'<symbol id="o-{n}" viewBox="0 0 24 24"><path d="{d}" fill="currentColor"/></symbol>' for n, d in LOGOS.items()) + "</defs></svg>")


def tool(n, size=24, more=""):
    return f'<svg class="i" width="{size}" height="{size}" aria-hidden="true"{more}><use href="#t-{n}"/></svg>'


def line(n, size=20):
    return f'<svg class="i" width="{size}" height="{size}" aria-hidden="true"><use href="#l-{n}"/></svg>'


def system(n, size=20):
    return f'<svg class="i" width="{size}" height="{size}" aria-hidden="true"><use href="#o-{n}"/></svg>'


def colours():
    out = ""
    for dark, where in ((True, ":root"), (False, ":root[data-theme=light]")):
        c, s = (presets.DARK if dark else presets.LIGHT), presets.SEMANTIC[dark]
        flat = {k: v if len(v) == 7 else f"#{v[3:]}{v[1:3]}" for k, v in c.items()}
        flat |= {f"{k}{i}": v for k, t in s.items() for i, v in enumerate(t)} | {"ln_": s["ln"][0], "handle": presets.HANDLE[dark][0], "handle2": presets.HANDLE[dark][1]}
        out += where + "{" + "".join(f"--{k}:{v};" for k, v in flat.items()) + f"color-scheme:{'dark' if dark else 'light'}}}\n"
    names = [f"{k}{i}" for k, t in presets.SEMANTIC[True].items() for i in range(len(t))] + ["ln"]
    return out + "".join(f".f-{n}{{fill:var(--{'ln_' if n == 'ln' else n})}}.s-{n}{{stroke:var(--{'ln_' if n == 'ln' else n})}}" for n in names) + "\n"


# ---------------------------------------------------------------- the page
def picture(t, name, up, cls="", first=False, sizes="(min-width:1100px) 1040px, 94vw", alt=""):
    one = lambda look: (f'<img class="{look} {cls}" src="{up}img/{name}-{look}-1600.webp" srcset="{up}img/{name}-{look}-1000.webp 1000w,{up}img/{name}-{look}-1600.webp 1600w,{up}img/{name}-{look}-3200.webp 3200w" '
                        f'sizes="{sizes}" width="1600" height="888" alt="{e(alt)}" loading="{"eager" if first else "lazy"}" decoding="async">')
    return one("dark") + one("light")


def support(t, up):
    """How to give something to the project; nothing at all as long as site/support.json is empty."""
    if not (SUPPORT["coffee"] or SUPPORT["coins"]):
        return ""
    coffee = f'<p><a class="btn coffee" href="{e(SUPPORT["coffee"])}" rel="noopener">{line("kahve", 21)}{e(t["support_coffee"])}</a></p>' if SUPPORT["coffee"] else ""
    coins = "".join(f'<article id="{c["id"]}"><div class="coin"><img src="{up}img/support/coin-{c["id"]}.svg" alt="" width="34" height="34" loading="lazy"><div><h3>{e(c["name"])}</h3><small>{e(t["support_network"])}: {e(c["network"])}</small></div></div>'
                    f'<img class="qr" src="{up}img/support/qr-{c["id"]}.svg" alt="{e(t["support_qr"])}" width="148" height="148" loading="lazy">'
                    f'<div class="term"><code>{e(c["address"])}</code><button class="copy" type="button">{line("kopya", 17)}<span>{e(t["copy"])}</span></button></div></article>' for c in SUPPORT["coins"])
    return (f'<section class="wide" id="support"><h2>{e(t["support_title"])}</h2><p class="lead">{e(t["support_text"])}</p>{coffee}'
            + (f'<h3 class="sub">{e(t["support_crypto"])}</h3><div class="coins">{coins}</div><p class="small">{e(t["support_warning"])}</p>' if coins else "") + f'<p class="small">{e(t["support_gift"])}</p></section>')


def page(lang, texts):
    t = texts[lang]
    up = "" if lang == "en" else "../"
    here = URL + ("" if lang == "en" else lang + "/")
    names = ", ".join(texts[x]["language"] for x in ORDER if x in texts)
    faq = [(q, a.replace("LANGUAGES", names)) for q, a in t["faq"]]
    ways = {k: v["mouse"] for k, v in LAY.items()}
    data = {k: t[k] for k in ("steps", "ring", "ring_help", "cube", "search", "search_none", "mm", "height", "layouts", "ways", "does", "buttons", "commands", "copied", "copy", "keys_of")}
    data |= {"lay": LAY, "up": up, "sections": [["features", t["nav_features"]], ["compare", t["nav_compare"]], ["switch", t["nav_switch"]], ["install", t["nav_install"]], ["faq", t["nav_faq"]]]}
    ld = [{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "FreeCAD Eksen", "description": t["description"], "url": here, "applicationCategory": "DesignApplication",
           "applicationSubCategory": "CAD", "operatingSystem": "Windows 10, Windows 11, macOS 11 or newer, Linux", "softwareVersion": VERSION, "inLanguage": [x for x in ORDER if x in texts],
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "downloadUrl": CODE + "/releases/latest", "screenshot": URL + "img/extrude-dark-1600.webp", "license": CODE + "/blob/main/LICENSE"},
          {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    alts = "".join(f'<link rel="alternate" hreflang="{x}" href="{URL}{"" if x == "en" else x + "/"}">' for x in ORDER if x in texts) + f'<link rel="alternate" hreflang="x-default" href="{URL}">'
    langs = "".join(f'<option value="{up}{"" if x == "en" else x + "/"}"{" selected" if x == lang else ""} lang="{x}">{texts[x]["language"]}</option>' for x in ORDER if x in texts)
    kinds = json.loads(read(HERE, "part.json"))
    timeline = "".join(f'<button data-step="{i}" title="{e(n)}" aria-label="{e(n)}">{tool(k["icon"], 24)}</button>' for i, (n, k) in enumerate(zip(t["steps"], kinds)))
    scenes = "".join(f'<section class="scene" data-scene="{i + 1}"><div><h2>{e(s["title"])}</h2><p>{e(s["text"])}</p></div></section>' for i, s in enumerate(t["scenes"]))
    check = "".join(f'<li class="{k}">{line({"ok": "tamam", "warn": "uyari", "info": "bilgi"}[k], 18)}<div><b>{e(a)}</b>{f"<span>{e(b)}</span>" if b else ""}</div></li>' for k, a, b in t["check"])
    groups = {"add": ["uzat", "dondur", "supur", "gecis", "kaburga"], "cut": ["delik", "cep", "kes_supur", "kes_gecis", "kesit"], "mod": ["yuvarla", "pah", "kabuk", "egim", "olcekle_kati"], "ref": ["eskiz", "duzlem", "eksen", "olc", "degisken"]}
    palette = "".join(f'<div class="hue {k}"><h3>{e(n)}</h3><ul>' + "".join(f'<li>{tool(i, 40)}<span>{e(t["tools"][i])}</span></li>' for i in groups[k]) + "</ul></div>" for k, n in t["colours"])
    programs = "".join(f'<button role="tab" data-lay="{k}" aria-selected="{"true" if k == "fusion" else "false"}">{e(n)}</button>' for k, n in t["layouts"].items())
    tabs = "".join(f'<button role="tab" id="tab-{m["id"]}" aria-controls="pane-{m["id"]}" aria-selected="{"false" if i else "true"}">{e(m["name"])}</button>' for i, m in enumerate(t["more"]))
    panes = "".join(f'<div role="tabpanel" id="pane-{m["id"]}" aria-labelledby="tab-{m["id"]}"{" hidden" if i else ""}><p>{e(m["text"])}</p><div class="shot">{picture(t, m["id"], up, alt=m["name"] + ", FreeCAD Eksen")}</div></div>' for i, m in enumerate(t["more"]))
    term = lambda s: f'<div class="term"><code>curl -fsSL {URL}{s}.sh | bash</code><button class="copy" type="button">{line("kopya", 17)}<span>{e(t["copy"])}</span></button></div>'
    steps = "".join(f"<li>{e(s)}" + (f'<div class="term"><code>{CODE}</code><button class="copy" type="button">{line("kopya", 17)}<span>{e(t["copy"])}</span></button></div>' if not i else "") + "</li>" for i, s in enumerate(t["have_steps"]))
    gone = lambda s: f'<details><summary>{e(t["remove"])}</summary><div class="term"><code>curl -fsSL {URL}{s}.sh | bash -s -- remove</code><button class="copy" type="button">{line("kopya", 17)}<span>{e(t["copy"])}</span></button></div></details>'
    gets = f'<a class="btn os" data-get="addon" href="#install" aria-label="{e(t["get_addon"])}" title="{e(t["get_addon"])}">{MARK}{e(t["addon"])}</a>' + "".join(f'<a class="btn os quiet" data-get="{n}" href="{SETUP if n == "windows" else "#install"}" aria-label="{e(t["get_" + n])}" title="{e(t["get_" + n])}">{system(n)}{e(t[n])}</a>' for n in ("windows", "mac", "linux"))
    questions = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)
    script = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<link rel="canonical" href="{here}">{alts}
<meta property="og:type" content="website"><meta property="og:site_name" content="FreeCAD Eksen"><meta property="og:title" content="{e(t["title"])}"><meta property="og:description" content="{e(t["description"])}">
<meta property="og:url" content="{here}"><meta property="og:locale" content="{LOCALE[lang]}"><meta property="og:image" content="{URL}img/social.png"><meta property="og:image:width" content="1280"><meta property="og:image:height" content="640"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}img/eksen.svg" type="image/svg+xml">
<script>document.documentElement.dataset.theme=localStorage.getItem("theme")||(matchMedia("(prefers-color-scheme:light)").matches?"light":"dark")</script>
<link rel="preload" href="{up}fonts/latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}style.css?{STAMP}">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>' for x in ld)}
</head>
<body>
<a class="skip" href="#install">{e(t["skip"])}</a>
{SYMBOLS}
<header class="top"><a class="name" href="#start">{MARK}<b>FreeCAD <i>Eksen</i></b></a>
<nav>{"".join(f'<a href="#{i}">{e(t["nav_" + i])}</a>' for i in ("features", "compare", "switch", "install", "faq"))}</nav>
<div class="tools"><button id="find" type="button" aria-label="{e(t["search"])}">{line("ara", 17)}<kbd>S</kbd></button><label class="lang"><span class="sr">{e(t["choose_language"])}</span><select id="lang">{langs}</select></label>
<button id="theme" type="button" aria-label="{e(t["theme"])}" title="{e(t["theme"])}">{line("gunes", 19)}{line("ay", 19)}</button><a class="btn small" href="#install">{e(t["get"])}</a></div></header>
<main>
<div class="live" id="start">
 <div class="stage" id="stage"><canvas id="view" aria-label="3D"></canvas>
  <div class="still">{picture(t, "extrude", up, first=False, sizes="100vw", alt=t["compare_after"])}</div>
  <div class="cube" id="cube"></div>
  <div class="grip" id="grip" aria-hidden="true"><svg width="34" height="58" viewBox="0 0 34 58"><path d="M17 56V24" stroke-width="4.5" stroke-linecap="round" fill="none"/><path d="M17 3l12.500 23h-25z"/></svg></div>
  <div class="value" id="value"><label><span class="sr">{e(t["height"])}</span><input id="mm" inputmode="decimal" value="24" autocomplete="off"><i>{e(t["mm"])}</i></label><button type="button" id="ok" aria-label="{e(t["done"])}">{line("tamam", 20)}</button></div>
  <label class="knife" id="knife"><span class="sr">{e(t["ring"]["section"])}</span><input type="range" min="-60" max="60" value="0" step="0.5"></label>
  <aside class="check" id="check"><h3>{tool("tabla", 22)}{e(t["scenes"][5]["title"])}</h3><small>{e(t["bed_name"])}</small><ul>{check}</ul></aside>
  <div class="ringmenu" id="ring" hidden></div>
  <div class="line" id="timeline"><button type="button" id="first" aria-label="{e(t["first"])}" title="{e(t["first"])}">{line("basa", 18)}</button><button type="button" id="play" aria-label="{e(t["play"])}" title="{e(t["play"])}">{line("oynat", 18)}</button><button type="button" id="last" aria-label="{e(t["last"])}" title="{e(t["last"])}">{line("sona", 18)}</button><span class="sep"></span><div class="steps">{timeline}</div></div>
 </div>
 <div class="over">
  <section class="scene hero" data-scene="0"><div><h1>{e(t["hero_title"])}</h1><p>{e(t["hero_text"])}</p>
   <div class="go">{gets}</div><p class="small">{e(t["hero_small"])}</p>
   <p class="hint mouse">{e(t["hint_mouse"])}</p><p class="hint touch">{e(t["hint_touch"])}</p></div></section>
  <div id="features"></div>{scenes}
 </div>
</div>

<section class="wide" id="compare"><h2>{e(t["compare_title"])}</h2><p class="lead">{e(t["compare_text"])}</p>
<div class="slider" id="slider" style="--x:50%"><div class="after">{picture(t, "extrude", up, alt=t["compare_after"])}</div><div class="before">{picture(t, "before", up, alt=t["compare_before"])}</div>
<span class="tag l">{e(t["compare_before"])}</span><span class="tag r">{e(t["compare_after"])}</span><input type="range" min="0" max="100" value="50" step="0.1" aria-label="{e(t["compare_slide"])}"><span class="bar"><b>{line("sol", 16)}{line("sag", 16)}</b></span></div></section>

<section class="wide" id="colours"><h2>{e(t["colour_title"])}</h2><p class="lead">{e(t["colour_text"])}</p><div class="hues">{palette}</div></section>

<section class="wide" id="switch"><h2>{e(t["switch_title"])}</h2><p class="lead">{e(t["switch_text"])}</p>
<div class="tabs" role="tablist" id="programs">{programs}</div>
<div class="hands"><div class="pad"><canvas id="try" aria-hidden="true"></canvas><p class="mouse">{e(t["try"])}</p><p class="touch">{e(t["try_touch"])}</p></div><ul class="ways" id="ways"></ul><div class="keys"><h3>{e(t["keys_of"])}</h3><ul id="keys"></ul></div></div></section>

<section class="wide" id="more"><h2>{e(t["more_title"])}</h2><div class="tabs" role="tablist" id="moretabs">{tabs}</div>{panes}</section>

<section class="wide" id="install"><h2>{e(t["install_title"])}</h2><p class="lead">{e(t["install_text"])}</p>
<div class="two">
<article id="addon"><h3>{e(t["have_title"])}</h3><small>{e(t["have_for"])}</small><ol>{steps}</ol><p>{e(t["have_text"])}</p><details><summary>{e(t["remove"])}</summary><p>{e(t["remove_addon"])}</p></details></article>
<article id="program"><h3>{e(t["none_title"])}</h3><small>{e(t["none_for"])}</small><div class="systems">
<details class="sys" name="sys" data-os="windows" open><summary>{system("windows", 21)}<span>{e(t["windows"])}<small>{e(t["windows_for"])}</small></span></summary><div><a class="btn" href="{SETUP}">{line("indir", 18)}{e(t["windows_button"])}</a><p>{e(t["windows_text"])}</p><details><summary>{e(t["remove"])}</summary><p>{e(t["remove_windows"])}</p></details></div></details>
<details class="sys" name="sys" data-os="mac"><summary>{system("mac", 21)}<span>{e(t["mac"])}<small>{e(t["mac_for"])}</small></span></summary><div>{term("mac")}<p>{e(t["terminal_text"])}</p>{gone("mac")}</div></details>
<details class="sys" name="sys" data-os="linux"><summary>{system("linux", 21)}<span>{e(t["linux"])}<small>{e(t["linux_for"])}</small></span></summary><div>{term("linux")}<p>{e(t["terminal_text"])}</p>{gone("linux")}</div></details>
</div></article></div><p class="small">{e(t["update_text"])}</p></section>

<section class="wide faq" id="faq"><h2>{e(t["faq_title"])}</h2>{questions}</section>

{support(t, up)}
</main>
<footer><div class="links"><a href="{CODE}">{e(t["foot_code"])}</a><a href="{CODE}/blob/main/LICENSE">{e(t["foot_licence"])}</a><a href="{CODE}/issues">{e(t["foot_issue"])}</a>{f'<a href="#support">{e(t["support_title"])}</a>' if support(t, up) else ""}<a href="https://www.freecad.org/">{e(t["foot_freecad"])}</a><span>{e(t["foot_version"].format(VERSION))}</span></div><p>{e(t["foot_text"])}</p></footer>
<dialog id="palette"><form method="dialog"><label>{line("ara", 19)}<input id="query" placeholder="{e(t["search"])}" aria-label="{e(t["search"])}" autocomplete="off"></label><ul id="hits"></ul></form></dialog>
<script type="application/json" id="data">{script}</script>
<script type="module" src="{up}page.js?{STAMP}"></script>
</body></html>
"""


def main():
    out, pics = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    if pics:
        os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
        import subprocess
        from concurrent.futures import ThreadPoolExecutor
        jobs = [(os.path.join(pics, look, n + ".png"), n, look) for n in PICTURES for look in ("dark", "light")] + [(os.path.join(pics, f"before-{look}", "before.png"), "before", look) for look in ("dark", "light")]
        with ThreadPoolExecutor(4) as run:
            list(run.map(lambda j: [subprocess.run(["magick", j[0], "-resize", f"{w}x", "-quality", q, "-define", "webp:method=6", os.path.join(HERE, "img", f"{j[1]}-{j[2]}-{w}.webp")], check=True)
                                    for w, q in ((1000, "82"), (1600, "80"), (3200, "72"))], jobs))
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for d in ("img", "fonts"):
        if os.path.isdir(os.path.join(HERE, d)):
            shutil.copytree(os.path.join(HERE, d), os.path.join(out, d))
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
    for f in ("part.bin", "part.json", "stage.js", "page.js"):
        shutil.copy(os.path.join(HERE, f), out)
    for f in ("linux.sh", "mac.sh", "windows.ps1"):
        shutil.copy(os.path.join(ROOT, "install", f), out)
    open(os.path.join(out, "style.css"), "w", encoding="utf-8").write(colours() + read(HERE, "style.css"))
    open(os.path.join(out, "img", "eksen.svg"), "w", encoding="utf-8").write(logo.icon())
    texts = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(HERE, "text", "*.json"))}
    for x, t in texts.items():
        missing = shape(texts["en"]) ^ shape(t)
        if missing:
            sys.exit(f"text/{x}.json does not have the shape of en.json: {sorted(missing)[:5]}")
        folder = out if x == "en" else os.path.join(out, x)
        os.makedirs(folder, exist_ok=True)
        open(os.path.join(folder, "index.html"), "w", encoding="utf-8").write(page(x, texts))
    urls = [URL + ("" if x == "en" else x + "/") for x in ORDER if x in texts]
    open(os.path.join(out, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n")
    open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n")
    open(os.path.join(out, ".nojekyll"), "w").close()
    print("ok:", ", ".join(x for x in ORDER if x in texts), sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs) // 1024, "KB")


def shape(x, at=""):
    if isinstance(x, dict):
        return {p for k, v in x.items() for p in shape(v, f"{at}.{k}")}
    if isinstance(x, list):
        return {p for i, v in enumerate(x) for p in shape(v, f"{at}.{i}")}
    return {at}


LAY = layouts()
STAMP = hashlib.sha256(b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("style.css", "page.js", "stage.js", "part.bin"))).hexdigest()[:8] if os.path.exists(os.path.join(HERE, "page.js")) else ""
MARK = logo.mark(id="mc").replace("<svg ", '<svg class="mark" aria-hidden="true" ', 1).strip()
WANTED = ["eskiz", "uzat", "yuvarla", "ayna", "delik", "kesit", "olc", "tabla", "dondur", "supur", "gecis", "kaburga", "cep", "kes_supur", "kes_gecis", "pah", "kabuk", "egim", "olcekle_kati", "duzlem", "eksen", "degisken"]
LINES = {"ara", "gunes", "ay", "tamam", "sag", "sol", "geri", "ev", "basa", "sona", "oynat", "dur", "uyari", "bilgi"}
EXTRA = {"kopya": "M9 9h11v11H9zM5 15H4V4h11v1", "indir": "M12 4v11M7 11l5 5 5-5M5 20h14", "kahve": "M5 10h12v5a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5zM17 11h1.500a2.500 2.500 0 0 1 0 5H17M9 3v3M13 3v3"}
ICONS["lines"].update(EXTRA)
LOGOS = json.loads(read(HERE, "logos.json"))
ICONS["tools"]["cep"] = ICONS["tools"]["kes"]
SYMBOLS = symbols(WANTED, sorted(LINES | set(EXTRA)))
if __name__ == "__main__":
    main()
