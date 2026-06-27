# Wimbledon 2026 – Pulje (delt version)

En lille webapp hvor Nic, Morten, Dennis og Thore byder hele vejen til finalen,
ser hinandens bud live, og hvor Wimbledon-point regnes automatisk ud mod de
faktiske resultater. Sæsonstillingen (Miami + French) er båret over fra Excel-arket.

## Hvad er hvad
- `app.py` – Flask-backend (gemmer bud + resultater i en SQLite-database).
- `index.html` – hele frontend'en (bracket, stilling, live-opdatering).
- `requirements.txt`, `Procfile`, `.python-version` – til deploy.

## Miljøvariabler
| Variabel | Påkrævet | Forklaring |
|---|---|---|
| `ADMIN_KEY` | ja | Koden du (Nic) bruger til at taste de faktiske resultater. Vælg din egen. |
| `POOL_PASSWORD` | nej | Sæt en kode, hvis kun I fire må åbne linket. Lad være tom for åbent link. |
| `DB_PATH` | anbefalet | Sti til databasen. Sæt `/data/pool.db` og mount en Volume på `/data` (se nedenfor), ellers nulstilles buddene ved næste deploy. |
| `PORT` | nej | Sættes automatisk af Railway. |

## Deploy på Railway (hurtigst)
1. Læg disse filer i et GitHub-repo (eller brug `railway up` med Railway CLI).
2. På railway.app: **New Project → Deploy from GitHub repo** (vælg repoet).
3. Under **Variables**: sæt `ADMIN_KEY` (din egen kode). Sæt evt. `POOL_PASSWORD`.
4. **Vigtigt for at buddene ikke forsvinder:** tilføj en **Volume** (Storage → Add Volume),
   mount den på `/data`, og sæt variablen `DB_PATH=/data/pool.db`.
5. Railway giver dig en URL (fx `https://din-pulje.up.railway.app`). Det link sender du til gutterne.

## Sådan bruger I det
- Hver gut åbner linket, vælger **Jeg er …** (sit navn) og byder. Det gemmes med det samme.
- Alle kan klikke rundt på de andres faner og følge med – stillingen opdaterer sig hvert par sekunder.
- Når kampene er spillet: du trykker **Admin**, taster `ADMIN_KEY`, vælger fanen
  **Faktiske resultater** og indtaster, hvem der nåede hver runde. Point og stilling
  regnes automatisk (1 point pr. rigtig pr. runde, maks 14 = 8+4+2).

## Kør lokalt (test)
```bash
pip install -r requirements.txt
ADMIN_KEY=minkode python app.py
# åbn http://localhost:8000
```
