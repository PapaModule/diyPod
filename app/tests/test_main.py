import os

import pytest

from diypod.__main__ import NoSystem, run_once
from diypod.fake import FakePlayer, FakeSystem
from diypod.menu import Event, Menu, MessageView, SystemFailed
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
    assert p.calls == [("set_output", "DAC")]


def test_without_system_module_menu_says_so():
    menu = Menu(FakePlayer(), NoSystem())
    for _ in range(6):
        menu.handle(Event.CW)
    menu.handle(Event.SELECT)
    assert menu.view() == MessageView("Nie udało się wyłączyć")
    with pytest.raises(SystemFailed):
        NoSystem().import_start()
