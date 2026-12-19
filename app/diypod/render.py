"""Widok → obraz 320×240."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from diypod.menu import ListView, MessageView, NowView

W, H, ROW = 320, 240, 30
ROWS = H // ROW - 1
MARGIN = 10
PAPER, INK, SHADE = (0xCF, 0xE0, 0xEC), (0x16, 0x20, 0x2A), (0x9F, 0xB6, 0xC6)
_FILE = str(Path(__file__).parent / "fonts" / "DejaVuSans.ttf")
FONT = ImageFont.truetype(_FILE, 17)
SMALL = ImageFont.truetype(_FILE, 14)


def fit(text: str, font, width: int) -> str:
    if font.getlength(text) <= width:
        return text
    while text and font.getlength(text + "…") > width:
        text = text[:-1]
    return text.rstrip() + "…"


def window(count: int, selected: int, size: int) -> range:
    """Widoczny fragment listy z zaznaczeniem możliwie pośrodku."""
    start = max(0, min(selected - size // 2, count - size))
    return range(start, min(start + size, count))


def render(view: ListView | NowView | MessageView) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    if isinstance(view, ListView):
        _list(draw, view)
    elif isinstance(view, NowView):
        _now(draw, view)
    else:
        draw.text((W / 2, H / 2), fit(view.text, FONT, W - 2 * MARGIN), INK, FONT, anchor="mm")
    return img


def _title(draw, text: str, right: str = "") -> None:
    room = W - 2 * MARGIN - (SMALL.getlength(right) + MARGIN if right else 0)
    draw.text((MARGIN, ROW / 2), fit(text, FONT, room), INK, FONT, anchor="lm")
    draw.text((W - MARGIN, ROW / 2), right, INK, SMALL, anchor="rm")
    draw.line((0, ROW - 1, W, ROW - 1), INK)


def _list(draw, view: ListView) -> None:
    _title(draw, view.title, f"{view.selected + 1}/{len(view.rows)}" if len(view.rows) > ROWS else "")
    for line, i in enumerate(window(len(view.rows), view.selected, ROWS), 1):
        on = i == view.selected
        if on:
            draw.rectangle((0, line * ROW, W, (line + 1) * ROW - 1), INK)
        draw.text((MARGIN, line * ROW + ROW / 2), fit(view.rows[i], FONT, W - 2 * MARGIN), PAPER if on else INK, FONT, anchor="lm")


def _time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    return f"{m // 60}:{m % 60:02d}:{s:02d}" if m >= 60 else f"{m}:{s:02d}"


def _now(draw, view: NowView) -> None:
    now, wide = view.now, W - 2 * MARGIN
    _title(draw, "Teraz odtwarzane" if now.playing else "Pauza", "Bluetooth" if view.output == "Bluetooth" else "Kabel")
    for y, text in ((64, now.track.title), (94, now.track.artist), (124, now.track.album)):
        draw.text((W / 2, y), fit(text, FONT, wide), INK, FONT, anchor="mm")
    part = min(max(now.elapsed / now.duration, 0), 1) if now.duration > 0 else 0
    _bar(draw, 158, part)
    draw.text((MARGIN, 182), _time(now.elapsed), INK, SMALL, anchor="lm")
    draw.text((W - MARGIN, 182), _time(now.duration), INK, SMALL, anchor="rm")
    draw.text((MARGIN, 216), f"Głośność {now.volume}", INK, SMALL, anchor="lm")
    _bar(draw, 211, now.volume / 100, left=130)


def _bar(draw, y: int, part: float, left: int = MARGIN) -> None:
    right = W - MARGIN
    draw.rectangle((left, y, right, y + 10), SHADE)
    if part > 0:
        draw.rectangle((left, y, left + (right - left) * part, y + 10), INK)
