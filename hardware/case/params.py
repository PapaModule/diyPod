"""Wymiary w milimetrach. Środek obudowy to (0, 0), x w prawo, y w górę, głębokość d od lica w głąb.

Bryła części to (x0, y0, d0, x1, y1, d1). Dwie wersje różnią się tylko ekranem, ogniwem i obrysem.
"""
from types import SimpleNamespace

WALL, BACK, R = 2.0, 1.5, 6.0  # boki; plecy; promień rogów
PLEXI = 2.0
FACE = 2.2    # tu zaczyna się drukowana ramka: plexi i taśma 0,2 mm
DEPTH = 18.5
SEAM = 12.3   # tu kończy się przód
LAP = 4.0     # zakładka tyłu w przodzie
FIT = 0.15    # luz na stronę między drukowanymi częściami
SWELL = 0.8   # miejsce na puchnięcie ogniwa, od strony kółka
TAPE = 0.3    # taśma między ogniwem a plecami
CLEAR = 0.9   # luz wokół ogniwa
SCREW_D = 10.3

# Potwierdzone przez producentów: obrysy płytek, obraz, otwory ekranów, Pi, kółka i ładowarki, rozmiary ogniw.
# SZACUNEK do zmierzenia: wysokości ekranów, Pi, DAC-a bez listew i ładowarki bez zacisku; położenie gniazd DAC-a.
LCD_D, LCD_PCB_D = (2.3, 8.1), 5.3
WHEEL_D, WHEEL_PROUD, WHEEL_H = 34.4, 1.0, 6.0
# Płytka Pi leży od strony ekranu (9,5–10,9 z przyciętymi lutami listwy), elementy patrzą na plecy,
# dzięki temu krawędź ze złączami i anteną jest przy prawej ściance, a nie przy ogniwie.
PI_D, PI_PCB_D = (9.5, 14.5), 10.9
DAC_PCB_D, DAC_LOW, DAC_JACKS = (7.4, 9.0), 5.7, 2.4  # elementy patrzą do przodu; niskie i gniazda
JACK_D, JACK_OUT, JACK_LONG, JACK_AXIS = 6.0, 4.0, 12.0, 4.9
CHARGER_D = (9.3, 16.3)                # płytka z tyłu
USB_AXIS = 13.5

VERSIONS = {
    "24": dict(name="2,4″", W=80.0, L=116.0, lcd=(70.5, 43.3), image=(48.96, 36.72), image_at=(2.15, 0.51),
               cell=(42.0, 90.0, 6.5), mah=2600, hours="3,5–5 h"),
    "20": dict(name="2″", W=70.0, L=108.0, lcd=(58.0, 35.0), image=(40.8, 30.6), image_at=(2.0, 0.0),
               cell=(33.0, 81.5, 6.1), mah=2100, hours="3–4 h"),
}


def layout(kind: str) -> SimpleNamespace:
    """Położenie wszystkich części w danej wersji."""
    v = SimpleNamespace(kind=kind, **VERSIONS[kind])
    iw, il = v.IW, v.IL = v.W / 2 - WALL, v.L / 2 - WALL  # połowy wnętrza

    # Przód, od góry: ekran, kółko, DAC. Płytka ekranu jest przesunięta, żeby obraz wypadł na środku.
    (w, h), (iw2, ih), (dx, dy) = v.lcd, v.image, v.image_at
    top = il - 2.2
    v.LCD = (-dx - w / 2, top - h, LCD_D[0], -dx + w / 2, top, LCD_D[1])
    v.LCD_HOLES = [(x, y) for x in (v.LCD[0] + 2.5, v.LCD[3] - 2.5) for y in (v.LCD[1] + 2.5, v.LCD[4] - 2.5)]
    cy = top - h / 2 + dy
    v.LCD_ACTIVE = (-iw2 / 2, cy - ih / 2, iw2 / 2, cy + ih / 2)
    wy = top - h - 0.6 - 17.78
    v.WHEEL = (0.0, wy)
    v.WHEEL_PCB = (-17.78, wy - 20.32, 5.0, 17.78, wy + 17.78, 7.6)  # z nóżkami przyciętymi do 1 mm
    v.WHEEL_HOLES = [(x, wy - 1.27 + y) for x in (-15.24, 15.24) for y in (-15.24, 15.24)]
    left, low = -iw + 1.1, -il + 2.6
    v.DAC = (left, low, DAC_PCB_D[0], left + 53, low + 24.6, DAC_PCB_D[1])  # sama płytka
    v.JACKS = {"słuchawki": left + 9.0, "wyjście liniowe": left + 32.2}

    # Tył: po prawej Pi z kartą do góry, pod nim ładowarka z USB-C w dół, po lewej ogniwo.
    px, py = iw - 1.2 - 30, il - 0.4 - 65
    v.PI = (px, py, PI_D[0], px + 30, py + 65, PI_D[1])
    v.PI_HOLES = [(px + x, py + y) for x in (3.5, 26.5) for y in (3.5, 61.5)]
    v.SD_X = px + 16.9
    # Ścieżka anteny na krawędzi ze złączami, 22,5–35 mm od końca z kartą (zdjęcie płytki); metal ją rozstraja.
    v.ANTENNA = (px + 26, py + 30, PI_D[0], px + 30, py + 42.5, PI_D[1])
    qx, qy = iw - 0.7 - 19.1, -il + 0.5  # mniej nie można: róg płytki wchodzi w zaokrąglenie
    v.CHARGER = (qx, qy, CHARGER_D[0], qx + 19.1, qy + 29.2, CHARGER_D[1])
    v.CHARGER_HOLES = [(qx + x, qy + y) for x in (2.5, 16.6) for y in (2.54, 26.66)]
    v.USB_X = qx + 9.55
    cw, ch, ct = v.cell
    rear = DEPTH - BACK - TAPE
    v.BATTERY = (-iw + CLEAR, il - 2.8 - ch, rear - ct, -iw + CLEAR + cw, il - 2.8, rear)

    # Śruby M2 w bokach: (x, y) na ścianie i kierunek do środka.
    v.SCREWS = [((v.JACKS["słuchawki"] + v.JACKS["wyjście liniowe"]) / 2, -v.L / 2, 0, 1),
                (v.JACKS["wyjście liniowe"] + 9.4, -v.L / 2, 0, 1),
                (-iw + 12, v.L / 2, 0, -1), (v.W / 2, (py + v.CHARGER[4]) / 2, -1, 0)]
    return v
