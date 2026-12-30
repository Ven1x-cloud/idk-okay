# ⚛️ Uranium — Tier-3 AI-agent voor je laptop

Een AI die écht je laptop kan besturen: muis, toetsenbord, en **jij ziet het gebeuren** als een gekleurde cursor met naamlabel. Jij houdt de sleutels: elke bevoegdheid vraagt om toestemming (met timer), en de AI kan nooit bij z'n eigen machtegingen. Inspiratie: **Open Ultron** — een morphende orb en een eigen cursor die je PC besturing.

**Échte desktop-app** — opgebouwd in **pure Python + tkinter** (**géén website, géén browser**). Bij eerste start assembly de app zichzelf (Ollama + model) en toont het **hexagon-laadscherm** (orb + stippen + laadbalk). De `.exe` opent **geen terminal-venster**.

📖 Volledig ontwerp: [`docs/ONTWERP.md`](docs/ONTWERP.md)

## Snelstart

**Direct starten** (met Python):
```bat
python uranium.py        :: Windows
```
```bash
python3 uranium.py      # Linux
```
**De app regelt alles zelf bij eerste start** — je hoeft niks handmatig te installeren:
- maakt een **virtuele omgeving** (`.venv`) + installeert de afhankelijkheden,
- haalt **Ollama + het model** op (splash toont de progress),
- maakt een **bureaublad-shortcut** met het orb-icoon,
- en start dan de GUI (laadscherm → 3-kolom-app).

## Cross-platform: Windows én Linux

De app is **één code-base** (pure Python/tkinter) en draait op **Windows én Linux**
(macOS volgt). Op Linux heeft de AI échte muis/toetsenbord-injectie (pynput-X11);
de transparante **overlay-cursor** is Windows-only.

**Starten via het launcher-script** (zoekt zelf de repo-root):
- **Windows:** dubbelklik `release\windows\build.bat` (of `build.bat` in een terminal)
- **Linux:** `chmod +x release/linux/build.sh && ./release/linux/build.sh`

Beide launchers starten `python uranium.py` — de app zelf zet de omgeving op.
> Let op: PyInstaller bouwt **platform-specifiek** — bouw de Linux-binary op Linux,
> de `.exe` op Windows. Beide komen uit dezezelfde code-base.

## Snelstart (Windows)

1. **Python 3.11+** installeren: https://python.org (⚠️ vink "Add to PATH" aan)
2. **App starten** — Ollama en het model installeren zich **automatisch** bij eerste start:
   ```bat
   run.bat
   ```
   Je ziet alleen een status: "Ollama installeren…" → "model downloaden…" → "klaar".
   De app installeert Ollama stil (geen admin, geen entree) en downloadt het lokale
   model (eenmalig ~3,3 GB). Je hoeft niks te installeren.
   > Handmatig: https://ollama.com → `ollama pull qwen3.5:4b` (zie docs/ONTWERP.md §6).
4. Er opent een **eigen app-venster** (geen browser-tabs, geen adresbalk). Lukt dat niet, dan opent je browser op `http://127.0.0.1:8765` — zelfde ding.

### Zonder model testen (mock-modus)
```powershell
$env:MOCK_LLM="1"; python run.py
```
Dan tekent de AI een vierkantje met z'n cursor zonder dat Ollama nodig is — handig om de UI en toestemmings-flow te testen.

## Hoe het werkt

| Onderdeel | Wat het doet |
|---|---|
| **Chat** | Jij geeft opdrachten, AI antwoordt + actie-feed |
| **AI-cursor** | Gekleurde cursor + naamlabel (instelbaar) die z'n eigen "muis" heeft, met live-status (*denkt · beweegt · typt · praat · BEVROREN*) |
| **Mist-achtergrond** | Zwarte achtergrond met dunne lijnen in langzaam bewegende geel/donkergroen gloed; de lijnen reageren op wat de AI doet |
| **Orb (morphend bolletje)** | Een morphende orb in de sidebar — rustig kneut, vouwt samen bij denken, draait als gyroscoop tijdens werk, spreekt en flikkert op fout. Later te vervangen |
| **Dual-motor** | 💻 *Lokaal* (Ollama, offline) of ☁️ *Claude* (cloud, snel + slim) — in de sidebar te wisselen |
| **Machtegingen** | Switches: uit / vragen / aan. Bij "vragen" krijg je een kaart: *Toestaan 1 min · 5 min · Weiger* |
| **Paniek** | 🔴-knop in de app bevriest alles direct (+ hotkey) |
| **Systeem** | RAM-stand + grootste verbruikers beëindigen |
| **Audit-log** | Elke actie wordt vastgelegd (append-only) |
| **Laadscherm** | 6-hoekig hexagon met een **vloeistof** die beweegt: tool *N* → hoek *N*, antwoord → midden, fout → midden + trillen + rood. Randen: geel/groen-combinatie. Bij het laden draait de vloeistof 1→2→3→4→5→6, met laadbalk + statustekst |

