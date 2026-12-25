# diyPod – projekt urządzenia

Data: 19.12.2026. Stan: zatwierdzony przez użytkownika 19.12.2026. Nic nie zostało kupione ani zbudowane.

Oznaczenia: **[U]** – decyzja użytkownika, **[P]** – propozycja do korekty, **[?]** – niepotwierdzone.

## Po co

Kieszonkowy odtwarzacz w duchu iPoda z kółkiem. Liczą się: duża pojemność, pliki lossless, dobry dźwięk po kablu i sentyment. **[U]**

**Cele**
- Cała biblioteka w kieszeni, na karcie microSD (do 2 TB). **[U]**
- FLAC w pełnej jakości na gniazdo 3,5 mm TRS stereo. Główne słuchawki: Sennheiser HD 25 mk1 (70 Ω). **[U]**
- Obsługa samym kółkiem: wybór albumu bez telefonu i bez dotykowego ekranu. **[U]**
- Bluetooth do AirPods Pro 2, a w przyszłości do domowego DAC-a. **[U]**
- Obudowa możliwie cienka. **[U]**
- Wszystkie części z europejskich sklepów. **[U]**

**Poza zakresem pierwszej wersji:** streaming z internetu, aplikacja na telefon, własna płytka PCB, grubość prawdziwego iPoda. **[P]**

**Porażka, nawet jeśli urządzenie gra:** zacinające się kółko, trzaski w słuchawkach, uszkodzona karta po wyłączeniu. **[P]**

Lossless dotyczy wyjścia przewodowego. Kodeki Bluetooth używane w tym projekcie są stratne.

## Rozważone podejścia

| Podejście | Za | Przeciw |
|---|---|---|
| **Raspberry Pi Zero 2 W + Linux – wybrane [U]** | gotowe oprogramowanie i Bluetooth | start kilkanaście sekund, krótsza praca na baterii |
| Pico 2 W | natychmiastowy start, długa praca | odtwarzacz do napisania od zera |
| ESP32-S3 | gotowy podobny projekt (JPL.mp3) | brak klasycznego Bluetooth |
| Dysk 1,8″ zamiast karty | sentyment | znaleziono maks. 320 GB, pobór prądu, wstrząsy |
| Gotowa Tangara | istnieje i jest otwarta | to nie własny projekt, dostępność nieznana |

## Dwie wersje: ekran 2,4″ i 2″

Podział na cieńszą i grubszą obudowę został usunięty decyzją użytkownika 19.12.2026. Są dwie wersje zależne od ekranu **[U]**. Różnią się ekranem, ogniwem i obudową; reszta elektroniki i oprogramowanie są wspólne, więc między wersjami można przełożyć części.

| | Ekran 2,4″ | Ekran 2″ |
|---|---|---|
| Wymiary | 80 × 116 × 18,5 mm [?] | 70 × 108 × 18,5 mm [?] |
| Obraz | 49 × 37 mm | 41 × 31 mm |
| Ogniwo | 2600 mAh | 2100 mAh |
| Granie (szacunek) | 3,5–5 h | 3–4 h |

Czas pracy liczony przy założeniu 68–81% użytecznej energii ogniwa i średnim poborze 1,5–2 W. Trzeba go zmierzyć na prototypie.

**Układ** (wstępny model w `hardware/case/`, rzuty w `dashboard/uklad.svg`): przód to płyta plexi 2 mm, przez którą widać elektronikę **[U]**. Pod nią, w drukowanej ramce, od góry ekran, kółko i DAC, elementami do przodu i gniazdami w dół. Na drukowanym tyle po prawej Pi pionowo z kartą do góry, elementami do pleców, a pod nim ładowarka z USB‑C w dół, a po lewej ogniwo. Ogniwo kończy się powyżej wysokich gniazd DAC-a. Plexi jest przyklejona taśmą do ramki, bez śrub, żeby nie pękała; nacisk na kółko przejmują ramiona ramki. **[P]**

**Budżet grubości:** plexi 2 + taśma 0,2 i luz 0,2 + DAC z gniazdami 6,6 + folia i luz na puchnięcie 1,2 + ogniwo 6,5 + taśma 0,3 + plecy 1,5 = 18,5 mm. Wymaga wylutowania listew z DAC-a, złącza z ekranu i zacisku z ładowarki. Wysokości części to szacunki; potwierdzamy je pomiarem. **[?]**

Połówki łączą cztery śruby M2. Wyłącznik nie jest jeszcze wybrany, miejsce jest na dole po lewej, za DAC-em. **[P]**

## Sprzęt

