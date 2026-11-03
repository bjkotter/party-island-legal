# Party Island: juridische pagina's

Statische website met het privacybeleid van de Party Island-app. Geen tracking, cookies, advertenties, externe fonts of JavaScript. Bevat geen app-broncode.

- `index.html`: startpagina
- `privacy/index.html`: het privacybeleid (Nederlands), volledig als HTML-tekst
- `privacy-policy-nl.md`: de juridische brontekst; de webpagina wordt hieruit gebouwd
- `style.css`: opmaak (alleen systeemlettertypen)
- `tools/build.py`: bouwt de pagina's uit de Markdown en controleert dat HTML en Markdown inhoudelijk gelijk zijn

## De tekst aanpassen
1. Pas `privacy-policy-nl.md` aan (en werk de datum bij "Laatst bijgewerkt" bij).
2. Draai `python3 tools/build.py --check`. Dat vereist alleen Python 3 en geeft een foutmelding als HTML en Markdown afwijken.
3. Commit en push: GitHub Pages publiceert de nieuwe versie vanzelf.

## Een Engelse versie toevoegen
1. Zet de vertaling in `privacy-policy-en.md` (zelfde opbouw: `#`, `##` met nummers, `###`).
2. Voeg in `tools/build.py` onder `LANGS` een blok `"en"` toe (kopieer het `"nl"`-blok) met `"md": "privacy-policy-en.md"`, `"out": "privacy/en/index.html"`, `"css": "../../style.css"`, `"home": "../../"`, `"html_lang": "en"` en Engelse teksten.
3. Draai `python3 tools/build.py --check` en link beide talen vanaf `index.html`.

## Adres na publicatie
`https://bjkotter.github.io/party-island-legal/privacy/` zodra GitHub Pages is ingeschakeld voor de `main`-branch (map `/`). Controleer het adres altijd in een browser voordat je het gebruikt.
