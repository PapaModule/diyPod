# Obudowa

Wstępne modele dwóch wersji: z ekranem 2,4″ i 2″. Każda składa się z płyty plexi, drukowanej ramki i drukowanego tyłu. **Nie drukuj ich jeszcze na gotowo.** Obrysy płytek, obraz i otwory pochodzą z rysunków producentów, ale grubość ekranu, Pi, ładowarki i DAC-a to szacunki.

![Rzuty i rozmieszczenie części](../../dashboard/uklad.svg)

| | 2,4″ | 2″ |
|---|---|---|
| Wymiary | 80 × 116 × 18,5 mm | 70 × 108 × 18,5 mm |
| Ogniwo | 2600 mAh, 90 × 42 × 6,5 mm | 2100 mAh, 81,5 × 33 × 6,1 mm |
| Pliki | `24-plexi`, `24-przod` (ramka), `24-tyl` | `20-plexi`, `20-przod` (ramka), `20-tyl` |

Kółko wystaje jeszcze o 1 mm.

## Jak to się składa

1. Ramka: ekran i kółko przykręć od tyłu do ramion wkrętami M2 × 4. Ekran musi być wcześniej podłączony.
2. Ramka: DAC z przylutowanymi przewodami włóż od przodu, elementami do siebie. Gniazda wchodzą w wycięcia w dolnym boku, płytka leży na półce.
3. Uruchom wszystko na próbę, zanim przykleisz plexi. Odkurz wnętrze: każdy pyłek będzie widać.
4. Zdejmij z plexi folię od środka i przyklej ją do ramki taśmą 2 mm (grubość 0,2 mm), taką jak do szybek telefonów. Żeby ją zdjąć, podgrzej brzeg najwyżej do 60 °C, przy wyjętym ogniwie. Plexi trzyma też DAC od przodu.
5. Tył: Pi połóż elementami do pleców, płytką do ekranu, i nasuń otworami na cztery kołki; końce kołków stop lutownicą. Tak krawędź ze złączami i anteną leży przy prawej ściance, z dala od ogniwa. Ładowarkę nasuń na cztery kołki i podklej taśmą; końce kołków można stopić lutownicą.
6. Tył: przyklej ogniwo taśmą 0,3 mm. Od strony przodu ma 0,8 mm na puchnięcie i folię, leży powyżej wysokich gniazd DAC-a.
7. Połącz przewody i złóż całość. Tył wchodzi rantem w ramkę i trzymają go cztery śruby M2 × 4: dwie od dołu, jedna od góry, jedna z prawej. Nie bierz dłuższych: górna śruba kończy się 0,8 mm przed ogniwem, a dłuższa je przebije.

Trzeba wylutować listwy z DAC-a, złącze z tyłu ekranu i zacisk śrubowy z ładowarki oraz skrócić piny Pi i kółka. Od spodu Pi utnij końcówki pinów listwy tuż przy lutach (najwyżej 0,4 mm), bo ta strona patrzy na płytkę ekranu, i przyklej tam folię izolacyjną. Przewody do DAC-a wlutuj tak, żeby z tyłu płytki nic nie wystawało ponad 0,3 mm: górny brzeg DAC-a leży nad ogniwem. Między nimi, a także za kółkiem i ekranem, daj cienką folię izolacyjną. W wersji 2″ tył prawego brzegu DAC-a leży 0,3 mm nad elementami ładowarki, więc oklej go tam taśmą kaptonową.

## Plexi

Płyta bezbarwna, wylewana (PMMA GS), 2 mm, wycięta laserem z pliku `24-plexi.dxf` albo `20-plexi.dxf` (milimetry, skala 1:1). Jedyny otwór jest na kółko, śrub w niej nie ma. Do czyszczenia używaj wody z mydłem, bo alkohol może ją spękać.

## Druk

Ramkę drukuj przodem do stołu, z podporami pod półką DAC-a. Tył drukuj plecami do stołu.

## Zmierz przed drukiem

Wpisz do `params.py`: wysokości `LCD_D`, `PI_D`, `DAC_LOW`, `DAC_JACKS`, `CHARGER_D`, położenie obrazu (`image_at`), oś, rozstaw i wysunięcie gniazd, średnicę i rozstaw otworów w płytkach, wolne miejsce w rogach ekranu (tam wchodzą ramiona), położenie karty, prawdziwe ogniwo (bez ściskania). Potem uruchom testy: wykryją kolizje.

## Polecenia

```bash
cd ~/diyPod/hardware/case
uv venv --managed-python --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q     # czy wszystko się mieści
.venv/bin/python case.py          # pliki STL, STEP i DXF w out/
.venv/bin/python rysunki.py       # rysunki i model 3D w dashboardzie
```

Pliki STL są w `out/`, GitHub pokazuje je w 3D.

## Licencja

Copyright PapaModule (https://patch.audio) 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-P v2. You may redistribute and modify this documentation and make products using it under the terms of the CERN-OHL-P v2 (https://cern.ch/cern-ohl). This documentation is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-P v2 for applicable conditions.

Dotyczy całego folderu `hardware/`. [Pełny tekst](../../LICENSES/CERN-OHL-P-2.0.txt).
