import re
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from diypod import menu
from diypod.menu import ListView, MessageView, Now, NowView, Track
from diypod.render import FONT, H, HALF, ROW, ROWS, TITLE, W, fit, render, window, wrap

TRACK = Track("a.flac", "Zażółć gęślą jaźń " * 10, "Zespół Żółw", "Gęślą jaźń")


def now(elapsed=10.0, duration=200.0, volume=30):
    return NowView(Now(TRACK, elapsed, duration, True, volume, 3, 12), "Słuchawki")


def row_y(line):
    return TITLE + line * ROW + ROW // 2


@pytest.mark.parametrize("view", [
    ListView("diyPod", ("Artyści", "Albumy"), 0, arrow=True, split=True),
    ListView("Utwory", tuple(f"Utwór {i}" for i in range(5000)), 4999, playing=True),
    ListView("Wyjście audio", ("✓ Słuchawki", "Wyjście liniowe", "AirPods"), 0, playing=False),
    now(),
    MessageView("Czekam na odtwarzacz"),
])
def test_size_for_every_view(view):
    img = render(view)
    assert (img.size, img.mode) == ((320, 240), "RGB")


def test_long_title_is_shortened():
    s = fit("Zażółć gęślą jaźń " * 10, FONT, 290)
    assert s.endswith("…") and FONT.getlength(s) <= 290


def test_short_title_unchanged():
    assert fit("Łąka", FONT, 290) == "Łąka"


def test_title_wraps_to_two_lines():
    assert wrap("Łąka", FONT, 170) == ["Łąka"]
    lines = wrap("Wagon restauracyjny do Łodzi", FONT, 170)
    assert len(lines) == 2 and " ".join(lines) == "Wagon restauracyjny do Łodzi"
    for text in ("Zażółć gęślą jaźń " * 10, "W" * 200, ""):
        lines = wrap(text, FONT, 170)
        assert 1 <= len(lines) <= 2 and all(FONT.getlength(x) <= 170 for x in lines)


def test_window_keeps_selection_visible():
    assert list(window(3, 2, 7)) == [0, 1, 2]
    for sel in range(5000):
        w = window(5000, sel, 7)
        assert sel in w and len(w) == 7 and w[0] >= 0 and w[-1] < 5000


def test_selected_row_stands_out():
    img = render(ListView("diyPod", ("Artyści", "Albumy"), 1))
    assert img.getpixel((2, row_y(0))) == img.getpixel((2, row_y(5)))
    assert img.getpixel((2, row_y(1))) != img.getpixel((2, row_y(5)))


def test_main_menu_fits_without_scrolling():
    assert ROWS == 8 and TITLE + ROWS * ROW == H


def test_long_rows_never_reach_the_right_edge():
    img = render(ListView("T" * 200, ("W" * 200, "W" * 200), 1))
    assert len({img.getpixel((W - 1, y)) for y in range(TITLE + 1, TITLE + ROW)}) == 1


def test_split_menu_keeps_text_on_its_half():
    short = render(ListView("diyPod", ("A",), 0, arrow=True, split=True))
    long = render(ListView("T" * 200, ("W" * 200,), 0, arrow=True, split=True))
    right = (HALF, 0, W, H)
    assert short.crop(right).tobytes() == long.crop(right).tobytes()


def test_play_state_is_visible_in_lists():
    rows = ("A",)
    shots = {render(ListView("X", rows, 0, playing=p)).tobytes() for p in (None, True, False)}
    assert len(shots) == 3


def test_scroll_position_is_visible_only_in_long_lists():
    bar = (W - 6, TITLE, W, H)
    short = render(ListView("X", ("A",) * ROWS, 3)).crop((W - 6, TITLE, W, TITLE + ROW))
    top, bottom = (render(ListView("X", ("A",) * 100, i)).crop(bar) for i in (0, 99))
    assert len(short.getcolors()) == 1
    assert len(top.getcolors()) == 2 and top.tobytes() != bottom.tobytes()


@pytest.mark.parametrize("elapsed,duration", [(0.0, 0.0), (500.0, 200.0), (3700.0, 7200.0)])
def test_odd_times_do_not_crash(elapsed, duration):
    render(now(elapsed, duration))


def test_every_interface_character_is_in_the_font():
    missing = bytes(FONT.getmask("\uffff"))
    used = set("".join(re.findall(r'"([^"\n]*)"', Path(menu.__file__).read_text())) + "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ…–♪-:") - set(" ✓")
    assert [c for c in sorted(used) if bytes(FONT.getmask(c)) == missing] == []


def test_cover_is_drawn_in_menu_and_now_playing():
    out = BytesIO()
    Image.new("RGB", (240, 240), (200, 30, 30)).save(out, "JPEG")
    red = lambda px: px[0] > 150 and px[1] < 80
    menu_shot = render(ListView("X", ("A",), 0, split=True, cover=out.getvalue()))
    assert red(menu_shot.getpixel((HALF + 5, 5))) and red(menu_shot.getpixel((W - 2, H - 2)))
    assert red(render(NowView(now().now, "Wyjście liniowe", out.getvalue())).getpixel((60, 100)))


def test_broken_cover_shows_placeholder():
    plain, broken = (render(ListView("X", ("A",), 0, split=True, cover=c)) for c in (None, b"zepsute"))
    assert plain.tobytes() == broken.tobytes()


def test_letter_is_shown_over_the_list():
    rows = tuple("A" * 30)
    shots = {render(ListView("X", rows, 3, letter=x)).tobytes() for x in ("", "A", "B")}
    assert len(shots) == 3


def test_shortened_title_is_as_long_as_fits():
    text = "Symfonia nr 9 d-moll op. 125 „Chóralna”: IV. Finale. Presto – Allegro assai (Remastered 2019)"
    for width in (60, 150, 290):
        s = fit(text, FONT, width)
        kept = s[:-1]
        assert FONT.getlength(s) <= width
        assert FONT.getlength(text[:len(kept) + 1].rstrip() + "…") > width or text[len(kept)] == " "