## Laadscherm: orb + hexagon + stippen

In plaats van een saaie cmd toont de app een **hexagon-laadscherm**:
- **Logo:** de **orb** (het morphende 3D-achtige bolletje, hetzelfde als boven de chat).
- **Hexagon:** 6 **hoek-punten** verbonden door **grijze lijnen**.
- **Stippen** (in plaats van vloeistof): bewegende dots die meebewegen met de AI.

**De regels van de stippen:**
- **Laadende** → stippen draaien met **stagger-delay** in een cirkel (meer ruimte
  aan het begin van het rondje, minder aan het einde = bunching).
- **AI idle** → stippen draaien **zonder delay**, hoek naar hoek in een cirkel.
- **AI denkt** → alle stippen naar het **midden**.
- **Tool *N*** → stippen naar **hoek *N***.
- **Fout** → stippen naar midden, **hexagon trilt**, app gaat **rood**.

**Tijdens het laden:** laadbalk + statustekst van wat er geload wordt — bijv.
de eerste keer: **“Setting up for the first time”**, dan “Ollama installeren…”,
“Model downloaden…”, “Klaar”. Zodra de AI klaar is gaat het laadscherm dicht en
opent de app.

## Veiligheid (belangrijk)

- Standaard staat **alles op "vragen"** — er gebeurt niets zonder jouw klik.
- De AI heeft **geen tool** om z'n eigen machtegingen te wijzigen (architectuur, geen prompt).
- Het model draait lokaal op `127.0.0.1` — geen cloud.
- ⚠️ Prototype: de web-UI luistert op alle interfaces zodat de preview werkt. **Niet blootstellen aan internet** — pas na fase 5 (token + TLS) komt er iets publieks.

## Twee motoren: lokaal of Claude-cloud

In de sidebar (🧠 Motor) kies je de modus:

- 💻 **Lokaal (standaard)** — Ollama op je laptop. Werkt offline, alles blijft op je apparaat, gratis. Op 8 GB is het traag (zie hieronder).
- ☁️ **Claude (cloud)** — veel sneller en slimmer. Vereist een API-sleutel van [console.anthropic.com](https://console.anthropic.com/settings/keys). Alleen in deze modus verstuurt de app je tekst naar Claude; alles draait dan nog steeds via dezelfde machtegingen (de AI kan nog steeds niet zomaar klikken).

Beide motoren gebruiken dezelfde tools, switches en audit-log. Zonder wifi val je gewoon terug op lokaal.

## Snelheid op een 8 GB-laptop (eerlijk)

- **Eerste vraag: 20-60 s** (model moet laden). Daarna: sneller, zolang je binnen 5 minuten weer vraagt (dan blijft het model in geheugen).
- De app laat een ⏳-hint zien als het langer dan 15 s duurt.
- **Te traag?** Sidebar → 🧠 Model → `qwen3:4b` opslaan (kleiner = sneller, minder slim).
- **Grootste speed-up:** als je laptop een losse NVIDIA-GPU heeft, check dat met:
  ```powershell
  Get-CimInstance Win32_VideoController | Select-Object Name
  ```
  Ollama gebruikt die dan automatisch — vaak 5-10× sneller.
- **Nog sneller (zonder GPU):** zet de motor op ☁️ Claude in de sidebar (heeft alleen wifi + sleutel nodig).

## Bekende beperkingen (fase 1)

- Scherm "zien" (screenshot) komt in fase 2.
- Browser-functies (tab → eigen venster), mappen met toestemming en games komen in fases 2–4 (zie docs/ONTWERP.md §11).
- Fysiek is er één muis: de AI pauzeert als jij de muis pakt (jij hebt voorrang).

## Systeemeisen

- **Windows 10/11** (hoofddoel) **of Linux** (Mint/Ubuntu, met desktop + X11)
- 8 GB RAM minimaal · ~3 GB vrij voor het model · GPU optionel (CPU gaat ook)
- Linux: échte muis/toetsenbord via X11; de transparante overlay-cursor is
  Windows-only (op Linux tekent de web-UI de cursor)
