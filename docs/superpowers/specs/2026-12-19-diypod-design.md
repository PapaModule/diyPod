# diyPod – projekt urządzenia

Data: 19.12.2026. Stan: do zatwierdzenia. Nic nie zostało kupione ani zbudowane.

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

## Dwie wersje, jedna elektronika

Użytkownik chce obu wersji **[U]**. Powstaje jeden komplet elektroniki, wspólny przód i dwa wymienne tyły **[P]**. Drugi komplet elektroniki oznaczałby podwójny koszt.

| | Cienka | Grubsza |
|---|---|---|
| Grubość | ok. 17 mm [?] | ok. 22 mm [?] |
| Ogniwo | 2000–2500 mAh obok elektroniki | 3000 mAh w osobnej warstwie |
| Granie (szacunek) | 2,5–5 h | 4–6 h |
| Front | ok. 75 × 115 mm | ok. 75 × 115 mm |

Czas pracy liczony przy założeniu 68–81% użytecznej energii ogniwa i średnim poborze 1,5–2 W. Trzeba go zmierzyć na prototypie.

Układ cienkiej wersji (przekrój wzdłuż, 115 mm):

```
przód │ ekran 43 mm        │ kółko 34 mm │
tył   │ Pi + DAC 60 mm         │ ogniwo 50 mm │
```

W grubszej wersji elektronika zostaje na miejscu, a ogniwo 81 × 50 × 5,7 mm leży pod nią. Nigdy nie są podłączone dwa ogniwa naraz.

Budżet grubości wersji cienkiej: ścianka 1,5 + ekran lub kółko 7 + elektronika 7 + ścianka 1,5 = 17 mm. Wysokości ekranu i DAC-a nie są potwierdzone. **[?]**

## Sprzęt

| Część | Wybór | Europejskie źródło (stan 19.12.2026) |
|---|---|---|
| Komputer | Raspberry Pi Zero 2 WH | BerryBase (DE), 23,90 €, ponad 100 szt., limit 1 |
| Kółko | Adafruit ANO na płytce (6311) | BerryBase, 11,30 €, 6 szt. |
| Kółko, zapas | samo ANO (5001) | Botland (PL), 44,90 zł, dostępne |
| DAC | InnoMaker DAC Mini (PCM5122 + TPA6133) | Amazon.de ma ofertę; cena, stan i sprzedawca [?] |
| DAC, plan B | Raspberry Pi DAC Pro (PCM5242 + TPA6133A) | Botland, 123,90 zł, dostępny |
| Ekran | Waveshare IPS 2,4″, 240×320, SPI (18366) | Botland, 49,90 zł, od ok. 23.12 |
| Ładowarka | Adafruit bq25185 z wyjściem 5 V / 1 A (6106) | BerryBase, 8,90 €, 32 szt. |
| Ogniwo, cienka | 2000 mAh, 60 × 40 × 6,4 mm (EREMIT 654060) | brak na stanie; EREMIT nie wysyła do osób prywatnych w Polsce |
| Ogniwo, cienka | 2500 mAh, 60,5 × 50 × 7,8 mm (LP-785060) | BerryBase, 7,70 €, chwilowo brak |
| Ogniwo, grubsza | 3000 mAh, 81 × 50 × 5,7 mm (Soldered) | BerryBase, 12,00 €, chwilowo brak |

Koszt jednego kompletu: ok. 400 zł bez karty, obudowy i wysyłki. Wysyłka BerryBase do Polski jest niepotwierdzona. **[?]**

**DAC.** InnoMaker Mini ma wielkość Pi Zero. W wersji końcowej wylutowujemy dwa gniazda RCA, gniazdo 3,5 mm zostaje. Jeśli nie da się go kupić w Europie, używamy DAC Pro (58 × 65 mm), a obie obudowy będą grubsze o kilka milimetrów.

**Kółko.** Średnica 34,4 mm, wysokość 6 mm, 24 ząbki na obrót. Trwałość według producenta 200 000 obrotów, więc mocowanie ma pozwalać na wymianę.

### Piny (BCM)

Przydział omija piny obu DAC-ów, więc zmiana DAC-a nie wymaga zmiany okablowania.

| Układ | Piny |
|---|---|
| I²C (DAC) | 2, 3 |
| I²S (DAC) | 18, 19, 20, 21 |
| Zajęte przez DAC | 6 (wyciszenie InnoMaker), 26 (rezerwa IR InnoMaker), 27 (wyciszenie DAC Pro) |
| Ekran SPI | CS 8, MOSI 10, SCLK 11, DC 25, reset 24, podświetlenie 13 |
| Kółko | enkoder 5 i 12, środek 16, kierunki 4, 17, 22, 23 |
| Wolne | 7, 9, 14, 15 |

Domyślne piny ekranu 18 i 27 kolidują z DAC-ami, dlatego podświetlenie i reset są przeniesione. COMA i COMB kółka idą do masy, wejścia mają podciąganie wewnętrzne.

