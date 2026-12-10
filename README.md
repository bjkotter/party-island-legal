# Party Island: juridische pagina's

Statische website met het privacybeleid van de Party Island-app, in het Nederlands en het Engels. Geen tracking, cookies, advertenties, externe fonts of externe scripts. Bevat geen app-broncode.

- `index.html`: startpagina, met links naar beide talen
- `privacy/index.html`: het privacybeleid in het Nederlands (het adres dat de app en de appstores gebruiken)
- `privacy/en/index.html`: het privacybeleid in het Engels
- `privacy-policy-nl.md` en `privacy-policy-en.md`: de juridische bronteksten; de webpagina's worden hieruit gebouwd
- `style.css`: opmaak (alleen systeemlettertypen)
- `tools/build.py`: bouwt de pagina's uit de Markdown en controleert de inhoud

## Taalkeuze
- `/privacy/` zonder taalparameter: Nederlands als de eerste taal van de browser Nederlands is, anders Engels (doorverwijzing naar `/privacy/en/`).
- `/privacy/?lang=nl`: altijd Nederlands. `/privacy/?lang=en`: altijd Engels.
- `/privacy/en/`: altijd Engels; `/privacy/en/?lang=nl` gaat naar Nederlands.
- Bovenaan elke pagina staat de taalkeuze **Nederlands | English**. Een klik daarop is een expliciete keuze en gaat voor de browsertaal.
- Dit doet een klein inline script in `<head>`. Het gebruikt geen cookies en slaat niets op. Zonder JavaScript is `/privacy/` Nederlands en is de Engelse versie bereikbaar via de taalkeuze.

## De tekst aanpassen
1. Pas `privacy-policy-nl.md` aan en verwerk dezelfde wijziging in `privacy-policy-en.md`. Werk in beide de datum bij ("Laatst bijgewerkt" / "Last updated").
2. Draai `python3 tools/build.py --check`. Dat vereist alleen Python 3. Het geeft een foutmelding als HTML en Markdown afwijken, of als de Nederlandse en Engelse tekst niet even veel hoofdstukken, subkoppen, lijstpunten, alinea's, links en e-mailadressen hebben.
3. Commit en push: GitHub Pages publiceert de nieuwe versie vanzelf.

## Adres
`https://bjkotter.github.io/party-island-legal/privacy/` (GitHub Pages, `main`-branch, map `/`). Engelse versie: `https://bjkotter.github.io/party-island-legal/privacy/en/`. Controleer het adres altijd in een browser voordat je het gebruikt.
