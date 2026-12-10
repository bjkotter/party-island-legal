#!/usr/bin/env python3
"""Bouwt de statische website uit de Markdown-brontekst. Alleen standaardbibliotheek, geen externe afhankelijkheden.

Gebruik:
    python3 tools/build.py            # bouwt index.html, 404.html, privacy/index.html (NL) en privacy/en/index.html (EN)
    python3 tools/build.py --check    # bouwt en controleert: HTML gelijk aan Markdown, en NL en EN even groot van opbouw

Taalkeuze (zie README.md): /privacy/ is Nederlands, /privacy/en/ is Engels. Een klein inline script kiest bij /privacy/ zonder
taalparameter de taal van de browser (Nederlands bij nl, anders Engels) en volgt ?lang=nl of ?lang=en. Geen cookies, geen opslag.
"""
import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Per taal: bronbestand, uitvoermap en de teksten rond de beleidstekst. Voor Engels hier een blok toevoegen.
LANGS = {
    "nl": {
        "md": "privacy-policy-nl.md",
        "out": "privacy/index.html",
        "css": "../style.css",
        "home": "../",
        "html_lang": "nl",
        "title": "Privacybeleid Party Island",
        "description": "Het privacybeleid van de Party Island-app: welke gegevens de app gebruikt, wat er lokaal wordt opgeslagen en welke keuzes je hebt.",
        "toc": "Inhoud",
        "brand_tag": "Partygames voor vrienden en familie",
        "back": "Naar de startpagina",
        "footer": "Uitgever: PartyIslandNL, Nederland. Privacyvragen: ",
        "email": "partyislandnl@gmail.com",
        "switch_label": "Taal / Language",
        # Links van de taalkeuze, gezien vanuit deze pagina. ?lang=nl is een expliciete keuze: dan geen automatische doorverwijzing.
        "href_nl": "./?lang=nl",
        "href_en": "en/",
        "script": "nl",
    },
    "en": {
        "md": "privacy-policy-en.md",
        "out": "privacy/en/index.html",
        "css": "../../style.css",
        "home": "../../",
        "html_lang": "en",
        "title": "Party Island Privacy Policy",
        "description": "The privacy policy of the Party Island app: which data the app uses, what is stored locally and which choices you have.",
        "toc": "Contents",
        "brand_tag": "Party games for friends and family",
        "back": "Back to the home page",
        "footer": "Publisher: PartyIslandNL, the Netherlands. Privacy questions: ",
        "email": "partyislandnl@gmail.com",
        "switch_label": "Language / Taal",
        "href_nl": "../?lang=nl",
        "href_en": "./",
        "script": "en",
    },
}

SITE = "https://bjkotter.github.io/party-island-legal"

# Taalkeuze zonder cookies of opslag. Staat in <head>, zodat er geen flits van de verkeerde taal is. Zonder JavaScript blijft
# elke pagina gewoon leesbaar en is de andere taal bereikbaar via de taalkeuze bovenaan.
SCRIPTS = {
    # /privacy/: ?lang=nl blijft Nederlands. ?lang=en (of een andere waarde) gaat naar Engels. Zonder parameter: Nederlands als de
    # eerste browsertaal Nederlands is, anders Engels.
    "nl": """<script>
(function () {
  try {
    var m = /[?&]lang=([^&#]*)/i.exec(location.search);
    var lang = m ? decodeURIComponent(m[1]).toLowerCase() : "";
    if (lang === "nl") return;
    if (!lang) {
      var prefs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
      if (String(prefs[0] || "").toLowerCase().slice(0, 2) === "nl") return;
    }
    location.replace("en/" + location.hash);
  } catch (e) {}
})();
</script>""",
    # /privacy/en/: altijd Engels, behalve bij ?lang=nl (dan naar de Nederlandse pagina, als expliciete keuze).
    "en": """<script>
(function () {
  try {
    var m = /[?&]lang=([^&#]*)/i.exec(location.search);
    if (m && decodeURIComponent(m[1]).toLowerCase() === "nl") location.replace("../?lang=nl" + location.hash);
  } catch (e) {}
})();
</script>""",
}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL = re.compile(r"https?://[^\s<>]+")


