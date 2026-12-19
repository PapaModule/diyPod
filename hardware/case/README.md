# Obudowa

Wstępny model: wspólny przód i dwa tyły. **Nie drukuj go jeszcze na gotowo.** Obrysy płytek, obraz i otwory pochodzą z rysunków producentów, ale grubość ekranu, Pi, ładowarki i DAC-a to szacunki.

![Rzuty i rozmieszczenie części](../../dashboard/uklad.svg)

| | Cienka | Grubsza |
|---|---|---|
| Wymiary | 80 × 125 × 17 mm | 80 × 125 × 24 mm |
| Ogniwo | 2600 mAh, 90 × 42 × 6,5 mm | 4000 mAh, 80 × 50 × 8 mm |

Kółko wystaje jeszcze o 1 mm.

## Jak to się składa

- Ekran, kółko, Pi i ładowarka przykręcają się do słupków w przodzie. DAC trzymają gniazda w ścianie i taśma.
- Ogniwo jest przyklejone do tyłu, z luzem 0,8 mm na puchnięcie.
- Szew biegnie przez środek gniazd, więc płytki wkłada się bez wyginania.
- Tył wchodzi rantem w przód na całym obwodzie i trzymają go cztery śruby M2: dwie od dołu, jedna od góry, jedna z prawej.

Cienka wersja wymaga wylutowania listew z DAC-a, złącza z tyłu ekranu i zacisku śrubowego z ładowarki oraz skrócenia pinów Pi i kółka.

## Zmierz przed drukiem

Wpisz do `params.py`: wysokości `LCD`, `PI`, `DAC`, `CHARGER`, położenie obrazu (`LCD_ACTIVE`), oś i wysunięcie gniazd, położenie karty, prawdziwe ogniwo (bez ściskania). Potem uruchom testy: wykryją kolizje.

## Polecenia

```bash
cd ~/diyPod/hardware/case
uv venv --managed-python --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q     # czy wszystko się mieści
.venv/bin/python case.py          # pliki STL i STEP w out/
.venv/bin/python rysunki.py       # rysunki i model 3D w dashboardzie
```

Pliki STL są w `out/`, GitHub pokazuje je w 3D.
