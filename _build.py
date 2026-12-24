#!/usr/bin/env python3
"""Build the site: each _src/<page>.html holds one <section data-l=…> per language;
this writes one page per language (English at the root, the others under /pt/, /es/, /fr/),
plus sitemap.xml and llms.txt. Run `python3 _build.py`, then push, then `python3 _indexnow.py`."""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "/plantar-fit/"
SITE = "https://mjoselli.github.io" + BASE
STORE = "https://apps.apple.com/app/id6836380611"
APP_ID = "6836380611"
PAGES = ["index", "foot-scan-stl", "tutorial", "support", "privacy"]
LANGS = {"en": "", "pt": "pt/", "es": "es/", "fr": "fr/"}
HTML_LANG = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr"}
NAMES = {"en": "English", "pt": "Português", "es": "Español", "fr": "Français"}
POSTURAL = {"en": "https://mjoselli.github.io/postural-fit/", "pt": "https://mjoselli.github.io/postural-fit/pt/",
            "es": "https://mjoselli.github.io/postural-fit/es/", "fr": "https://mjoselli.github.io/postural-fit/fr/"}
T = {
    "en": {"store": "Download on the App Store", "guide": "Scan a foot to STL", "tutorial": "How to scan", "support": "Support",
           "privacy": "Privacy Policy", "family": "From the makers of <a href=\"{}\">postural.fit</a>, posture assessment from photos."},
    "pt": {"store": "Baixar na App Store", "guide": "Escanear o pé em STL", "tutorial": "Como escanear", "support": "Suporte",
           "privacy": "Política de Privacidade", "family": "Dos criadores do <a href=\"{}\">postural.fit</a>, avaliação postural por fotos."},
    "es": {"store": "Descargar en el App Store", "guide": "Escanear el pie en STL", "tutorial": "Cómo escanear", "support": "Soporte",
           "privacy": "Política de privacidad", "family": "De los creadores de <a href=\"{}\">postural.fit</a>, evaluación postural con fotos."},
    "fr": {"store": "Télécharger dans l'App Store", "guide": "Numériser un pied en STL", "tutorial": "Comment numériser", "support": "Assistance",
           "privacy": "Politique de confidentialité", "family": "Par les créateurs de <a href=\"{}\">postural.fit</a>, l'évaluation posturale par photos."},
}


def path(lang, page):
    return LANGS[lang] + ("" if page == "index" else page + "/")


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def describe(body):
    p = next(text(m) for m in re.findall(r"<p(?: class=\"lead\")?>(.*?)</p>", body, re.S) if text(m))
    return p if len(p) <= 160 else p[:157].rsplit(" ", 1)[0] + "…"


def links(body, lang):
    # ../support/#pt, tutorial/#en, ../#es → the page in that language
    def to(m):
        return f'href="{BASE}{path(m[2], m[1] or "index")}"'
    return re.sub(r'href="(?:\.\./)*(?:([a-z-]+)/)?#(en|pt|es|fr)"', to, body)


def page_html(lang, page, body):
    t = T[lang]
    h1 = text(re.search(r"<h1>(.*?)</h1>", body, re.S)[1])
    title = h1 + " · plantar.fit"
    desc = describe(body)
    url = SITE + path(lang, page)
    alt = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{SITE + path(l, page)}">\n' for l in LANGS)
    alt += f'<link rel="alternate" hreflang="x-default" href="{SITE + path("en", page)}">\n'
    nav = "".join(f'<a href="{BASE + path(l, page)}" hreflang="{HTML_LANG[l]}"' + (' aria-current="true"' if l == lang else "")
                  + f">{NAMES[l]}</a>" for l in LANGS)
    ld = ""
    if page == "index":
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "MobileApplication", "name": "plantar.fit",
            "operatingSystem": "iOS 18", "applicationCategory": "MedicalApplication", "description": desc,
            "url": url, "downloadUrl": STORE, "inLanguage": HTML_LANG[lang], "image": SITE + "icon.png",
            "screenshot": [f"{SITE}img/shot-{lang}-{i}.webp" for i in range(1, 6)],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}, ensure_ascii=False) + "</script>\n"
    old = ""  # old links like privacy/#pt (in the App Store listing) land on the English page: send them on
    if lang == "en":
        old = ('<script>var h=location.hash.slice(1);if(/^(pt|es|fr)$/.test(h))location.replace("'
               + BASE + '"+h+"/' + ("" if page == "index" else page + "/") + '")</script>\n')
    foot = " · ".join(f'<a href="{BASE + path(lang, p)}">{t[k]}</a>'
                      for p, k in [("foot-scan-stl", "guide"), ("tutorial", "tutorial"), ("support", "support"), ("privacy", "privacy")])
    return f"""<!doctype html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<link rel="canonical" href="{url}">
{alt}<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}img/og-{lang}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE}icon.png">
<link rel="apple-touch-icon" href="{BASE}apple-touch-icon.png">
<link rel="stylesheet" href="{BASE}style.css">
{old}{ld}</head>
<body>
<main class="{page}">
<header>
  <a class="mark" href="{BASE + path(lang, 'index')}"><img src="{BASE}icon.png" alt="" width="28" height="28">plantar<span>.fit</span></a>
  <nav aria-label="Language">{nav}</nav>
</header>
{links(body, lang)}
<footer>
<p><a class="store" href="{STORE}">{t['store']}</a></p>
<p>{foot}</p>
<p class="meta">{t['family'].format(POSTURAL[lang])}</p>
</footer>
</main>
</body>
</html>
"""


urls = []
for page in PAGES:
    src = (ROOT / "_src" / f"{page}.html").read_text()
    for m in re.finditer(r'(<section lang="[^"]+" data-l="(\w+)">.*?</section>)', src, re.S):
        lang, body = m[2], m[1]
        out = ROOT / path(lang, page) / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page_html(lang, page, body))
        urls.append(SITE + path(lang, page))

(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
(ROOT / "llms.txt").write_text(f"""# plantar.fit

> iPhone app that scans the sole of the foot with the Face ID (TrueDepth) camera and exports a 3D file in millimetres
> (STL, PLY or OBJ) for custom insole design and 3D printing. iPhone with Face ID, iOS 18 or later. Scans stay on the iPhone.
> Scanning is free; the first 3 exports are free. App Store: {STORE}

## Pages
""" + "".join(f"- {u}\n" for u in urls))
missing = {m for f in ROOT.rglob("index.html") if "_src" not in f.parts
           for m in re.findall(BASE + r"((?:img|video)/[\w.-]+)", f.read_text()) if not (ROOT / m).exists()}
assert not missing, missing
assert len(urls) == len(PAGES) * len(LANGS), len(urls)
print(len(urls), "pages")