def inline(text: str) -> str:
    """Markdown-inline naar HTML: eerst escapen, dan vet, links en e-mailadressen."""
    safe = html.escape(text, quote=False)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)

    def url_sub(m):
        u = m.group(0)
        trail = ""
        while u and u[-1] in ".,;:)":
            trail = u[-1] + trail
            u = u[:-1]
        return f'<a href="{u}" rel="noopener noreferrer">{u}</a>{trail}'

    safe = URL.sub(url_sub, safe)
    # e-mailadressen die nog niet in een link staan
    parts = re.split(r"(<a .*?</a>)", safe)
    for i, part in enumerate(parts):
        if not part.startswith("<a "):
            parts[i] = EMAIL.sub(lambda m: f'<a href="mailto:{m.group(0)}">{m.group(0)}</a>', part)
    return "".join(parts)


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "sectie"


def convert(md: str):
    """Geeft (artikel-html, [(id, titel) van de h2-koppen])."""
    out, toc = [], []
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            num = re.match(r"^(\d+)\.", text)
            hid = f"h-{num.group(1)}" if (level == 2 and num) else slug(text)
            if level == 2:
                toc.append((hid, text))
            out.append(f'<h{level} id="{hid}">{inline(text)}</h{level}>')
            i += 1
            continue
        if re.match(r"^- ", line):
            items = []
            while i < len(lines) and re.match(r"^- ", lines[i]):
                items.append(inline(lines[i][2:].strip()))
                i += 1
            out.append("<ul>\n" + "\n".join(f"<li>{x}</li>" for x in items) + "\n</ul>")
            continue
        if re.match(r"^\d+\.\s", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i]):
                items.append(inline(re.sub(r"^\d+\.\s+", "", lines[i]).strip()))
                i += 1
            out.append("<ol>\n" + "\n".join(f"<li>{x}</li>" for x in items) + "\n</ol>")
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3}\s|- |\d+\.\s)", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out), toc


PAGE = """<!doctype html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="{css}">
<link rel="alternate" hreflang="nl" href="{site}/privacy/">
<link rel="alternate" hreflang="en" href="{site}/privacy/en/">
<link rel="alternate" hreflang="x-default" href="{site}/privacy/">
{script_html}
</head>
<body>
<header class="site-header"><div class="inner">
<nav class="lang-switch" aria-label="{switch_label}"><a href="{href_nl}" lang="nl" hreflang="nl"{cur_nl}>Nederlands</a><span aria-hidden="true">|</span><a href="{href_en}" lang="en" hreflang="en"{cur_en}>English</a></nav>
<p class="brand"><a href="{home}">Party Island</a></p>
<p class="tagline">{brand_tag}</p>
</div></header>
<main>
<div class="card">
{toc_html}
<article>
{article}
</article>
</div>
<p><a href="{home}">{back}</a></p>
</main>
<footer class="site-footer">
<p>{footer}<a href="mailto:{email}">{email}</a></p>
</footer>
</body>
</html>
"""

HOME = """<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Party Island</title>
<meta name="description" content="Party Island: partygames voor vrienden en familie. Hier vind je het privacybeleid van de app.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site-header"><div class="inner">
<p class="brand">Party Island</p>
<p class="tagline">Partygames voor vrienden en familie</p>
</div></header>
<main>
<div class="card">
<h2>Welkom bij Party Island</h2>
<p>Party Island is een mobiele app waarmee je samen met vrienden en familie verschillende partygames kunt spelen. Op deze pagina vind je de officiële juridische informatie over de app.</p>
<p><a class="button" href="privacy/?lang=nl" lang="nl">Privacybeleid (Nederlands)</a> <a class="button" href="privacy/en/" lang="en">Privacy policy (English)</a></p>
<p>Vragen over privacy? Mail naar <a href="mailto:partyislandnl@gmail.com">partyislandnl@gmail.com</a>.</p>
</div>
</main>
<footer class="site-footer">
<p>Uitgever: PartyIslandNL, Nederland.</p>
</footer>
</body>
</html>
"""

NOT_FOUND = """<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pagina niet gevonden - Party Island</title>
<link rel="stylesheet" href="/party-island-legal/style.css">
</head>
<body>
<header class="site-header"><div class="inner"><p class="brand">Party Island</p></div></header>
<main><div class="card"><h2>Pagina niet gevonden</h2><p>Deze pagina bestaat niet. Ga naar de <a href="/party-island-legal/">startpagina</a> of het <a href="/party-island-legal/privacy/">privacybeleid</a>.</p></div></main>
</body>
</html>
"""


class TextCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_article = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.in_article = True

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False

    def handle_data(self, data):
        if self.in_article:
            self.parts.append(data)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def md_plain(md: str) -> str:
    """De zichtbare tekst van de Markdown: koppen houden hun nummer, lijstmarkeringen (`- `, `1. `) vallen weg."""
    lines = []
    for line in md.splitlines():
        if re.match(r"^#{1,3}\s+", line):
            lines.append(re.sub(r"^#{1,3}\s+", "", line))
        elif line.startswith("- "):
            lines.append(line[2:])
        elif re.match(r"^\d+\.\s", line):
            lines.append(re.sub(r"^\d+\.\s+", "", line))
        else:
            lines.append(line)
    return norm("\n".join(lines).replace("**", ""))


