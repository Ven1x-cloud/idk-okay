# 🦙 Alles over Ollama (apart uitgelegd)

> Dit is het enige stuk dat je *één keer* goed moet doorgronden: hoe onze app aan "slimme" antwoorden komt.
> Rest van het project: [`ONTWERP.md`](ONTWERP.md) · snelstart: [`../README.md`](../README.md)
>
> **Update:** je hoeft Ollama *niet* handmatig te installeren — onze app installeert hem
> automatisch stil bij eerste start, plus het model. De commando's hieronder zijn alleen
> voor handmatige controle/aanpassing.

---

## 1. Wat is Ollama?

**Ollama is een gratis programma dat AI-modellen lokaal op jouw computer draait.**

De vergelijking: denk aan Spotify, maar dan voor AI-modellen.
- Spotify = muziek streamen vanaf hun servers → jij luistert
- Ollama = AI-modellen *downloaden naar jouw laptop* → jouw app praat ermee

Zonder Ollama kan onze AI-muis-app **niks slims** — hij kan dan alleen in de ingebouwde demo-modus (mock) een vierkantje tekenen. Met Ollama wordt het echte werk: de AI begrijpt je opdrachten en kiest zelf welke muis-klikken nodig zijn.

**Belangrijk:** Ollama is *geen* onderdeel van onze app en *geen* AI van zichzelf. Het is de motor. Onze app is de auto.

---

## 2. Waarom kunnen we niet zonder? (waar komt "Kimi" dan?)

Jouw plan was Kimi. De harde waarheid (uitgezocht, dec 2026):

| | Kimi K3 (Moonshot) | `qwen3.5:4b` (onze keuze — beste 4B voor apparaat-besturing) |
|---|---|---|
| Grootte | **~594 GB** weights | **~2,4 GB** |
| Nodig | 8× H100 server-GPU's | jouw laptop, ook zonder losse GPU |
| Op jouw 8 GB-laptop | ❌ onmogelijk | ✅ past netjes |

