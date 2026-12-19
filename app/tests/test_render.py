import pytest

from diypod.menu import ListView, MessageView, Now, NowView, Track
from diypod.render import FONT, INK, PAPER, fit, render, window

TRACK = Track("a.flac", "Zażółć gęślą jaźń " * 10, "Zespół Żółw", "Gęślą jaźń")


def now(elapsed=10.0, duration=200.0, volume=30):
    return NowView(Now(TRACK, elapsed, duration, True, volume), "DAC")


@pytest.mark.parametrize("view", [
    ListView("diyPod", ("Artyści", "Albumy"), 0),
    ListView("Utwory", tuple(f"Utwór {i}" for i in range(5000)), 4999),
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


def test_window_keeps_selection_visible():
    assert list(window(3, 2, 7)) == [0, 1, 2]
    for sel in range(5000):
        w = window(5000, sel, 7)
        assert sel in w and len(w) == 7 and w[0] >= 0 and w[-1] < 5000


def test_selected_row_is_inverted():
    img = render(ListView("diyPod", ("Artyści", "Albumy"), 1))
    assert img.getpixel((2, 30 + 15)) == PAPER
    assert img.getpixel((2, 60 + 15)) == INK


def test_long_rows_never_reach_the_right_edge():
    img = render(ListView("T" * 200, ("W" * 200, "W" * 200), 1))
    assert {img.getpixel((319, y)) for y in range(31, 60)} == {PAPER}


@pytest.mark.parametrize("elapsed,duration", [(0.0, 0.0), (500.0, 200.0), (3700.0, 7200.0)])
def test_odd_times_do_not_crash(elapsed, duration):
    render(now(elapsed, duration))
