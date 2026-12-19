import os

import pytest

from diypod.__main__ import NoSystem, load_levels, run_once, save_levels
from diypod.fake import FakePlayer, FakeSystem
from diypod.menu import Menu, MessageView, SystemFailed
from tests.test_menu import go
from tests.test_io_pi import EV_KEY, EV_REL, packet


class Recorder:
    def __init__(self):
        self.frames = []

    def update(self, view, awake):
        self.frames.append((view, awake))


@pytest.fixture
def pipe():
    r, w = os.pipe()
    yield r, w
    os.close(r)
    os.close(w)


def test_events_are_handled_together_and_drawn_once(pipe):
    r, w = pipe
    menu, screen = Menu(FakePlayer(), FakeSystem()), Recorder()
    os.write(w, packet(EV_REL, 0, 3) + packet(EV_REL, 0, -1))
    run_once(menu, screen, [r], last_tick=0.0, clock=lambda: 0.0)
    assert len(screen.frames) == 1
    assert menu.view().selected == 2


def test_tick_runs_every_half_second_even_while_wheel_turns(pipe):
    r, w = pipe
    p = FakePlayer()
    menu = Menu(p, FakeSystem())
    os.write(w, packet(EV_REL, 0, 1))
    assert run_once(menu, Recorder(), [r], last_tick=0.0, clock=lambda: 0.4) == 0.0
    assert p.calls == []
    os.write(w, packet(EV_REL, 0, 1))
    assert run_once(menu, Recorder(), [r], last_tick=0.0, clock=lambda: 0.5) == 0.5
    assert p.calls == [("set_volume", 30), ("set_output", "DAC")]


def test_without_system_module_menu_says_so():
    menu = Menu(FakePlayer(), NoSystem())
    go(menu, "Wyłącz")
    assert menu.view() == MessageView("Nie udało się wyłączyć")
    with pytest.raises(SystemFailed):
        NoSystem().import_start()


def test_levels_survive_restart(tmp_path):
    file = tmp_path / "glosnosc.json"
    save_levels(file, {"Słuchawki": 24, "Wyjście liniowe": 96, "Bluetooth": 40})
    assert load_levels(file) == {"Słuchawki": 24, "Wyjście liniowe": 96, "Bluetooth": 40}


@pytest.mark.parametrize("content", [None, "", "{", "[1]", '{"Słuchawki": 400}', '{"Słuchawki": "x"}', '{"Słuchawki": true}'])
def test_broken_levels_file_means_defaults(tmp_path, content):
    file = tmp_path / "glosnosc.json"
    if content is not None:
        file.write_text(content)
    assert load_levels(file) == {}


def test_unwritable_levels_do_not_stop_the_player(tmp_path):
    save_levels(tmp_path / "nie ma" / "glosnosc.json", {"Słuchawki": 24})
