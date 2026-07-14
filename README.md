# Sofia 3 dny — dokumentace

Jednostránková HTML appka (žádný build, žádné závislosti) — cestovní průvodce
na 3denní výlet do Sofie. Otevře se přímo v prohlížeči, funguje offline
kromě odkazů do Google Maps a webfontů.

Soubor: `sofia-3-dny.html` — všechno (HTML/CSS/JS) je v jednom souboru.

## Rychlý start

Stačí otevřít `sofia-3-dny.html` v libovolném prohlížeči (desktop i mobil).
Žádný server, žádný `npm install`. Pokud to Claude Code bude rozšiřovat,
doporučuju při vývoji spustit lokální statický server kvůli fontům/CORS:

```bash
python3 -m http.server 8000
# pak otevřít http://localhost:8000/sofia-3-dny.html
```

## Struktura stránky

```
<div class="cobbles">          ozdobný pruh nahoře (motiv žlutých kostek dláždění)
<header class="hero">          název, podtitulek
<nav id="tabs">                 5 záložek: Den 1 / Den 2 / Den 3 / MHD / Jídlo
<main>
  <section id="den1" class="panel d1">   itinerář dne 1
  <section id="den2" class="panel d2">   itinerář dne 2
  <section id="den3" class="panel d3">   itinerář dne 3 (krátký, kvůli odletu)
  <section id="mhd"  class="panel">      tarify a info o MHD
  <section id="jidlo" class="panel">     tipy na jídlo mimo turistické pasti
<footer>                        tlačítko reset
<script>                        veškerá logika (přepínání záložek, checkboxy, localStorage)
```

Panel = jedna záložka. Vidět je vždy jen ten s třídou `.panel.active`,
ostatní mají `display:none`. Přepínání řeší JS na konci souboru.

## Design systém (CSS proměnné v `:root`)

| Proměnná | Použití |
|---|---|
| `--ink` | tmavý text, pozadí hero/footeru |
| `--paper` | základní pozadí stránky |
| `--paper-dark` | jemně tmavší pozadí (tagy, chipy) |
| `--gold` / `--pine` / `--brick` | tři akcentní barvy — **každý den má svou**: Den 1 = gold, Den 2 = pine (borovice/hory), Den 3 = brick (cihla) |
| `--card` | pozadí karet (jídlo, fare-card, note-box textu) |
| `--muted` | podtext, popisky |
| `--line-w` | šířka svislé "linky" v itineráři (metro styl) |

Fonty: **Fraunces** (nadpisy, serif), **IBM Plex Sans** (běžný text),
**IBM Plex Mono** (časy, čísla, MHD tarify — cokoliv "datového").
Načítají se z Google Fonts CDN — pokud appka poběží offline/bez internetu,
spadne na systémový fallback definovaný v `font-family`.

## Vizuální motiv itineráře — "linka metra"

Nejdůležitější designový koncept: každý den je vykreslený jako **linka
metra** — svislá barevná čára (`.line::before`) se zastávkami (`.stop`).
Barva čáry = barva dne (gold/pine/brick). Tohle přímo odkazuje na sekci MHD.

Když rozšiřuješ itinerář (přidáváš/odebíráš zastávky), stačí duplikovat
blok `.stop` — nic jiného se nepočítá dynamicky, vše je ručně napsané HTML.

```html
<div class="stop">
  <label class="check-wrap"><input type="checkbox" class="visit-check" data-id="d1-12"></label>
  <div class="stop-time">20:30</div>
  <h3>Název místa<span class="tag">volitelný štítek</span></h3>
  <p>Krátký popis.</p>
  <a class="maplink" href="https://www.google.com/maps/place/?q=place_id:XXXXXXXX" target="_blank">otevřít v mapách →</a>
</div>
```

**Důležité:** `data-id` musí být unikátní v rámci celé stránky (formát
`d1-N`, `d2-N`, `d3-N` pro itinerář, `f-N` pro jídlo) — podle něj se
ukládá stav "navštíveno" a počítá progress badge.

## Checkbox "navštíveno" — jak to funguje

- Každá zastávka/restaurace má `<input type="checkbox">` obalený v
  `<label class="check-wrap">` (itinerář) nebo `check-wrap-card` (jídlo).
