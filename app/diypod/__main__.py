"""Pętla na urządzeniu: kółko → menu → ekran."""
import glob
import os
import select
import time

from diypod.io_pi import Screen, find_framebuffer, find_inputs, parse_events
from diypod.menu import Menu, SystemFailed
from diypod.player_mpd import MpdPlayer

TICK = 0.5


class NoSystem:
    """Do czasu system_pi.py: menu uczciwie mówi, że polecenie się nie udało."""

    def _fail(self, *_):
        raise SystemFailed

    bt_devices = bt_connect = import_start = import_stop = poweroff = _fail


def run_once(menu, screen, inputs: list[int], last_tick: float, clock=time.monotonic) -> float:
    ready, _, _ = select.select(inputs, [], [], max(0.0, last_tick + TICK - clock()))
    for fd in ready:
        for event in parse_events(os.read(fd, 4096)):
            menu.handle(event)
    if clock() - last_tick >= TICK:
        menu.tick()
        last_tick = clock()
    screen.update(menu.view(), menu.awake)
    return last_tick


def main() -> None:
    menu = Menu(MpdPlayer(), NoSystem())
    screen = Screen(find_framebuffer(), glob.glob("/sys/class/backlight/*/bl_power"))
    inputs = [os.open(path, os.O_RDONLY) for path in find_inputs()]
    last_tick = 0.0
    while True:
        last_tick = run_once(menu, screen, inputs, last_tick)


if __name__ == "__main__":
    main()
