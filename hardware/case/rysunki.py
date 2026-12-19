"""Rysunki i siatki z tych samych liczb co model: `python rysunki.py` odświeża pliki w dashboard/."""
import json
from pathlib import Path

import params as p
from case import back, components, front

REPO = Path(__file__).resolve().parents[2]
COLORS = {"ekran": "#26323c", "kółko": "#d3d4d8", "Raspberry Pi": "#57a773", "DAC": "#e8bf3a", "ładowarka": "#7a6fd0",
          "ogniwo": "#ef7fa9", "przód": "#f7f7f8", "tył": "#c9ccd2"}
PALE = {"ekran": "#cfe0ec", "kółko": "#d3d4d8", "Raspberry Pi": "#b9dcc0", "DAC": "#f6dc83", "ładowarka": "#d8d4f5",
        "ogniwo": "#f4a9c5"}
SHORT = {"Raspberry Pi": "Pi", "ładowarka": "USB‑C"}
S = 2.6  # piksele na milimetr


def mesh(part):
    vertices, faces = part.tessellate(0.1, 0.3)
    return {"v": [round(c, 2) for v in vertices for c in (v.X, v.Y, v.Z)], "f": [i for f in faces for i in f]}


def rect(x, y, w, h, fill, r=2.0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r * S:.1f}" fill="{fill}" {extra}/>'


def text(x, y, label, size=15, weight=600, anchor="middle"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{label}</text>'


def plan(ox, oy, parts, covered=False):
    """Rzut od przodu: obrys obudowy i części."""
    out = [rect(ox, oy, p.W * S, p.L * S, "#f7f7f8", p.R)]
    for name, b in parts:
        x, y = ox + (p.W / 2 + b[0]) * S, oy + (p.L / 2 - b[4]) * S
        w, h = (b[3] - b[0]) * S, (b[4] - b[1]) * S
        out += [rect(x, y, w, h, PALE[name]), text(x + w * (0.32 if covered and name == "ogniwo" else 0.5), y + h / 2 + 5, SHORT.get(name, name))]
    return out


def edge(ox, oy, kind):
    """Dolna krawędź z gniazdami."""
    out = [rect(ox, oy, p.W * S, p.DEPTH[kind] * S, "#f7f7f8", 1.5)]
    for x in p.JACKS.values():
        out.append(f'<circle cx="{ox + (p.W / 2 + x) * S:.1f}" cy="{oy + p.JACK_AXIS * S:.1f}" r="{1.75 * S:.1f}" fill="#16202a"/>')
    out.append(rect(ox + (p.W / 2 + p.USB_X - 4.5) * S, oy + (p.USB_AXIS - 1.6) * S, 9 * S, 3.2 * S, "#16202a", 1.5))
    return out + [text(ox + p.W * S + 8, oy + p.DEPTH[kind] * S / 2 + 5, f"{p.DEPTH[kind]:.0f} mm", 15, 600, "start")]


def layout() -> str:
    top, xs = 66, (60, 350, 660)
    out = []
    for x, title, note in zip(xs, ("Przód", "Cienka w środku", "Grubsza w środku"),
                              ("wspólny dla obu wersji", "ogniwo 2600 mAh obok Pi", "ogniwo 4000 mAh za Pi")):
        out += [text(x, 28, title, 20, 700, "start"), text(x, 50, note, 15, 400, "start")]
    out += plan(xs[0], top, [])
    x0, y0, x1, y1 = p.LCD_ACTIVE
    out += [rect(xs[0] + (p.W / 2 + x0) * S, top + (p.L / 2 - y1) * S, (x1 - x0) * S, (y1 - y0) * S, PALE["ekran"], 0.5),
            text(xs[0] + p.W * S / 2, top + (p.L / 2 - (y0 + y1) / 2) * S + 5, "ekran 49 × 37")]
    cx, cy = xs[0] + (p.W / 2 + p.WHEEL[0]) * S, top + (p.L / 2 - p.WHEEL[1]) * S
    for r, fill in ((p.WHEEL_D / 2, PALE["kółko"]), (11.45, "#e6e7ea"), (4.05, "#f7f7f8")):
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * S:.1f}" fill="{fill}"/>')
    out.append(text(cx, cy + (p.WHEEL_D / 2) * S + 20, "kółko 34 mm"))
    common = [("Raspberry Pi", p.PI), ("DAC", p.DAC), ("ładowarka", p.CHARGER)]
    out += plan(xs[1], top, [("ogniwo", p.BATTERY["thin"]), *common])
    out += plan(xs[2], top, [("ogniwo", p.BATTERY["deep"]), *common], covered=True)
    b = top + p.L * S
    out += [text(xs[0] + p.W * S / 2, b + 24, f"{p.W:.0f} mm"),
            f'<text transform="translate({xs[0] - 12} {top + p.L * S / 2}) rotate(-90)" font-size="15" font-weight="600" text-anchor="middle">{p.L:.0f} mm</text>',
            text(xs[0], b + 62, "Dolna krawędź:", 15, 600, "start"),
            text(xs[0], b + 82, "słuchawki, wyjście liniowe, USB‑C", 15, 400, "start")]
    out += edge(xs[1], b + 34, "thin") + edge(xs[2], b + 34, "deep")
    w, h = xs[2] + p.W * S + 80, b + 34 + p.DEPTH["deep"] * S + 20
    label = "Rzuty obudowy diyPod: przód z ekranem i kółkiem oraz rozmieszczenie części w cienkiej i grubszej wersji"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{label}" '
            'font-family="Helvetica, Arial, sans-serif" fill="#16202a">'
            f'<rect width="{w:.0f}" height="{h:.0f}" rx="10" fill="#fff"/><g stroke="#16202a" stroke-width="1.2">'
            + "".join(x for x in out if not x.startswith("<text")) + "</g>" + "".join(x for x in out if x.startswith("<text")) + "</svg>\n")


if __name__ == "__main__":
    (REPO / "dashboard/uklad.svg").write_text(layout())
    sets = {kind: {**components(kind), "tył": back(kind)} for kind in p.DEPTH}
    (REPO / "dashboard/obudowa.json").write_text(json.dumps(
        {"colors": COLORS, "front": mesh(front()), **{k: {n: mesh(q) for n, q in parts.items()} for k, parts in sets.items()}},
        ensure_ascii=False))