- **Proč label, ne samotný input:** input má `pointer-events:none` a je
  vizuálně jen 19×19 px kolečko — moc malé na spolehlivý klik/tap.
  Label okolo je neviditelný, ale 28×28 px, takže drží celé klikací pole
  a prohlížeč sám přeposílá klik na checkbox uvnitř (standardní chování
  `<label>` + asociovaný `<input>`).
- Stav se čte/zapisuje přes `data-id` atribut, ne přes pořadí v DOM —
  takže je bezpečné přidávat/mazat/přesouvat zastávky, jen ať má každá
  vlastní neopakující se `data-id`.

## Ukládání stavu — `localStorage`

```js
const STORE_KEY = 'sofia-visited-v1';
```

Stav je `{ "d1-1": true, "d1-2": false, ... }`, uložený jako JSON string
pod jedním klíčem v `localStorage`. Načte se při startu (`loadVisited()`),
uloží po každém kliknutí (`saveVisited()`), reset smaže vše (tlačítko
"vymazat odškrtnuté" ve footeru).

⚠️ **Pozor při vývoji v Claude Code / preview:** pokud budeš appku
zobrazovat přes Claude.ai artifact preview (ne jako stažený soubor
otevřený přímo v prohlížeči), `localStorage` tam **nefunguje** (sandbox
to blokuje). Pro reálné použití (stažený soubor v mobilu) je to ale
správné a jediné řešení — žádný server, žádný účet, appka je čistě
klientská. Pokud bys chtěl sdílet stav mezi zařízeními, bylo by potřeba
přidat vlastní backend (mimo rozsah tohohle jednoduchého souboru).

## Progress badge

`updateProgress()` pro každý den spočítá poměr zaškrtnutých `.visit-check`
uvnitř `.d1` / `.d2` / `.d3` a zapíše text do `<div class="progress-pill"
id="d1-progress">`. Počet zastávek se počítá dynamicky
(`querySelectorAll(...).length`), takže při přidání/odebrání zastávky
**není potřeba** nikde ručně měnit "0/11" — přepíše se samo po prvním
načtení/kliknutí. Statický text v HTML (`0/11 navštíveno`) je jen
placeholder pro okamžik před tím, než se spustí JS.

## Odkazy do Google Maps

Dva formáty používané v souboru:

```
https://www.google.com/maps/place/?q=place_id:CHIJXXXXXXXX   (přesné místo, má place_id)
https://www.google.com/maps/search/Nazev+Mista               (fulltextové hledání, když place_id nemám)
```

`place_id` jsem získával přes Google Places API (places_search tool);
pokud budeš přidávat nová místa v Claude Code bez přístupu k tomu
nástroji, nejjednodušší je použít fulltextový formát `.../maps/search/...`
— funguje vždy, jen není tak přesný jako konkrétní `place_id`.

## Sekce MHD a Jídlo

Statický obsah, žádná zvláštní logika — `fare-grid` (dlaždice s cenami),
`steps` (očíslovaný postup jak platit), `metro-legend` (barvy linek),
`food-grid` + `food-card` (karty restaurací, stejný checkbox systém jako
itinerář, jen jiná CSS třída `visit-check-card`).

## Známá omezení / nápady na rozšíření

- **Žádná perzistence napříč zařízeními** — `localStorage` je per prohlížeč/telefon.
- **Žádný build systém** — vše ručně v jednom HTML souboru; při větším
  rozšiřování (víc dní, víc měst) by možná stálo za to rozdělit do
  víc souborů nebo na data (JSON) + šablonu, ale pro 3denní výlet je
  jeden soubor jednodušší na sdílení (stačí poslat 1 .html přílohu).
- **Žádné offline mapy** — odkazy vedou na Google Maps web, appka needeluje
  vlastní mapu ani needeluje trasy mezi zastávkami.
- Možná rozšíření: počasí (fetch z veřejného API), sdílený/exportovatelný
  itinerář (URL s zakódovaným stavem), tmavý režim, drag-and-drop
  přeuspořádání zastávek, víc měst/výletů v jedné appce s vlastní navigací.
