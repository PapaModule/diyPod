# Okablowanie

Numery BCM i fizyczne piny złącza Raspberry Pi Zero 2 WH. Sprawdź wszystko miernikiem przed podłączeniem ogniwa.

## Zasilanie

| Skąd | Dokąd |
|---|---|
| Ogniwo, złącze 2,54 mm | przejściówka → gniazdo BATT ładowarki (JST-PH 2,0 mm) |
| Ładowarka, zacisk śrubowy 5 V | Pi, pin 2 (5 V) |
| Ładowarka, zacisk śrubowy GND | Pi, pin 6 (GND) |

**Przejściówka:** gniazdo 2,54 mm z kompletu ogniwa (zapasowo dwa kołki z listwy) przylutowane do połowy przedłużacza JST-PH z wtykiem, który pasuje do ładowarki. Luty w koszulkach termokurczliwych. Nie ucinaj obu przewodów ogniwa naraz, bo nożyczki je zewrą.

**Biegunowość:** nie ma jednego standardu kolorów ani kolejności w złączu. Przed pierwszym podłączeniem zmierz napięcie na wtyku przejściówki i porównaj z oznaczeniem + i − na ładowarce. Odwrócone ogniwo może zniszczyć płytkę i zapalić się.

Podczas budowy zasilaj Pi albo z ładowarki, albo przez gniazdo micro-USB, nigdy z obu naraz. Pierwsze testy rób na ładowarce 5 V / 2,5 A z kablem do micro-USB. Przy ładowarce USB-C użyj gotowego kabla USB-C → micro-USB: tanie przejściówki z gniazdem USB-C często nie mają rezystorów na linii CC i taka ładowarka nie poda napięcia. Gotowe urządzenie ładuje się przez USB-C na płytce ładowarki. Ładowarka daje najwyżej 1 A i może się wyłączyć przy nagłym poborze, więc start z baterii to osobny test.

## DAC Pico Audio Pack

Nazwy pinów według schematu Pimoroni (ustalenie Codexa).

| Sygnał | Płytka DAC | BCM | Pin Pi |
|---|---|---|---|
| DATA | GP9 | 21 | 40 |
| BCK | GP10 | 18 | 12 |
| LRCK | GP11 | 19 | 35 |
| Zasilanie 5 V | VSYS | 5 V | 4 |
| Masa | GND | GND | 39 |
| Wyciszenie, tylko w razie trzasków | GP22 | 6 | 31 |

Nie łączyć wyjścia 3V3 płytki z 3,3 V Raspberry Pi.

## Ekran Waveshare 2,4″ albo 2″

Oba mają te same wyprowadzenia i rozdzielczość. Różni się sterownik: 2,4″ to `ili9341`, 2″ to `st7789v`.

| Ekran | BCM | Pin Pi |
|---|---|---|
| VCC | 3,3 V | 1 |
| GND | GND | 9 |
| DIN | 10 | 19 |
| CLK | 11 | 23 |
| CS | 8 | 24 |
| DC | 25 | 22 |
| RST | 24 | 18 |
| BL | 13 | 33 |

## Kółko Adafruit ANO 6311

| Kółko | BCM | Pin Pi |
|---|---|---|
| ENCA | 5 | 29 |
| ENCB | 12 | 32 |
| COMA | GND | 30 |
| COMB | GND | 34 |
| środek | 16 | 36 |
| góra | 4 | 7 |
| dół | 17 | 11 |
| lewo | 22 | 15 |
| prawo | 23 | 16 |

Według Adafruit SW1 to środek, SW2 dół, SW3 prawo, SW4 góra, a SW5 lewo; sprawdź to miernikiem przed lutowaniem. Podciąganie włącza Raspberry Pi.

Zajęte piny się nie powtarzają. Wolne BCM: 14, 15, 26 i 27 (27 tylko przy Pico Audio Pack, bo DAC Pro wycisza nim dźwięk). Piny 7 i 9 domyślnie zajmuje SPI ekranu, a zwalnia je nakładka `dtoverlay=spi0-1cs,no_miso`. Pin 20 zajmuje I²S.
