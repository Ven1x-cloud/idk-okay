# 🖱️ AI-muis — Tier-3 AI-agent voor je laptop (prototype)

Een AI die écht je laptop kan besturen: muis, toetsenbord, en **jij ziet het gebeuren** als een gekleurde cursor met naamlabel. Jij houdt de sleutels: elke bevoegdheid vraagt om toestemming (met timer), en de AI kan nooit bij z'n eigen machtegingen.

📖 Volledig ontwerp: [`docs/ONTWERP.md`](docs/ONTWERP.md)

## Snelstart (Windows)

1. **Python 3.11+** installeren: https://python.org (⚠️ vink "Add to PATH" aan)
2. **Ollama** installeren: https://ollama.com → daarna in PowerShell:
   ```powershell
   ollama pull qwen3:4b
   ```
   (~2,4 GB — klein model voor deze 8 GB-laptop; zie docs/ONTWERP.md §6 voor opties)
3. **Deze app starten:**
   ```bat
   run.bat
   ```
   Of handmatig:
   ```powershell
   pip install -r requirements.txt
   python run.py
   ```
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
| **AI-cursor** | Gekleurde cursor + naamlabel (instelbaar) die z'n eigen "muis" heeft |
| **Machtegingen** | Switches: uit / vragen / aan. Bij "vragen" krijg je een kaart: *Toestaan 1 min · 5 min · Weiger* |
| **Paniek** | 🔴-knop in de app bevriest alles direct |
| **Systeem** | RAM-stand + grootste verbruikers beëindigen |
| **Audit-log** | Elke actie wordt vastgelegd (append-only) |

## Veiligheid (belangrijk)

- Standaard staat **alles op "vragen"** — er gebeurt niets zonder jouw klik.
- De AI heeft **geen tool** om z'n eigen machtegingen te wijzigen (architectuur, geen prompt).
- Het model draait lokaal op `127.0.0.1` — geen cloud.
- ⚠️ Prototype: de web-UI luistert op alle interfaces zodat de preview werkt. **Niet blootstellen aan internet** — pas na fase 5 (token + TLS) komt er iets publieks.

## Snelheid op een 8 GB-laptop (eerlijk)

- **Eerste vraag: 20-60 s** (model moet laden). Daarna: sneller, zolang je binnen 5 minuten weer vraagt (dan blijft het model in geheugen).
- De app laat een ⏳-hint zien als het langer dan 15 s duurt.
- **Te traag?** Sidebar → 🧠 Model → `qwen3:1.7b` opslaan (eerst `ollama pull qwen3:1.7b`). Kleiner = sneller, minder slim.
- **Grootste speed-up:** als je laptop een losse NVIDIA-GPU heeft, check dat met:
  ```powershell
  Get-CimInstance Win32_VideoController | Select-Object Name
  ```
  Ollama gebruikt die dan automatisch — vaak 5-10× sneller.

## Bekende beperkingen (fase 1)

- Scherm "zien" (screenshot) komt in fase 3.
- Globale panic-hotkey (Ctrl+Alt+Shift+Q) volgt; nu de 🔴-knop.
- Fysiek is er één muis: de AI pauzeert als jij de muis pakt (jij hebt voorrang).

## Systeemeisen

- Windows 10/11 (ontwikkeld voor), werkt ook in beperkte modus op Linux/macOS (stub-invoer)
- 8 GB RAM minimaal · ~3 GB vrij voor het model · GPU optionel (CPU gaat ook)