### Zasilanie

- USB-C → bq25185 → 5 V → Pi. Odtwarzanie działa podczas ładowania.
- Przetwornica może się wyłączyć, gdy obciążenie ponad 200 mA pojawi się nagle. Dlatego zimny start z baterii jest pierwszym testem prototypu. Jeśli nie przejdzie, zmieniamy przetwornicę przed projektem obudowy.
- Wyłączanie: system zamyka się sam, a dopiero potem odcinane jest zasilanie. Sposób odcięcia dobieramy na prototypie: wejście enable przetwornicy albo suwak.
- Ogniwo musi mieć zabezpieczenie przed zwarciem, przeładowaniem i nadmiernym rozładowaniem. Przed podłączeniem sprawdzamy polaryzację wtyczki miernikiem.
- W obudowie ogniwo ma zapas miejsca na puchnięcie i nie dotyka ostrych krawędzi ani końcówek lutów.

## Oprogramowanie

- Raspberry Pi OS Lite, bez pulpitu.
- **MPD** odtwarza i indeksuje bibliotekę, grając prosto na DAC przez ALSA. FLAC obsługuje natywnie, ALAC przez FFmpeg. **[?]**
- **Interfejs** w Pythonie we własnym środowisku: Artyści, Albumy, Utwory, Teraz odtwarzane, Bluetooth, Importuj, Wyłącz.
- **Bluetooth** (BlueZ i PipeWire) dochodzi dopiero po działającym torze przewodowym. Wyjście wybiera użytkownik w menu; naraz gra jedno.
- AirPods Pro 2: na początek kodek SBC, bo Debian nie dostarcza AAC. Są zgłoszenia braku dźwięku, więc wymaga to testu. Domowy DAC: LDAC lub aptX, jeśli odbiornik je obsługuje. **[?]**
- Kółko: obrót zmienia pozycję na liście albo głośność, środek wybiera, góra cofa, lewo i prawo zmieniają utwór, dół to play i pauza. **[P]**

### Karta

- System na partycji tylko do odczytu, muzyka na partycji exFAT, baza MPD i ustawienia na małej partycji zapisywalnej.
- Muzyka jest zapisywalna tylko w trybie **Importuj**: montowanie do zapisu, kopiowanie przez Wi‑Fi, synchronizacja, powrót do odczytu, odświeżenie bazy.
- Kartę można też wyjąć i wgrać pliki czytnikiem.

## Obudowa

- Druk 3D u znajomego. **[U]** Pliki STL i STEP powstają z modelu parametrycznego w repo.
- Kolejno: papierowy szablon 1:1, próbny wydruk PLA/PETG, wersja końcowa.
- Przód wspólny, tył cienki i tył głębszy mocowane tymi samymi śrubami.
- Dostęp z zewnątrz: 3,5 mm, USB‑C, karta microSD, wyłącznik. Nad anteną Pi nie ma metalu.

## Etapy i warunki przejścia

1. **Projekt** – ten dokument i dashboard.
2. **Zamówienie** – potwierdzone piny, wymiary i wysyłka. Zakupy robi użytkownik.
3. **Prototyp na biurku** – Pi, DAC, ekran, zasilanie. 20 zimnych startów z baterii, godzina FLAC bez trzasków, zmierzony pobór i temperatura.
4. **Kółko i interfejs** – album da się wybrać samym kółkiem, RAM wystarcza z prawdziwą biblioteką.
5. **Bluetooth i import** – AirPods Pro 2 grają, 20 wyłączeń bez błędów karty.
6. **Obudowa** – oba tyły pasują do wspólnego przodu, nic nie naciska na ogniwo.

Etap obudowy zaczyna się od pomiaru prawdziwych części, nie od wymiarów ze sklepów.

## Pozostawione wykonawcy

Biblioteka do rysowania ekranu, wygląd menu, sposób montażu partycji tylko do odczytu, program do modelu 3D.

## Źródła

- DAC InnoMaker: [instrukcja V1.7](https://github.com/INNO-MAKER/HIFI-DAC-Hat-For-Raspberry-Pi) (piny, sterownik `allo-boss-dac-pcm512x-audio`)
- DAC Pro: [dokumentacja Raspberry Pi](https://www.raspberrypi.com/documentation/accessories/audio.html)
- Ekran: [Waveshare](https://www.waveshare.com/wiki/2.4inch_LCD_Module)
- Kółko: [rysunek producenta](https://cdn-shop.adafruit.com/product-files/5001/ANO+Encoder.jpg), [Adafruit](https://learn.adafruit.com/ano-rotary-encoder)
- Ładowarka: [Adafruit 6106](https://www.adafruit.com/product/6106)
- MPD: [wtyczki](https://mpd.readthedocs.io/en/stable/plugins.html)
- AAC w Debianie: [tookmund.com](https://tookmund.com/2024/02/aac-and-debian)
