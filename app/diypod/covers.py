"""Okładka z pliku albo tagu → mały kwadrat, który szybko się wczytuje."""
from io import BytesIO

from PIL import Image, ImageOps

SIZE = 240
MAX_PIXELS = 25_000_000  # większy obraz po rozpakowaniu nie mieści się bezpiecznie w 512 MB pamięci Pi


def thumbnail(data: bytes) -> bytes | None:
    try:
        img = Image.open(BytesIO(data))
        img.draft("RGB", (SIZE, SIZE))  # JPEG rozpakowuje się od razu pomniejszony
        if img.width * img.height > MAX_PIXELS:
            return None
        out = BytesIO()
        ImageOps.fit(img.convert("RGB"), (SIZE, SIZE)).save(out, "JPEG", quality=88)
    except Exception:  # zepsuty plik z cudzej kolekcji zgłasza bardzo różne błędy, a każdy znaczy: brak okładki
        return None
    return out.getvalue()
