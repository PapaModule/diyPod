"""Ekran i kółko na Raspberry Pi: framebuffer i zdarzenia wejścia z jądra."""
import fcntl
import glob
import os
import struct
from pathlib import Path

from PIL import Image, ImageChops

from diypod.menu import Event
from diypod.render import render

_PACKET = struct.Struct("llHHi")  # struct input_event w systemie 64-bitowym
_EV_KEY, _EV_REL = 1, 2
# 200 i 201 to play i pauza ze słuchawek Bluetooth (BlueZ, AVRCP)
_KEYS = {28: Event.SELECT, 1: Event.BACK, 163: Event.NEXT, 165: Event.PREV, 164: Event.PLAY, 200: Event.PLAY, 201: Event.PLAY}
_EVIOCSCLOCKID, _CLOCK_MONOTONIC = 0x400445A0, 1


def parse_timed(data: bytes) -> list[tuple[Event, float]]:
    """Zdarzenia razem z czasem z jądra."""
    events = []
    for sec, usec, kind, code, value in _PACKET.iter_unpack(data[:len(data) - len(data) % _PACKET.size]):
        at = sec + usec / 1e6
        if kind == _EV_REL:
            events += [(Event.CW if value > 0 else Event.CCW, at)] * abs(value)
        elif kind == _EV_KEY and value == 1 and code in _KEYS:
            events.append((_KEYS[code], at))
        elif kind == _EV_KEY and value == 0 and _KEYS.get(code) is Event.BACK:
            events.append((Event.BACK_RELEASE, at))  # menu mierzy, jak długo był wciśnięty
    return events


def parse_events(data: bytes) -> list[Event]:
    return [event for event, _ in parse_timed(data)]


def find_inputs() -> list[str]:
    return sorted(glob.glob("/dev/input/event*"))


def open_new(opened: dict[str, int], paths: list[str]) -> None:
    """Dołącza nowe urządzenia, np. przyciski słuchawek po połączeniu Bluetooth."""
    for path in paths:
        if path in opened:
            continue
        try:
            fd = os.open(path, os.O_RDONLY)
        except OSError:
            continue  # zniknęło albo brak uprawnień
        try:
            fcntl.ioctl(fd, _EVIOCSCLOCKID, struct.pack("i", _CLOCK_MONOTONIC))  # ten sam zegar co menu
        except OSError:
            pass  # zwykły plik albo stare jądro: pętla wtedy pominie czas z jądra
        opened[path] = fd


def find_framebuffer(root: Path = Path("/sys/class/graphics")) -> str:
    for name in sorted(Path(root).glob("fb*/name")):
        if any(driver in name.read_text() for driver in ("ili9341", "st7789v")):  # ekran 2,4″ albo 2″
            return f"/dev/{name.parent.name}"
    raise FileNotFoundError("Brak ekranu ili9341 ani st7789v, sprawdź dtoverlay w config.txt")


def to_rgb565(img: Image.Image) -> bytes:
    r, g, b = img.split()
    high = ImageChops.add(r.point(lambda v: v & 0xF8), g.point(lambda v: v >> 5))
    low = ImageChops.add(g.point(lambda v: (v << 3) & 0xE0), b.point(lambda v: v >> 3))
    return Image.merge("LA", (low, high)).tobytes()


class Screen:
    def __init__(self, framebuffer: str, backlights: list[str]):
        self._framebuffer = framebuffer
        self._backlights = backlights
        self._shown = None
        self._awake = None

    def update(self, view, awake: bool) -> None:
        if awake and view != self._shown:
            with open(self._framebuffer, "r+b", buffering=0) as fb:
                fb.write(to_rgb565(render(view)))
            self._shown = view
        if awake != self._awake:
            for path in self._backlights:
                try:
                    Path(path).write_text("0" if awake else "4")
                except OSError:
                    pass  # bez uprawnień ekran po prostu nie gaśnie
            self._awake = awake
