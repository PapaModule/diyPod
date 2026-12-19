from io import BytesIO

import pytest
from PIL import Image

from diypod.covers import SIZE, thumbnail


def picture(size=(600, 400), kind="JPEG", mode="RGB"):
    out = BytesIO()
    Image.new(mode, size, 200 if mode == "L" else None).save(out, kind)
    return out.getvalue()


@pytest.mark.parametrize("data", [picture(), picture((50, 50)), picture(kind="PNG", mode="RGBA"), picture(kind="PNG", mode="P"),
                                  picture(mode="CMYK"), picture(mode="L"), picture((3000, 3000))])
def test_every_cover_becomes_a_small_square(data):
    img = Image.open(BytesIO(thumbnail(data)))
    assert (img.size, img.mode, img.format) == ((SIZE, SIZE), "RGB", "JPEG")


@pytest.mark.parametrize("data", [b"", b"to nie jest obraz", picture()[:300], picture(kind="PNG")[:60]])
def test_broken_picture_means_no_cover(data):
    assert thumbnail(data) is None


def test_picture_too_big_for_the_memory_is_skipped():
    assert thumbnail(picture((6000, 6000), "PNG", "L")) is None