| Część | Wybór | Europejskie źródło (stan 19.12.2026) |
|---|---|---|
| Komputer | Raspberry Pi Zero 2 WH | BerryBase (DE), 23,90 €, ponad 100 szt., limit 1 |
| Kółko | Adafruit ANO na płytce (6311) | BerryBase, 11,30 €, 6 szt. |
| Kółko, zapas | samo ANO (5001) | Botland (PL), 44,90 zł, dostępne |
| DAC | Pimoroni Pico Audio Pack (PCM5100A + PAM8908), 53 × 29 × 11 mm | BerryBase, 18,50 €, 10 szt. |
| DAC, plan B | Raspberry Pi DAC Pro (PCM5242 + TPA6133A), 58 × 65 mm | Botland, 123,90 zł, dostępny |
| Ekran, wersja 2,4″ | Waveshare 2,4″, 240×320, ILI9341 (18366), płytka 70,5 × 43,3 mm | BerryBase, 11,90 €, 68 szt. (Botland: brak na stanie) |
| Ekran, wersja 2″ | Waveshare 2″, 240×320, ST7789V (17344), płytka 58 × 35 mm | Eckstein (DE), 14,27 €, dostępny |
| Ładowarka | Adafruit bq25185 z wyjściem 5 V / 1 A (6106) | BerryBase, 8,90 €, 32 szt. |
| Ogniwo, wersja 2,4″ | 2600 mAh, 90 × 42 × 6,5 mm, PCM, złącze 2,54 mm (Akyga) | Botland, 33,90 zł, dostępne |
| Ogniwo, wersja 2″ | 2100 mAh, 81,5 × 33 × 6,1 mm, PCM, złącze 2,54 mm (Akyga LP613381) | Electrokit (SE), 169 SEK, 7 szt.; Ropla (PL), 168 szt., bez ceny na stronie |

