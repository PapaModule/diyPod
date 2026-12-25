"""Widok → obraz 320×240, w stylu ostatnich iPodów Classic."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from diypod.menu import ListView, MessageView, NowView

W, H, TITLE, ROW = 320, 240, 24, 27
ROWS = (H - TITLE) // ROW
HALF, MARGIN = W // 2, 8
COVER = 120
# Pełne kolory zamiast przejść: ekran ma 16 bitów i gradient dałby widoczne pasy.
PAPER, INK, FAINT = (255, 255, 255), (16, 16, 16), (96, 100, 106)
BAR, SHADE, BLUE = (214, 218, 222), (206, 211, 216), (28, 108, 200)
_FILE = str(Path(__file__).parent / "fonts" / "LiberationSans-Bold.ttf")
FONT = ImageFont.truetype(_FILE, 16)
SMALL = ImageFont.truetype(_FILE, 13)
NOTE = ImageFont.truetype(_FILE, 72)


def fit(text: str, font, width: int) -> str:
    if font.getlength(text) <= width:
        return text
    low, high = 0, len(text)  # połowienie: znak po znaku długie tytuły zacinały kółko
    while low < high:
        mid = (low + high + 1) // 2
        low, high = (mid, high) if font.getlength(text[:mid] + "…") <= width else (low, mid - 1)
    return text[:low].rstrip() + "…"


def wrap(text: str, font, width: int) -> list[str]:
    """Najwyżej dwa wiersze, w razie potrzeby skrócone."""
    words = text.split()
    n = len(words)
    while n > 1 and font.getlength(" ".join(words[:n])) > width:
        n -= 1
    lines = [" ".join(words[:n]), " ".join(words[n:])]
    return [fit(line, font, width) for line in lines if line] or [""]


def window(count: int, selected: int, size: int) -> range:
    """Widoczny fragment listy z zaznaczeniem możliwie pośrodku."""
    start = max(0, min(selected - size // 2, count - size))
    return range(start, min(start + size, count))


def render(view: ListView | NowView | MessageView) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    if isinstance(view, ListView):
        _list(img, draw, view)
    elif isinstance(view, NowView):
        _now(img, draw, view)
    else:
        draw.text((W / 2, H / 2), fit(view.text, FONT, W - 2 * MARGIN), INK, FONT, anchor="mm")
    return img


def _title(draw, text: str, playing: bool | None, width: int = W, right: str = "") -> None:
    draw.rectangle((0, 0, width, TITLE - 1), BAR)
    end = width - MARGIN
    if playing is not None:
        end -= 10
        if playing:
            draw.polygon([(end, 6), (end, 17), (end + 10, 11.5)], BLUE)
        else:
            draw.rectangle((end + 1, 6, end + 3, 17), BLUE)
            draw.rectangle((end + 7, 6, end + 9, 17), BLUE)
        end -= MARGIN
    if right:
        draw.text((end, TITLE / 2), right, FAINT, SMALL, anchor="rm")
        end -= SMALL.getlength(right) + MARGIN
    draw.text((MARGIN, TITLE / 2), fit(text, FONT, end - MARGIN), INK, FONT, anchor="lm")


def _list(img, draw, view: ListView) -> None:
    width = HALF if view.split else W
    _title(draw, view.title, view.playing, width)
    long = len(view.rows) > ROWS
    end = width - (8 if long else 0)
    visible = window(len(view.rows), view.selected, ROWS)
    for line, i in enumerate(visible):
        on, top = i == view.selected, TITLE + line * ROW
        middle, left, text = top + ROW / 2, MARGIN, view.rows[i]
        ink, right = PAPER if on else INK, end - MARGIN
        if on:
            draw.rectangle((0, top, end - 1, top + ROW - 1), BLUE)
            if view.arrow:
                draw.line([(right - 5, middle - 5), (right, middle), (right - 5, middle + 5)], ink, 2)
                right -= 12
        if text.startswith("✓ "):  # czcionka nie ma tego znaku
            draw.line([(left, middle), (left + 4, middle + 4), (left + 11, middle - 5)], ink, 2)
            left, text = left + 18, text[2:]
        draw.text((left, middle), fit(text, FONT, right - left), ink, FONT, anchor="lm")
    if long:
        room, size = H - TITLE, max(16, (H - TITLE) * ROWS // len(view.rows))
        top = TITLE + (room - size) * visible.start // (len(view.rows) - ROWS)
        draw.rectangle((W - 6, TITLE, W - 1, H), BAR)
        draw.rectangle((W - 5, top + 1, W - 2, top + size - 2), FAINT)
    if view.letter:
        draw.rounded_rectangle((W / 2 - 45, H / 2 - 45, W / 2 + 45, H / 2 + 45), 12, INK)
        draw.text((W / 2, H / 2), view.letter, PAPER, NOTE, anchor="mm")
    if view.split:
        _cover(img, draw, (HALF, 0, W, H), view.cover)


@lru_cache(maxsize=4)
def _picture(data: bytes, size: tuple[int, int]) -> Image.Image | None:
    try:
        return ImageOps.fit(Image.open(BytesIO(data)).convert("RGB"), size)
    except OSError:
        return None


def _cover(img, draw, box: tuple[int, int, int, int], data: bytes | None) -> None:
    picture = _picture(data, (box[2] - box[0], box[3] - box[1])) if data else None
    if picture:
        img.paste(picture, box[:2])
        return
    draw.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), SHADE)
    draw.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), "♪", PAPER, NOTE, anchor="mm")


def _time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    return f"{m // 60}:{m % 60:02d}:{s:02d}" if m >= 60 else f"{m}:{s:02d}"


def _now(img, draw, view: NowView) -> None:
    now = view.now
    _title(draw, "Teraz odtwarzane", now.playing, right=view.output)
    top = TITLE + 14
    _cover(img, draw, (MARGIN, top, MARGIN + COVER, top + COVER), view.cover)
    left, y = MARGIN + COVER + 12, top + 12
    width = W - MARGIN - left
    lines = [(text, FONT, INK) for text in wrap(now.track.title, FONT, width)]
    lines += [(fit(now.track.artist, SMALL, width), SMALL, FAINT), (fit(now.track.album, SMALL, width), SMALL, FAINT)]
    if now.count:
        lines.append((f"{now.position} z {now.count}", SMALL, FAINT))
    for text, font, ink in lines:
        draw.text((left, y), text, ink, font, anchor="lm")
        y += 22
    elapsed = min(now.elapsed, now.duration) if now.duration > 0 else now.elapsed
    draw.text((MARGIN, 184), _time(elapsed), INK, SMALL, anchor="lm")
    if now.duration > 0:
        draw.text((W - MARGIN, 184), f"-{_time(now.duration - elapsed)}", INK, SMALL, anchor="rm")
    _bar(draw, 184, elapsed / now.duration if now.duration > 0 else 0, 64, W - 64)
    draw.text((MARGIN, 216), f"Głośność {now.volume}", INK, SMALL, anchor="lm")
    _bar(draw, 216, now.volume / 100, 104, W - MARGIN)


def _bar(draw, middle: int, part: float, left: int, right: int) -> None:
    draw.rectangle((left, middle - 5, right, middle + 5), SHADE)
    if part > 0:
        draw.rectangle((left, middle - 5, left + (right - left) * part, middle + 5), BLUE)
