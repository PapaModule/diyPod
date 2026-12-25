"""Obudowa diyPod w wersji z ekranem 2,4″ i 2″. `python case.py` zapisuje STL, STEP i DXF plexi w out/."""
from pathlib import Path

from build123d import (Align, Axis, Box, Cylinder, ExportDXF, Location, Part, RectangleRounded, chamfer,
                       export_step, export_stl, extrude)

import params as p

SEAM_IN = p.SEAM - p.LAP  # początek zakładki


def box(b) -> Part:
    x0, y0, d0, x1, y1, d1 = b
    return Location(((x0 + x1) / 2, (y0 + y1) / 2, -(d0 + d1) / 2)) * Box(x1 - x0, y1 - y0, d1 - d0)


def slab(hw: float, hl: float, r: float, d0: float, d1: float) -> Part:
    """Płyta o zaokrąglonych rogach od głębokości d0 do d1."""
    return Location((0, 0, -d1)) * extrude(RectangleRounded(2 * hw, 2 * hl, r), d1 - d0)


def board(b, r: float = 2.0) -> Part:
    x0, y0, d0, x1, y1, d1 = b
    return Location(((x0 + x1) / 2, (y0 + y1) / 2, 0)) * slab((x1 - x0) / 2, (y1 - y0) / 2, r, d0, d1)


def reach(v, x: float, y: float, half: float, d0: float, d1: float, start: float = 0.0) -> Part:
    """Belka od boku obudowy do punktu (x, y); `start` skraca ją od strony punktu."""
    side = 1 if x > 0 else -1
    a, b = sorted((x + side * start, side * (v.IW + 0.1)))
    return box((a, y - half, d0, b, y + half, d1))


def arm(v, x: float, y: float, d1: float) -> Part:
    """Ramię przed płytką, z otworem na wkręt M2 od tyłu."""
    top = (Align.CENTER, Align.CENTER, Align.MAX)
    solid = reach(v, x, y, 2.2, p.FACE, d1) + Location((x, y, -p.FACE)) * Cylinder(2.2, d1 - p.FACE, align=top)
    return solid - Location((x, y, -p.FACE - 0.4)) * Cylinder(0.8, d1, align=top)


def rod(x: float, y: float, d: float, dx: int, dy: int, r: float, start: float, end: float) -> Part:
    """Walec wzdłuż śruby: od `start` do `end` mm w głąb od powierzchni ściany."""
    mid = (start + end) / 2
    turn = (90, 0, 0) if dy else (0, 90, 0)
    return Location((x + dx * mid, y + dy * mid, -d)) * Cylinder(r, end - start, rotation=turn)


def openings(v) -> Part:
    """Gniazda i karta. Te same otwory tnie się w przodzie i w tyle."""
    bottom, top = -v.L / 2, v.L / 2
    cut = box((v.USB_X - 5, bottom - 1, p.USB_AXIS - 2.1, v.USB_X + 5, bottom + p.WALL + 0.1, p.USB_AXIS + 2.1))
    cut += box((v.SD_X - 7, top - p.WALL - 0.1, p.SEAM - 1.6, v.SD_X + 7, top + 1, p.SEAM + 1.6))
    cut += box((v.SD_X - 6, top - 1.4, p.SEAM - 4.5, v.SD_X + 6, top + 1, p.SEAM + 4.5))  # wgłębienie na paznokcie
    for x in v.JACKS.values():
        r = p.JACK_D / 2 + 0.2  # wycięcie otwarte od przodu: DAC wkłada się od strony plexi
        cut += rod(x, bottom, p.JACK_AXIS, 0, 1, r, -1, p.WALL + 2.7)
        cut += box((x - r, bottom - 1, p.FACE - 1, x + r, bottom + p.WALL + 2.7, p.JACK_AXIS))
    return cut


def slots(v) -> Part:
    """W zakładce tyłu otwory są otwarte od przodu, żeby tył wszedł na wystające USB-C i kartę."""
    bottom, top = -v.L / 2, v.L / 2
    widths = [(v.USB_X, 5.0, bottom), (v.SD_X, 7.0, top)]
    return Part() + [box((x - w, y - 3, SEAM_IN - 1, x + w, y + 3, p.SEAM)) for x, w, y in widths]


def plexi(v) -> Part:
    """Przezroczysty przód wycinany laserem. Jedyny otwór jest na kółko."""
    return Part((slab(v.W / 2, v.L / 2, p.R, 0, p.PLEXI) - Location((*v.WHEEL, 0)) * Cylinder(p.WHEEL_D / 2 + 0.5, 6)).wrapped)