Kimi is een reus van 2,8 biljoen parameters — Moonshot heeft er **geen kleine versie van uitgebracht**, dus lokaal op een laptop kan het simpelweg niet [2](https://blog.buildfastwithai.com/run-kimi-k3-locally). Wat wél kan, en later in de app als schakelaar komt: **Kimi via hun API** (dan betaal je per gebruik en gaat het door het internet — niet lokaal, dus niet je voorkeur). Voor nu: lokaal met Ollama.

---

## 3. Hoe het samenwerkt (architectuur-stukje)

```
Jouw invoer: "teken een vierkantje"
        │
        ▼
┌──────────────────┐   HTTP, alleen op jouw eigen laptop
│  AI-muis app     │ ───────────────► ┌─────────────────────────┐
│  (onze chat,     │  127.0.0.1:11434 │  OLLAMA                 │
│   machtegingen,  │ ◄─────────────── │  └─ qwen3.5:4b (het     │
│   AI-cursor)     │   "ok: move naar │     model, ~2,4 GB in   │
└──────────────────┘    400,300"      │     RAM tijdens gebruik)│
                                      └─────────────────────────┘
```

1. Jij typt een opdracht.
2. Onze app stuurt die (met de lijst beschikbare tools) naar Ollama op **`127.0.0.1:11434`** — dat is "mijn eigen computer", het verlaat je laptop nooit.
3. Ollama laadt het model in geheugen en stuurt terug: *tekst én welke tool hij wil gebruiken* (bijv. `mouse_move(400, 300)`).
4. Onze app voert dat uit — maar **eerst** vraagt hij jou: toestaan of weigeren.
5. **`keep_alive: 5m`** (staat al ingesteld): 5 minuten nadat de laatste vraag klaar is, gooit Ollama het model uit het geheugen → **je RAM komt terug**. Dat is je "RAM-booster"-luik.

Nooit verbonden met het internet nodig. Nooit een API-key. Niets betalen.

---

## 4. Installatie op Windows (eenmalig, ~5 min)

### Stap 1 — Ollama zelf
1. Ga naar **https://ollama.com** → knop **Download for Windows**.
2. Draai `OllamaSetup.exe` uit (klik "Ja" bij Windows-vraag).
3. Klaar? Je ziet rechtsonder in je systeemvak een **lama-icoontje** 🦙.
   - Tip: bij installatie staat *"Start Ollama when I start my computer"* aan — precies wat we voor 24/7 willen.

### Stap 2 — Het model downloaden
Open PowerShell (Win+X → Terminal) en typ:

```powershell
ollama pull qwen3:4b
```

Wat gebeurt er?
- Ollama haalt ~2,4 GB op van internet (eenmalig).
- Het landt in `C:\Users\<jouw naam>\.ollama\models` — check de ruimte met `ollama list`.
- Je ziet een voortgangs balk; klaar = prompt komt terug.

### Stap 3 — Los testen (optioneel maar leuk)
```powershell
ollama run qwen3:4b
```
Je kunt nu los met het model kletsen. `exit` om te stoppen.

### Stap 4 — Onze app starten
```bat
run.bat
```
of dubbelklik in de map. De chat opent in je browser. Klaar.

---

## 5. Commando's die je moet kennen

| Commando | Doet wat |
|---|---|
| `ollama pull qwen3:4b` | Model downloaden/installeren |
| `ollama list` | Welke modellen staan er + hoe groot |
| `ollama ps` | Wat draait er *nu* in geheugen (en hoeveel RAM) |
| `ollama stop qwen3:4b` | **Model direct uit geheugen → RAM vrij** (handig op je 8 GB) |
| `ollama rm qwen3:4b` | Model verwijderen (schijfruimte terug) |
| `ollama run qwen3:4b` | Los testen zonder onze app |

Onze app stuurt zelf al `keep_alive: 5m` mee, dus na 5 min inactiviteit gebeurt `ollama stop` automatisch. Met `ollama stop` kan je het **zelf meteen** doen.

---

## 6. RAM-rekenkunde op jouw laptop (8 GB)

| Situatie | RAM over |
|---|---|
| Windows + browser + apps (nu) | ~0,3 GB 😬 |
| Na opschonen (startup-apps uit, tabs dicht) | ~2–3 GB |
| + `qwen3:4b` aan het denken | −2,4 GB → **krap maar werkbaar** |
| Na 5 min inactiviteit (model uit) | volledig terug |

**Vuistregels:**
- Doe je zware dingen (gaming, veel tabs) → `ollama stop qwen3:4b` in PowerShell, of wacht 5 min.
- Eerste antwoord duurt ~5–20 seconden (model moet laden) — daarna sneller.
- Wil je écht comfort? **8 → 16 GB RAM-upgrade** is de goedkoopste oplossing die er bestaat.

---

## 7. Fouten die je kan tegenkomen

| Foutmelding | Oorzaak | Fix |
|---|---|---|
| `Ollama niet bereikbaar` (in onze app) | Ollama niet gestart | Klik het lama-icoontje rechtsonder, of start Ollama via het Start-menu |
| `model 'qwen3:4b' not found` | Model nog niet gepullt | `ollama pull qwen3:4b` |
| Antwoord duurt ééén keer heel lang | Normaal — model laden | Wachten; daarna is het sneller |
| App zegt Ollama bereikbaar maar fout in chat | Model kwam niet terug | `ollama ps` checken, anders herstart: `ollama stop qwen3:4b` en opnieuw |
| Windows Firewall-vraag bij eerste start | Normaal voor lokale verbinding | Toestaan (alleen je eigen laptop raakt het) |
| Te weinig geheugen / computer traag | Te veel tabs/apps open | `ollama stop qwen3:4b` + RAM-paneel in onze app gebruiken |

---

## 8. Later: ander model of Kimi erbij

- **Beter model** (na RAM-upgrade): `ollama pull qwen3.5:9b` (7,6 GB) — in onze app: **Settings-modelveld** aanpassen naar `qwen3.5:9b`. Klaar.
- **Kimi**: blijft API-optie (schakelaar in settings, betaald per gebruik, vereist internet) — zie ONTWERP.md §6. Niks doen nu; bouwen doen we als de rest werkt.
- Alle modellen die passen op 8 GB: `qwen3:4b`, `llama3.2:3b`, `gpt-oss` gaat *niet* passen (14 GB).

---

*Vragen over dit stuk? Dit is bewust het enige "losse" uitleg-document — de rest van het project hangt aan ONTWERP.md.*
