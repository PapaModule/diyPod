"""Obudowa diyPod w wersji z ekranem 2,4″ i 2″. `python case.py` zapisuje STL i STEP w out/."""
from pathlib import Path

from build123d import (Align, Axis, Box, Cylinder, Location, Part, RectangleRounded, chamfer, export_step, export_stl,
                       extrude)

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


def post(x: float, y: float, d1: float, r: float = 2.2, hole: float = 0.8) -> Part:
    """Słupek od lica do płytki, z otworem na wkręt M2."""
    top = (Align.CENTER, Align.CENTER, Align.MAX)
    solid = Location((x, y, -p.FACE + 0.1)) * Cylinder(r, d1 - p.FACE + 0.1, align=top)
    return solid - Location((x, y, -p.FACE - 0.5)) * Cylinder(hole, d1, align=top)


def drilled(part: Part, holes, d0: float, d1: float) -> Part:
    """Wokół otworów płytki nie ma elementów: tu wchodzą słupki."""
    for x, y in holes:
        part -= Location((x, y, -d0)) * Cylinder(2.4, d1 - d0, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return part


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
    for x in v.JACKS.values():
        cut += rod(x, bottom, p.JACK_AXIS, 0, 1, p.JACK_D / 2 + 0.2, -1, p.WALL + 0.1)
    return cut


def slots(v) -> Part:
    """W zakładce tyłu otwory są otwarte od przodu, żeby tył wszedł na wystające gniazda i kartę."""
    bottom, top = -v.L / 2, v.L / 2
    widths = [(v.USB_X, 5.0, bottom), (v.SD_X, 7.0, top)] + [(x, p.JACK_D / 2 + 0.2, bottom) for x in v.JACKS.values()]
    return Part() + [box((x - w, y - 3, SEAM_IN - 1, x + w, y + 3, p.SEAM)) for x, w, y in widths]


def front(v) -> Part:
    """Trzyma ekran, kółko i DAC."""
    shell = slab(v.W / 2, v.L / 2, p.R, 0, p.SEAM)
    shell = chamfer(shell.faces().sort_by(Axis.Z)[-1].edges(), 0.8)
    shell -= slab(v.IW, v.IL, p.R - p.WALL, p.FACE, p.SEAM + 1)
    shell -= slab(v.IW + 1, v.IL + 1, p.R - p.WALL + 1, SEAM_IN, p.SEAM + 1)
    x0, y0, x1, y1 = v.LCD_ACTIVE
    shell -= box((x0 - 0.4, y0 - 0.4, -1, x1 + 0.4, y1 + 0.4, p.FACE + 1))
    shell -= Location((*v.WHEEL, 0)) * Cylinder(p.WHEEL_D / 2 + 0.5, 6)
    for holes, depth in ((v.LCD_HOLES, p.LCD_PCB_D), (v.WHEEL_HOLES, v.WHEEL_PCB[2])):
        for x, y in holes:
            shell += post(x, y, depth)
    for x, y, dx, dy in v.SCREWS:
        shell -= rod(x, y, p.SCREW_D, dx, dy, 1.1, -1, 1.2)
    return Part((shell - openings(v)).wrapped)


def back(v) -> Part:
    """Trzyma Pi na wkrętach, ładowarkę na kołkach i przyklejone ogniwo."""
    floor = p.DEPTH - p.FACE
    shell = slab(v.W / 2, v.L / 2, p.R, p.SEAM, p.DEPTH)
    shell = chamfer(shell.faces().sort_by(Axis.Z)[0].edges(), 0.8)
    shell += slab(v.IW + 1 - p.FIT, v.IL + 1 - p.FIT, p.R - p.WALL + 1 - p.FIT, SEAM_IN + p.FIT, p.SEAM + 0.5)
    shell -= slab(v.IW, v.IL, p.R - p.WALL, 0, floor)
    for x, y, dx, dy in v.SCREWS:
        reach = 1.8 if y > 0 and dy else 2.3  # nad ogniwem jest ciaśniej
        ix, iy = x + dx * (p.WALL - 0.1), y + dy * (p.WALL - 0.1)
        a, b = (ix - 3 * abs(dy), iy - 3 * abs(dx)), (ix + 3 * abs(dy) + dx * reach, iy + 3 * abs(dx) + dy * reach)
        shell += box((min(a[0], b[0]), min(a[1], b[1]), SEAM_IN + p.FIT, max(a[0], b[0]), max(a[1], b[1]), floor))
        shell -= rod(x, y, p.SCREW_D, dx, dy, 0.85, 0, p.WALL + reach + 1)
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    for x, y in v.PI_HOLES:
        shell += Location((x, y, -floor - 0.1)) * Cylinder(2.2, floor + 0.1 - p.PI_PCB_D, align=up)
        shell -= Location((x, y, -p.PI_PCB_D - 3.2)) * Cylinder(0.8, 4, align=up)  # zostaje 0,8 mm pleców
    for x, y in v.CHARGER_HOLES:
        shell += Location((x, y, -floor - 0.1)) * Cylinder(2.2, floor + 0.1 - p.CHARGER_D[1], align=up)
        shell += Location((x, y, -floor - 0.1)) * Cylinder(1.1, floor + 0.1 - p.CHARGER_D[1] + 2.4, align=up)
    return Part((shell - openings(v) - slots(v)).wrapped)


def components(v) -> dict[str, Part]:
    """Uproszczone bryły prawdziwych części, do sprawdzania kolizji i rysunków."""
    dac = board(v.DAC) + box(v.JACK_ZONE)
    for x in v.JACKS.values():
        dac += rod(x, v.DAC[1], p.JACK_AXIS, 0, -1, 2.5, -1, p.JACK_OUT)
    x0, y0, d0, x1, y1, d1 = v.CHARGER
    charger = board(v.CHARGER) + box((v.USB_X - 4.5, y0 - 1, p.USB_AXIS - 1.6, v.USB_X + 4.5, y0 + 7, p.USB_AXIS + 1.6))
    for x, y in v.CHARGER_HOLES:
        charger -= Location((x, y, -d1)) * Cylinder(1.25, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    card = box((v.SD_X - 5.5, v.PI[4] - 5, p.SEAM - 0.5, v.SD_X + 5.5, v.PI[4] + 2.5, p.SEAM + 0.5))
    wheel = board(v.WHEEL_PCB) + Location((*v.WHEEL, (p.WHEEL_PROUD - 5) / 2)) * Cylinder(p.WHEEL_D / 2, p.WHEEL_H)
    for r in (11.45, 4.05):  # granice pierścienia i środkowego przycisku
        wheel -= Location((*v.WHEEL, p.WHEEL_PROUD)) * (Cylinder(r + 0.2, 0.8) - Cylinder(r - 0.2, 0.8))
    return {"ekran": drilled(board(v.LCD), v.LCD_HOLES, p.LCD_D[0], p.LCD_PCB_D), "kółko": wheel,
            "Raspberry Pi": board(v.PI, 3.5) + card, "DAC": dac, "ładowarka": charger, "ogniwo": board(v.BATTERY, 1.0)}


if __name__ == "__main__":
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    for kind in p.VERSIONS:
        v = p.layout(kind)
        for name, part in ((f"{kind}-przod", front(v)), (f"{kind}-tyl", back(v))):
            export_stl(part, str(out / f"{name}.stl"), tolerance=0.05, angular_tolerance=0.3)
            export_step(part, str(out / f"{name}.step"))
            print(name, f"{part.volume / 1000:.1f} cm³")