def shelf(v) -> Part:
    """Półka DAC-a: podpiera płytkę od tyłu z dołu i z lewej, a brzegiem nie daje jej wypaść z gniazdami."""
    x0, y0, _, x1, _, d1 = v.DAC
    wall, floor, end = -v.IW, -v.IL, min(x1, v.CHARGER[0] - 0.5)
    part = box((wall - 0.1, floor - 0.1, 5.0, end, y0 - 0.2, SEAM_IN))             # brzeg dolny
    part += box((wall + p.FIT, floor + p.FIT, SEAM_IN - 1, end, y0 - 0.2, d1 + 1.5))
    part += box((wall + p.FIT, floor + p.FIT, d1 + 0.05, end, y0 + 2, d1 + 1.5))   # półka dolna
    up = v.BATTERY[1] - 1.2
    part += box((wall - 0.1, floor - 0.1, 5.0, x0 - 0.2, up, SEAM_IN))             # to samo z lewej
    part += box((wall + p.FIT, floor + p.FIT, SEAM_IN - 1, x0 - 0.2, up, d1 + 1.5))
    part += box((wall + p.FIT, floor + p.FIT, d1 + 0.05, x0 + 2, up, d1 + 1.5))
    for x, y, _, dy in v.SCREWS:
        if dy > 0:  # miejsce na gniazda śrub w tyle
            part -= box((x - 3.4, floor - 1, SEAM_IN, x + 3.4, floor + 5, p.SEAM))
    room = slab(v.IW + 0.1, v.IL + 0.1, p.R - p.WALL + 0.1, 0, SEAM_IN)  # głębiej jest już zakładka tyłu
    return part & (room + slab(v.IW - p.FIT, v.IL - p.FIT, p.R - p.WALL - p.FIT, SEAM_IN - 0.1, p.SEAM))


def front(v) -> Part:
    """Ramka pod plexi. Trzyma ekran i kółko na ramionach, a DAC na półce."""
    shell = slab(v.W / 2, v.L / 2, p.R, p.FACE, p.SEAM)
    shell -= slab(v.IW, v.IL, p.R - p.WALL, 0, p.SEAM + 1)
    shell -= slab(v.IW + 1, v.IL + 1, p.R - p.WALL + 1, SEAM_IN, p.SEAM + 1)
    for x, y in v.LCD_HOLES:
        shell += arm(v, x, y, p.LCD_PCB_D)
    for x, y in v.WHEEL_HOLES:
        shell += arm(v, x, y, v.WHEEL_PCB[2])
        shell += reach(v, x, y, 2.2, p.FACE, SEAM_IN, 2.8)  # obok płytki ramię jest głębsze, więc sztywne
    dac_top, hole_y = v.DAC[4], min(y for _, y in v.WHEEL_HOLES)
    for side in (-1, 1):  # opór dla wtyczek wpychanych w gniazda
        a, b = sorted((side * 18.04, side * (v.IW - p.FIT)))
        b = min(b, v.DAC[3])
        if b - a > 1:
            shell += box((a, dac_top + 0.2, SEAM_IN - 1.5, b, hole_y, v.DAC[5]))
    shell += shelf(v)
    for x, y, dx, dy in v.SCREWS:
        shell -= rod(x, y, p.SCREW_D, dx, dy, 1.1, -1, 1.2)
    return Part((shell - openings(v)).wrapped)


def back(v) -> Part:
    """Trzyma Pi na wkrętach, ładowarkę na kołkach i przyklejone ogniwo."""
    floor = p.DEPTH - p.BACK
    shell = slab(v.W / 2, v.L / 2, p.R, p.SEAM, p.DEPTH)
    shell = chamfer(shell.faces().sort_by(Axis.Z)[0].edges(), 0.8)
    shell += slab(v.IW + 1 - p.FIT, v.IL + 1 - p.FIT, p.R - p.WALL + 1 - p.FIT, SEAM_IN + p.FIT, p.SEAM + 0.5)
    shell -= slab(v.IW, v.IL, p.R - p.WALL, 0, floor)
    for x, y, dx, dy in v.SCREWS:
        inner = 1.8 if y > 0 and dy else 2.3  # nad ogniwem jest ciaśniej
        ix, iy = x + dx * (p.WALL - 0.1), y + dy * (p.WALL - 0.1)
        a, b = (ix - 3 * abs(dy), iy - 3 * abs(dx)), (ix + 3 * abs(dy) + dx * inner, iy + 3 * abs(dx) + dy * inner)
        shell += box((min(a[0], b[0]), min(a[1], b[1]), SEAM_IN + p.FIT, max(a[0], b[0]), max(a[1], b[1]), floor))
        shell -= rod(x, y, p.SCREW_D, dx, dy, 0.85, 0, p.WALL + inner + 1)
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    for x, y in v.PI_HOLES:  # słupki z kołkiem przez płytkę; koniec kołka stapia się lutownicą
        shell += Location((x, y, -floor - 0.1)) * Cylinder(2.2, floor + 0.1 - p.PI_PCB_D, align=up)
        shell += Location((x, y, -floor - 0.1)) * Cylinder(1.1, floor + 0.1 - p.PI_D[0] + 0.6, align=up)
    for x, y in v.CHARGER_HOLES:
        shell += Location((x, y, -floor - 0.1)) * Cylinder(2.2, floor + 0.1 - p.CHARGER_D[1], align=up)
        shell += Location((x, y, -floor - 0.1)) * Cylinder(1.1, floor + 0.1 - p.CHARGER_D[1] + 2.4, align=up)
    return Part((shell - openings(v) - slots(v)).wrapped)


