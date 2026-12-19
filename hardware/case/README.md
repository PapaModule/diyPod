# Obudowa

Wstępne modele dwóch wersji: z ekranem 2,4″ i 2″. Każda ma własny przód i tył. **Nie drukuj ich jeszcze na gotowo.** Obrysy płytek, obraz i otwory pochodzą z rysunków producentów, ale grubość ekranu, Pi, ładowarki i DAC-a to szacunki.

![Rzuty i rozmieszczenie części](../../dashboard/uklad.svg)

| | 2,4″ | 2″ |
|---|---|---|
| Wymiary | 80 × 116 × 17 mm | 70 × 108 × 17 mm |
| Ogniwo | 2600 mAh, 90 × 42 × 6,5 mm | 2100 mAh, 81,5 × 33 × 6,1 mm |
| Pliki | `24-przod`, `24-tyl` | `20-przod`, `20-tyl` |

Kółko wystaje jeszcze o 1 mm.

## Jak to się składa

1. Przód: najpierw DAC, płasko na licu na taśmie. Włóż go 1,6 mm wyżej i zsuń gniazdami w otwory.
2. Przód: kółko i ekran przykręć do słupków.
3. Tył: Pi przykręć do słupków wkrętami M2 × 4. Ładowarkę nasuń na cztery kołki i podklej taśmą; końce kołków można stopić lutownicą.
4. Tył: przyklej ogniwo taśmą 0,3 mm. Od strony kółka ma co najmniej 1,1 mm na puchnięcie i folię, leży powyżej wysokich gniazd DAC-a.
5. Połącz przewody i złóż połówki. Tył wchodzi rantem w przód i trzymają go cztery śruby M2: dwie od dołu, jedna od góry, jedna z lewej.

Trzeba wylutować listwy z DAC-a, złącze z tyłu ekranu i zacisk śrubowy z ładowarki oraz skrócić piny Pi i kółka. Między DAC-em, kółkiem i ogniwem daj cienką folię izolacyjną.

## Zmierz przed drukiem

Wpisz do `params.py`: wysokości `LCD_D`, `PI_D`, `DAC_LOW`, `DAC_JACKS`, `CHARGER_D`, położenie obrazu (`image_at`), oś, rozstaw i wysunięcie gniazd, średnicę i rozstaw otworów w płytkach, położenie karty, prawdziwe ogniwo (bez ściskania). Potem uruchom testy: wykryją kolizje.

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

## Licencja

Copyright PapaModule (https://patch.audio) 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-P v2. You may redistribute and modify this documentation and make products using it under the terms of the CERN-OHL-P v2 (https://cern.ch/cern-ohl). This documentation is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-P v2 for applicable conditions.

Dotyczy całego folderu `hardware/`. [Pełny tekst](../../LICENSES/CERN-OHL-P-2.0.txt).
