"""Przykładowy odtwarzacz i system: do testów i symulatora na Macu."""
from diypod.menu import Album, BtDevice, Now, PlayerUnavailable, SystemFailed, Track

_ALBUMS = {
    ("Zespół Żółw", "Gęślą jaźń"): ["Świt nad Łabą", "Źdźbło", "Ćma i żarówka", "Pożegnanie"],
    ("Zespół Żółw", "Koncert w stodole"): ["Wstęp", "Źdźbło (na żywo)", "Bis"],
    ("Nocny Ekspres", "Peron trzeci"): ["Odjazd", "Wagon restauracyjny", "Semafor"],
    ("Nocny Ekspres", "Ostatnia stacja"): ["Mgła", "Bardzo długi tytuł utworu, który na pewno nie zmieści się na ekranie"],
    ("Anna Przykładowa", "Szum"): ["Fala", "Odpływ", "Wydmy", "Latarnia", "Sztorm", "Cisza", "Brzeg", "Muszla", "Mewa"],
}
DEMO = [
    Track(f"{artist}/{album}/{i:02d}.flac", title, artist, album)
    for (artist, album), titles in _ALBUMS.items()
    for i, title in enumerate(titles, 1)
]


class FakePlayer:
    def __init__(self, tracks: list[Track] = DEMO):
        self.library = list(tracks)
        self.calls: list[tuple] = []
        self.down = False
        self.queue: list[Track] = []
        self.index = 0
        self.playing = False
        self.volume = 30
        self.elapsed = 0.0

    def _check(self) -> None:
        if self.down:
            raise PlayerUnavailable

    def _record(self, *call) -> None:
        self._check()
        self.calls.append(call)

    def artists(self) -> list[str]:
        self._check()
        return sorted({t.artist for t in self.library})

    def albums(self, artist: str | None = None) -> list[Album]:
        self._check()
        return sorted({Album(t.album, t.artist) for t in self.library if artist in (None, t.artist)}, key=lambda a: a.name)

    def tracks(self, album: Album | None = None) -> list[Track]:
        self._check()
        return [t for t in self.library if album is None or Album(t.album, t.artist) == album]

    def play(self, tracks: list[Track], start: int) -> None:
        self._record("play", tracks, start)
        self.queue, self.index, self.playing, self.elapsed = tracks, start, True, 0.0

    def toggle(self) -> None:
        self._record("toggle")
        self.playing = bool(self.queue) and not self.playing

    def pause(self) -> None:
        self._record("pause")
        self.playing = False

    def next(self) -> None:
        self._record("next")
        self._skip(1)

    def prev(self) -> None:
        self._record("prev")
        self._skip(-1)

    def _skip(self, step: int) -> None:
        self.index = min(max(self.index + step, 0), max(len(self.queue) - 1, 0))
        self.elapsed = 0.0

    def change_volume(self, delta: int) -> None:
        self._record("change_volume", delta)
        self.volume = min(max(self.volume + delta, 0), 100)

    def now(self) -> Now | None:
        self._check()
        if not self.queue:
            return None
        return Now(self.queue[self.index], self.elapsed, 215.0, self.playing, self.volume, self.index + 1, len(self.queue))

    def set_output(self, name: str) -> None:
        self._record("set_output", name)

    def update_library(self) -> None:
        self._record("update_library")


class FakeSystem:
    def __init__(self):
        self.calls: list[tuple] = []
        self.devices = [BtDevice("00:00:00:00:00:01", "AirPods Pro", False)]
        self.connect_ok = True
        self.fail = False

    def _record(self, *call) -> None:
        self.calls.append(call)
        if self.fail:
            raise SystemFailed

    def bt_devices(self) -> list[BtDevice]:
        return self.devices

    def bt_connect(self, mac: str) -> bool:
        self._record("bt_connect", mac)
        if self.connect_ok:
            self.devices = [BtDevice(d.mac, d.name, d.mac == mac) for d in self.devices]
        return self.connect_ok

    def import_start(self) -> None:
        self._record("import_start")

    def import_stop(self) -> None:
        self._record("import_stop")

    def poweroff(self) -> None:
        self._record("poweroff")