def build(lang: str) -> dict:
    cfg = LANGS[lang]
    md = (ROOT / cfg["md"]).read_text(encoding="utf-8")
    article, toc = convert(md)
    toc_items = "\n".join(f'<li><a href="#{hid}">{html.escape(re.sub(r"^\d+\.\s*", "", t), quote=False)}</a></li>' for hid, t in toc)
    toc_html = f'<nav class="toc" aria-label="{cfg["toc"]}"><strong>{cfg["toc"]}</strong>\n<ol>\n{toc_items}\n</ol></nav>'
    cur = ' aria-current="page"'
    fields = {k: html.escape(v, quote=True) if k in ("title", "description") else v for k, v in cfg.items() if k not in ("md", "out", "script")}
    page = PAGE.format(
        toc_html=toc_html,
        article=article,
        site=SITE,
        script_html=SCRIPTS[cfg["script"]],
        cur_nl=cur if lang == "nl" else "",
        cur_en=cur if lang == "en" else "",
        **fields,
    )
    out = ROOT / cfg["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return {"md": md, "html": page, "out": out}


def check(lang: str, built: dict) -> None:
    collector = TextCollector()
    collector.feed(built["html"])
    html_text = norm(html.unescape("".join(collector.parts)))
    md_text = md_plain(built["md"])
    if html_text != md_text:
        # eerste verschil tonen
        n = next((i for i, (a, b) in enumerate(zip(html_text, md_text)) if a != b), min(len(html_text), len(md_text)))
        raise SystemExit(f"[{lang}] HTML en Markdown wijken af bij teken {n}:\n  html: ...{html_text[max(0, n - 40):n + 60]}\n  md:   ...{md_text[max(0, n - 40):n + 60]}")
    print(f"[{lang}] HTML en Markdown zijn inhoudelijk gelijk ({len(md_text.split())} woorden).")


def shape(md: str) -> dict:
    """Opbouw van een beleidstekst: aantallen koppen, lijstpunten, alinea's, vetgedrukte delen, links en e-mailadressen."""
    lines = md.splitlines()
    return {
        "hoofdstukken (##)": sum(l.startswith("## ") for l in lines),
        "subkoppen (###)": sum(l.startswith("### ") for l in lines),
        "lijstpunten": sum(l.startswith("- ") for l in lines),
        "genummerde punten": sum(bool(re.match(r"^\d+\.\s", l)) for l in lines),
        "alinea's": sum(1 for l in lines if l.strip() and not re.match(r"^(#|- |\d+\.\s)", l)),
        "vet": md.count("**"),
        "links": len(URL.findall(md)),
        "e-mailadressen": len(EMAIL.findall(md)),
    }


def check_parity(built_by_lang: dict) -> None:
    """De vertalingen moeten even groot zijn van opbouw: zo valt een vergeten alinea, lijstpunt of hoofdstuk direct op."""
    shapes = {lang: shape(b["md"]) for lang, b in built_by_lang.items()}
    base_lang, base = next(iter(shapes.items()))
    for lang, sh in shapes.items():
        diffs = [f"{k}: {base_lang}={base[k]}, {lang}={sh[k]}" for k in base if base[k] != sh[k]]
        if diffs:
            raise SystemExit(f"[{lang}] opbouw wijkt af van [{base_lang}]:\n  " + "\n  ".join(diffs))
    if base["hoofdstukken (##)"] != 15:
        raise SystemExit(f"Verwacht 15 hoofdstukken, gevonden: {base['hoofdstukken (##)']}")
    print("Opbouw van alle talen gelijk:", ", ".join(f"{k} {v}" for k, v in base.items()))


def main() -> None:
    (ROOT / "index.html").write_text(HOME, encoding="utf-8")
    (ROOT / "404.html").write_text(NOT_FOUND, encoding="utf-8")
    built_by_lang = {}
    for lang in LANGS:
        built = build(lang)
        built_by_lang[lang] = built
        if "--check" in sys.argv:
            check(lang, built)
    if "--check" in sys.argv:
        check_parity(built_by_lang)
    print("Klaar: index.html, 404.html en", ", ".join(c["out"] for c in LANGS.values()))


if __name__ == "__main__":
    main()
