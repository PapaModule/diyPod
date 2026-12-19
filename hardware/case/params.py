"""Wymiary w milimetrach. Środek obudowy to (0, 0), x w prawo, y w górę, głębokość d od lica w głąb."""
# --- obudowa ---
W, L, R = 80.0, 125.0, 6.0
WALL, FACE = 2.0, 1.5  # boki; lico i plecy
SEAM = 10.8            # tu kończy się przód: w osi gniazd, żeby dało się włożyć płytki
LAP = 4.0              # zakładka tyłu w przodzie
FIT = 0.15             # luz na stronę między drukowanymi częściami
DEPTH = {"thin": 17.0, "deep": 24.0}
IW, IL = W / 2 - WALL, L / 2 - WALL  # połowy wnętrza

# --- części: (x0, y0, d0, x1, y1, d1) ---
# Potwierdzone przez producentów: obrysy płytek, obraz, otwory Pi, kółka i ładowarki.
# SZACUNEK do zmierzenia: grubość ekranu, wysokość Pi, DAC-a bez listew i ładowarki bez zacisku.
LCD = (-37.4, 10.2, 1.7, 33.1, 53.5, 7.5)
LCD_PCB_D = 4.7  # szacunek: lico panelu 1,7 + panel ok. 3 mm
LCD_HOLES = [(x, y) for x in (-34.9, 30.6) for y in (12.7, 51.0)]
LCD_ACTIVE = (-24.48, 14.0, 24.48, 50.72)  # obraz na środku obudowy, płytka przez to przesunięta w lewo
WHEEL = (0.0, -25.0)
WHEEL_D, WHEEL_PROUD, WHEEL_H = 34.4, 1.0, 6.0
WHEEL_HOLES = [(x, y) for x in (-15.24, 15.24) for y in (-41.51, -11.03)]
WHEEL_PCB = (-17.78, -45.32, 5.0, 17.78, -7.22, 7.6)  # z nóżkami przyciętymi do 1 mm
PI = (6.5, -4.9, 8.0, 36.5, 60.1, 13.0)
PI_PCB_D = 11.6  # elementy Pi patrzą na ekran, płytka leży z tyłu
PI_HOLES = [(x, y) for x in (10.0, 33.0) for y in (-1.4, 56.6)]
DAC = (-36.9, -57.9, 8.0, 16.1, -33.3, 14.6)
JACKS = {"słuchawki": -27.9, "wyjście liniowe": -4.7}
JACK_D, JACK_OUT, JACK_AXIS = 6.0, 4.0, 10.8
CHARGER = (17.5, -60.2, 8.0, 36.6, -31.0, 15.0)
CHARGER_HOLES = [(x, y) for x in (20.0, 34.1) for y in (-57.66, -33.54)]
USB_X, USB_AXIS = 27.05, 10.8
SD_X = 23.4
BATTERY = {
    "thin": (-37.0, -32.3, 8.2, 5.0, 57.7, 14.7),   # Akyga 2600 mAh, 90 × 42 × 6,5
    "deep": (-25.0, -22.5, 13.6, 25.0, 57.5, 21.6),  # Akyga 4000 mAh, 80 × 50 × 8
}
SWELL = 0.8  # miejsce na puchnięcie ogniwa

# --- śruby M2 w bokach: (x, y) na ścianie i kierunek do środka ---
SCREW_D = 8.8
SCREWS = [(-16.3, -L / 2, 0, 1), (8.0, -L / 2, 0, 1), (-16.3, L / 2, 0, -1), (W / 2, -18.0, -1, 0)]