def components(v) -> dict[str, Part]:
    """Uproszczone bryły prawdziwych części, do sprawdzania kolizji i rysunków."""
    x0, y0, d0, x1, y1, _ = v.DAC
    dac = board(v.DAC) + box((x0 + 1, y0 + p.JACK_LONG, p.DAC_LOW, x1 - 1, y1 - 1, d0))
    for x in v.JACKS.values():
        dac += box((x - 3.5, y0, p.DAC_JACKS, x + 3.5, y0 + p.JACK_LONG, d0))
        dac += rod(x, y0, p.JACK_AXIS, 0, -1, 2.5, -1, p.JACK_OUT)
    screen = board(v.LCD)
    for x, y in v.LCD_HOLES:  # rogi płytki są wolne: tu wchodzą ramiona
        screen -= reach(v, x, y, 2.4, p.LCD_D[0] - 1, p.LCD_PCB_D, -2.4)
    x0, y0, d0, x1, y1, d1 = v.CHARGER
    charger = board(v.CHARGER) + box((v.USB_X - 4.5, y0 - 1, p.USB_AXIS - 1.6, v.USB_X + 4.5, y0 + 7, p.USB_AXIS + 1.6))
    for x, y in v.CHARGER_HOLES:
        charger -= Location((x, y, -d1)) * Cylinder(1.25, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    card = box((v.SD_X - 5.5, v.PI[4] - 5, p.PI_PCB_D + 0.2, v.SD_X + 5.5, v.PI[4] + 2.5, p.PI_PCB_D + 1.2))
    pi = board((*v.PI[:2], p.PI_D[0], *v.PI[3:5], p.PI_PCB_D), 3.5) + board((*v.PI[:2], p.PI_PCB_D, *v.PI[3:]), 3.5)
    for x, y in v.PI_HOLES:  # przy otworach nie ma elementów, a płytka ma otwór na kołek
        pi -= Location((x, y, -(p.PI_PCB_D + p.PI_D[1]) / 2)) * Cylinder(2.6, p.PI_D[1] - p.PI_PCB_D + 0.01)
        pi -= Location((x, y, 0)) * Cylinder(1.25, 2 * p.DEPTH)
    wheel = board(v.WHEEL_PCB) + Location((*v.WHEEL, (p.WHEEL_PROUD - 5) / 2)) * Cylinder(p.WHEEL_D / 2, p.WHEEL_H)
    for r in (11.45, 4.05):  # granice pierścienia i środkowego przycisku
        wheel -= Location((*v.WHEEL, p.WHEEL_PROUD)) * (Cylinder(r + 0.2, 0.8) - Cylinder(r - 0.2, 0.8))
    return {"ekran": screen, "kółko": wheel,
            "Raspberry Pi": pi + card, "DAC": dac, "ładowarka": charger, "ogniwo": board(v.BATTERY, 1.0)}


if __name__ == "__main__":
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    for kind in p.VERSIONS:
        v = p.layout(kind)
        for name, part in ((f"{kind}-przod", front(v)), (f"{kind}-tyl", back(v))):
            export_stl(part, str(out / f"{name}.stl"), tolerance=0.05, angular_tolerance=0.3)
            export_step(part, str(out / f"{name}.step"))
            print(name, f"{part.volume / 1000:.1f} cm³")
        sheet = ExportDXF()
        sheet.add_shape(plexi(v).faces().sort_by(Axis.Z)[-1])
        sheet.write(str(out / f"{kind}-plexi.dxf"))
