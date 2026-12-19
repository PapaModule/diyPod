"""Pętla na urządzeniu: kółko → menu → ekran."""
import glob
import json
import os
import select
import time
from pathlib import Path

from diypod.io_pi import Screen, find_framebuffer, find_inputs, parse_events
from diypod.menu import LEVELS, Menu, SystemFailed
from diypod.player_mpd import MpdPlayer

TICK = 0.5
LEVELS_FILE = Path("/data/glosnosc.json")


class NoSystem:
    """Do czasu system_pi.py: menu uczciwie mówi, że polecenie się nie udało."""

    def _fail(self, *_):
        raise SystemFailed

    bt_devices = bt_connect = import_start = import_stop = poweroff = _fail


def load_levels(file: Path) -> dict[str, int]:
    """Zapamiętane poziomy wyjść. Zepsuty plik albo wartość spoza 0–100 oznacza poziom startowy."""
    try:
        saved = json.loads(file.read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(saved, dict):
        return {}
    return {name: saved[name] for name in LEVELS if type(saved.get(name)) is int and 0 <= saved[name] <= 100}


def save_levels(file: Path, levels: dict[str, int]) -> None:
    try:
        file.with_suffix(".tmp").write_text(json.dumps(levels, ensure_ascii=False))
        file.with_suffix(".tmp").replace(file)
    except OSError:
        pass  # bez zapisu urządzenie gra dalej, tylko po restarcie wraca starszy poziom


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
    menu = Menu(MpdPlayer(), NoSystem(), levels=load_levels(LEVELS_FILE), save=lambda levels: save_levels(LEVELS_FILE, levels))
    screen = Screen(find_framebuffer(), glob.glob("/sys/class/backlight/*/bl_power"))
    inputs = [os.open(path, os.O_RDONLY) for path in find_inputs()]
    last_tick = 0.0
    while True:
        last_tick = run_once(menu, screen, inputs, last_tick)


if __name__ == "__main__":
    main()
