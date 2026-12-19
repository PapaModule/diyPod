"""Rysunki i siatki z tych samych liczb co model: `python rysunki.py` odświeża pliki w dashboard/."""
import json
from pathlib import Path

import params as p
from case import back, components, front, plexi

REPO = Path(__file__).resolve().parents[2]
COLORS = {"ekran": "#26323c", "kółko": "#d3d4d8", "Raspberry Pi": "#57a773", "DAC": "#e8bf3a", "ładowarka": "#7a6fd0",
          "ogniwo": "#ef7fa9", "przód": "#f7f7f8", "tył": "#f7f7f8", "plexi": "#dcecf7"}
PALE = {"ekran": "#cfe0ec", "kółko": "#d3d4d8", "Raspberry Pi": "#b9dcc0", "DAC": "#f6dc83", "ładowarka": "#d8d4f5",
        "ogniwo": "#f4a9c5"}
SHORT = {"Raspberry Pi": "Pi"}
S = 2.5  # piksele na milimetr


def mesh(part):
    vertices, faces = part.tessellate(0.1, 0.3)
    return {"v": [round(c, 2) for v in vertices for c in (v.X, v.Y, v.Z)], "f": [i for f in faces for i in f]}


def rect(x, y, w, h, fill, r=2.0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r * S:.1f}" fill="{fill}" {extra}/>'


def text(x, y, label, size=15, weight=600, anchor="middle"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{label}</text>'


def at(v, ox, oy, b):
    """Prostokąt części (rzut od przodu) w pikselach: x, y, szerokość, wysokość."""
    return ox + (v.W / 2 + b[0]) * S, oy + (v.L / 2 - b[-2]) * S, (b[-3] - b[0]) * S, (b[-2] - b[1]) * S


def face(v, ox, oy):
    """Przód z wymiarami. Przez plexi widać DAC z gniazdami."""
    x, y, w, h = at(v, ox, oy, (v.LCD_ACTIVE[0], v.LCD_ACTIVE[1], 0, *v.LCD_ACTIVE[2:], 0))
    out = [rect(ox, oy, v.W * S, v.L * S, "#f7f7f8", p.R), rect(x, y, w, h, PALE["ekran"], 0.5),
           text(x + w / 2, y + h / 2 + 5, f"{v.image[0]:.0f} × {v.image[1]:.0f}")]
    x, y, w, h = at(v, ox, oy, v.DAC)
    out += [rect(x, y, w, h, PALE["DAC"]), text(x + w / 2, y + 24, "DAC")]
    for jack in v.JACKS.values():
        out.append(rect(ox + (v.W / 2 + jack - 3.5) * S, y + h - p.JACK_LONG * S, 7 * S, p.JACK_LONG * S, "#fff3c4", 0.5))
    cx, cy = ox + v.W * S / 2, oy + (v.L / 2 - v.WHEEL[1]) * S
    for r, fill in ((p.WHEEL_D / 2, PALE["kółko"]), (11.45, "#e6e7ea"), (4.05, "#f7f7f8")):
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * S:.1f}" fill="{fill}"/>')
    return out + [text(cx, oy + v.L * S + 22, f"{v.W:.0f} mm"),
                  f'<text transform="translate({ox - 10:.1f} {oy + v.L * S / 2:.1f}) rotate(-90)" font-size="15" '
                  f'font-weight="600" text-anchor="middle">{v.L:.0f} mm</text>']


def inside(v, ox, oy):
    """Części w środku, widziane od przodu. DAC jest bliżej przodu, więc leży na wierzchu."""
    out = [rect(ox, oy, v.W * S, v.L * S, "#f7f7f8", p.R)]
    for name, b in (("ogniwo", v.BATTERY), ("Raspberry Pi", v.PI), ("ładowarka", v.CHARGER), ("DAC", v.DAC)):
        x, y, w, h = at(v, ox, oy, b)
        out.append(rect(x, y, w, h, PALE[name]))
        if name == "ładowarka":  # DAC ją częściowo zasłania, więc podpis idzie pionowo przy ścianie
            out.append(f'<text transform="translate({x + w - 9:.1f} {y + h / 2:.1f}) rotate(-90)" font-size="13" '
                       'font-weight="600" text-anchor="middle">ładowarka</text>')
        else:
            out.append(text(x + w / 2, y + h / 2 + 5, SHORT.get(name, name)))
    return out


def edge(v, ox, oy):
    """Dolna krawędź z gniazdami."""
    out = [rect(ox, oy, v.W * S, p.DEPTH * S, "#f7f7f8", 1.5), rect(ox, oy, v.W * S, p.PLEXI * S, COLORS["plexi"], 0.5)]
    for x in v.JACKS.values():
        out.append(f'<circle cx="{ox + (v.W / 2 + x) * S:.1f}" cy="{oy + p.JACK_AXIS * S:.1f}" r="{1.75 * S:.1f}" fill="#16202a"/>')
    out.append(rect(ox + (v.W / 2 + v.USB_X - 4.5) * S, oy + (p.USB_AXIS - 1.6) * S, 9 * S, 3.2 * S, "#16202a", 1.5))
    return out + [text(ox + v.W * S + 8, oy + p.DEPTH * S / 2 + 5, f"{p.DEPTH:g} mm".replace(".", ","), 15, 600, "start")]


def drawing() -> str:
    top, out, x = 66, [], 40
    for kind in p.VERSIONS:
        v = p.layout(kind)
        out += [text(x, 28, f"Wersja {v.name}", 20, 700, "start"),
                text(x, 50, f"ogniwo {v.mah} mAh, {v.cell[1]:g} × {v.cell[0]:g} × {v.cell[2]:g} mm".replace(".", ","), 15, 400, "start")]
        x2 = x + v.W * S + 22
        out += face(v, x, top) + inside(v, x2, top) + edge(v, x2, top + v.L * S + 16)
        x = x2 + v.W * S + 96
    w, h = x - 30, top + p.layout("24").L * S + 16 + p.DEPTH * S + 20
    label = "Rzuty obudowy diyPod w dwóch wersjach: przód, rozmieszczenie części w środku i dolna krawędź z gniazdami"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{label}" '
            'font-family="Helvetica, Arial, sans-serif" fill="#16202a">'
            f'<rect width="{w:.0f}" height="{h:.0f}" rx="10" fill="#fff"/><g stroke="#16202a" stroke-width="1.2">'
            + "".join(q for q in out if not q.startswith("<text")) + "</g>" + "".join(q for q in out if q.startswith("<text")) + "</svg>\n")


def model(kind):
    v = p.layout(kind)
    x0, y0, x1, y1 = v.LCD_ACTIVE
    meshes = {"przód": front(v), **components(v), "tył": back(v), "plexi": plexi(v)}
    return {"screen": [x1 - x0, y1 - y0, (y0 + y1) / 2], "parts": {n: mesh(q) for n, q in meshes.items()}}


if __name__ == "__main__":
    (REPO / "dashboard/uklad.svg").write_text(drawing())
    (REPO / "dashboard/obudowa.json").write_text(json.dumps(
        {"colors": COLORS, "versions": {k: model(k) for k in p.VERSIONS}}, ensure_ascii=False))