Koszt bez karty i obudowy, z wysyłką: ok. 440 zł w wersji 2,4″, ok. 500 zł w wersji 2″ (bez wysyłki ogniwa z Electrokit). BerryBase wysyła do krajów UE za 9,90 € ([warunki](https://www.berrybase.de/en/footer/information/payment-dispatch/)). Pełna lista zakupów jest w `dashboard/index.html`, a połączenia w `hardware/wiring.md`.

**Ogniwo.** Złącze nie pasuje do ładowarki, więc potrzebna jest przejściówka. Wymiary ogniw w sklepach i kartach bywają różne, więc kieszeń poprawiamy po zmierzeniu kupionego egzemplarza.

**DAC.** Pico Audio Pack ma wzmacniacz słuchawkowy, dwa gniazda 3,5 mm (słuchawkowe i liniowe) i nie ma RCA. Jest zrobiony pod Raspberry Pi Pico, więc łączymy go z Pi Zero przewodami (I²S, 5 V na VSYS, masa). Wyciszenie jest aktywne stanem niskim i ma podciąganie na płytce, więc domyślnie zostaje niepodłączone. Sterownik `hifiberry-dac` powinien pasować, bo układ nie wymaga konfiguracji przez I²C; sprawdzamy to na prototypie. **[?]** Głośność reguluje MPD.

Plan B, DAC Pro, ma lepszy układ, ale jest dwa razy większy i wymusza grubszą obudowę.

InnoMaker DAC Mini odpadł: według katalogu producenta jest sprzedawany już tylko przez Amazon Japan (ustalenie Codexa).

**Kółko.** Średnica 34,4 mm, wysokość 6 mm, 24 ząbki na obrót. Trwałość według producenta 200 000 obrotów, więc mocowanie ma pozwalać na wymianę.

### Piny (BCM)

Przydział omija piny obu DAC-ów, więc przewody ekranu i kółka zostają bez zmian nawet po zmianie DAC-a. Zmieniają się wtedy linia wyciszenia i sterownik.

| Układ | Piny |
|---|---|
| I²C (tylko DAC Pro) | 2, 3 |
| I²S (DAC) | 18, 19, 21; 20 zarezerwowany |
| Wyciszenie | 6 (Pico Audio Pack, opcjonalnie) albo 27 (DAC Pro) |
| Ekran SPI | CS 8, MOSI 10, SCLK 11, DC 25, reset 24, podświetlenie 13 |
| Kółko | enkoder 5 i 12, środek 16, kierunki 4, 17, 22, 23 |
| Wolne | 14, 15, 26; 7 i 9 dopiero po nakładce `spi0-1cs,no_miso`, bo domyślnie zajmuje je SPI ekranu |

Domyślne piny ekranu 18 i 27 kolidują z DAC-ami, dlatego podświetlenie i reset są przeniesione. COMA i COMB kółka idą do masy, wejścia mają podciąganie wewnętrzne.

### Zasilanie

- USB-C → bq25185 → 5 V → Pi. Odtwarzanie działa podczas ładowania.
- Przetwornica może się wyłączyć, gdy obciążenie ponad 200 mA pojawi się nagle. Dlatego zimny start z baterii jest pierwszym testem prototypu. Jeśli nie przejdzie, zmieniamy przetwornicę przed projektem obudowy.
- Wyłączanie: system zamyka się sam, a dopiero potem odcinane jest zasilanie. Sposób odcięcia dobieramy na prototypie: wejście enable przetwornicy albo suwak.
- Ekran gaśnie po 15 s bez ruchu, a Wi‑Fi działa tylko podczas importu. Ekran budzi tylko przycisk, a pierwsze naciśnięcie nic poza tym nie robi. Obrót kółka przy zgaszonym ekranie jest pomijany, żeby w kieszeni nie zmieniała się głośność. **[P]**
- Ogniwo musi mieć zabezpieczenie przed zwarciem, przeładowaniem i nadmiernym rozładowaniem. Przed podłączeniem sprawdzamy polaryzację wtyczki miernikiem.
- W obudowie ogniwo ma zapas miejsca na puchnięcie i nie dotyka ostrych krawędzi ani końcówek lutów.

## Oprogramowanie

- Raspberry Pi OS Lite, bez pulpitu.
- **MPD** odtwarza i indeksuje bibliotekę, grając prosto na DAC przez ALSA. FLAC obsługuje natywnie, ALAC przez FFmpeg. **[?]**
- **Interfejs** w Pythonie we własnym środowisku: Artyści, Albumy, Utwory, Losuj utwory, Teraz odtwarzane, Wyjście audio, Importuj, Wyłącz.
- **Wygląd** jak w ostatnich iPodach Classic ([instrukcja Apple](https://cdsassets.apple.com/live/6GJYWVAV/user/ma1195_ipod_classic_160gb_user_guide.pdf), s. 8 i 24): białe tło, szary pasek tytułu, niebieskie zaznaczenie, menu główne podzielone na pół z okładką. Bez animacji okładek, Cover Flow, wyszukiwania i przewijania utworu. **[U]**
- **Bluetooth** (BlueZ i PipeWire) dochodzi dopiero po działającym torze przewodowym. Wyjście wybiera użytkownik w menu „Wyjście audio”: Słuchawki, Wyjście liniowe albo sparowane urządzenie Bluetooth.
- **Głośność** jest zapamiętana osobno dla słuchawek, wyjścia liniowego i Bluetooth. Oba gniazda grają jednak zawsze naraz i z tym samym poziomem, bo zasila je jeden DAC. Poziomy startowe to 30, 100 i 30. Przejście na wyjście liniowe zatrzymuje muzykę, żeby głośny poziom nie zaskoczył kogoś w słuchawkach, a po włączeniu urządzenie zawsze zaczyna od słuchawek. **[U]** osobne poziomy, **[P]** reszta.
- AirPods Pro 2 obsługują SBC i AAC. SBC powinien działać od razu; dostępność AAC zależy od wydania systemu, więc sprawdzamy ją w konkretnym obrazie. Są zgłoszenia braku dźwięku, więc wymaga to testu. Domowy DAC: LDAC lub aptX, jeśli odbiornik je obsługuje. **[?]**
- Kółko: obrót zmienia pozycję na liście albo głośność, środek wybiera, góra cofa, lewo i prawo zmieniają utwór, dół to play i pauza. **[P]** Szybkie kręcenie na długiej liście skacze po literach, a przytrzymanie góry wraca do menu głównego. **[U]**

### Karta

- System na partycji tylko do odczytu, muzyka na partycji exFAT. Baza MPD, ustawienia, pomniejszone okładki i parowania Bluetooth są na małej partycji zapisywalnej ext4, a logi w pamięci RAM.
- Muzyka jest zapisywalna tylko w trybie **Importuj**: montowanie do zapisu, kopiowanie przez Wi‑Fi, synchronizacja, powrót do odczytu, odświeżenie bazy.
- Kartę można też wyjąć i wgrać pliki czytnikiem, ale tylko po pełnym wyłączeniu.

## Obudowa

- Druk 3D u znajomego. **[U]** Pliki STL, STEP i DXF plexi powstają z modelu parametrycznego w repo. Plexi tnie laserem zakład z Europy.
- Kolejno: papierowy szablon 1:1, próbny wydruk PLA/PETG, wersja końcowa.
- Każda wersja ma własną płytę plexi, ramkę i tył, z tego samego modelu parametrycznego.
- Dostęp z zewnątrz: 3,5 mm, USB‑C, karta microSD, wyłącznik. Nad anteną Pi nie ma metalu: Pi leży elementami do pleców, więc krawędź z anteną (między mini HDMI a micro USB) jest przy prawej ściance, ok. 27 mm od ogniwa i prawie poza obrysem ekranu. Zasięg i tak sprawdzamy na prototypie.

## Etapy i warunki przejścia

1. **Projekt** – ten dokument i dashboard.
2. **Zamówienie** – potwierdzone piny, wymiary i wysyłka. Zakupy robi użytkownik.
3. **Prototyp na biurku** – Pi, DAC, ekran, zasilanie. 20 zimnych startów z baterii z podłączonymi wszystkimi częściami i włączonym Wi‑Fi, godzina FLAC bez trzasków, HD 25 grają wystarczająco głośno. Zmierzony pobór i temperatura: po kablu, przy pełnej jasności i podczas ładowania.
4. **Kółko i interfejs** – album da się wybrać samym kółkiem, RAM wystarcza z prawdziwą biblioteką.
5. **Bluetooth i import** – AirPods Pro 2 grają, pobór przy Bluetooth i imporcie jest zmierzony, 20 wyłączeń bez błędów karty.
6. **Obudowa** – połówki zamykają się bez siły, nic nie naciska na ogniwo.

Etap obudowy zaczyna się od pomiaru prawdziwych części, nie od wymiarów ze sklepów.

## Pozostawione wykonawcy

Biblioteka do rysowania ekranu, wygląd menu, sposób montażu partycji tylko do odczytu, program do modelu 3D.

## Źródła

- DAC: [Pico Audio Pack](https://www.berrybase.de/en/raspberry-pi-pico-audio-pack-line-out-and-headphone-amplifier)
- Ekran 2″: [Waveshare](https://www.waveshare.com/2inch-lcd-module.htm), [Eckstein](https://eckstein-shop.de/WaveShare-240320-General-2inch-IPS-LCD-Display-Module)
- Ogniwo 2100 mAh: [Electrokit](https://www.electrokit.com/en/battery-lipo-3.7v-2100mah-bec)
- DAC Pro: [dokumentacja Raspberry Pi](https://www.raspberrypi.com/documentation/accessories/audio.html)
- Ekran: [Waveshare](https://www.waveshare.com/wiki/2.4inch_LCD_Module)
- Kółko: [rysunek producenta](https://cdn-shop.adafruit.com/product-files/5001/ANO+Encoder.jpg), [Adafruit](https://learn.adafruit.com/ano-rotary-encoder)
- Ładowarka: [Adafruit 6106](https://www.adafruit.com/product/6106)
- MPD: [wtyczki](https://mpd.readthedocs.io/en/stable/plugins.html)
- AAC w Debianie: [tookmund.com](https://tookmund.com/2024/02/aac-and-debian)

## Recenzje

Model z przezroczystym przodem Codex ocenił 19.12.2026 i nie znalazł kolizji. Do sprawdzenia na próbnym wydruku ramki: czy półka DAC-a wytrzymuje wielokrotne wkładanie wtyczek, czy ramiona kółka nie uginają się przy nacisku (szacunek: 0,1–0,2 mm przy 10 N), czy taśma trzyma się użytego filamentu i czy luty z tyłu DAC-a nie wystają ponad 0,3 mm.

Model w dwóch wersjach (2,4″ i 2″) Codex ocenił 19.12.2026: dodane miejsce na taśmę pod ogniwem. Do sprawdzenia na wydruku: wsuwanie DAC-a gniazdami w otwory i pasowanie kołków ładowarki.

Poprzedni model, z cienkim i grubszym tyłem, Codex ocenił dwa razy, 19.12.2026: dodane mocowanie ekranu, prowadzenie na całym obwodzie, cztery śruby zamiast dwóch oraz testy wsuwania części. Te testy wykryły, że tył zahaczał o gniazda przy zamykaniu. Otwarte: próba śrub M2 w plastiku, zasięg anteny obok ogniwa i temperatura.

Codex ocenił projekt dwa razy, a plan wykonania z nowym DAC-em raz, 19.12.2026. Po drugiej recenzji: zmieniony DAC, opisany układ Pi i DAC obok siebie, ostrożniejszy zapis o 17 mm, rozbieżność wymiarów ogniwa, miejsce zapisu ustawień, szersze testy zasilania. Po trzeciej: zasilanie i wyciszenie DAC-a według schematu Pimoroni, pełna konfiguracja ekranu, testy baterii niezależne od reszty.
