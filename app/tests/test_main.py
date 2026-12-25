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


class Spy:
    awake = True

    def __init__(self):
        self.times = []

    def handle(self, event, at=None):
        self.times.append(at)

    def tick(self):
        pass

    def view(self):
        return None


def test_kernel_time_is_used_only_when_it_matches_the_clock(pipe):
    r, w = pipe
    menu = Spy()
    os.write(w, packet(EV_REL, 0, 1, sec=99, usec=500000) + packet(EV_REL, 0, 1, sec=1_800_000_000))
    run_once(menu, Recorder(), [r], last_tick=100.0, clock=lambda: 100.0)
    assert menu.times == [99.5, None]  # druga to czas zegarowy, gdy jądro nie przyjęło zegara monotonicznego


def test_vanished_input_device_is_dropped(pipe, monkeypatch):
    import errno
    import diypod.__main__ as main
    r, w = pipe
    os.write(w, b"x")
    def gone(fd, n):
        raise OSError(errno.ENODEV, "No such device")
    monkeypatch.setattr(main.os, "read", gone)
    inputs = [os.dup(r)]  # pętla sama zamyka utracone urządzenie
    run_once(Menu(FakePlayer(), FakeSystem()), Recorder(), inputs, last_tick=0.0, clock=lambda: 0.0)
    assert inputs == []
