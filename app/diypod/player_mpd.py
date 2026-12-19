"""Odtwarzacz oparty na MPD."""
import hashlib
import re
import unicodedata
from contextlib import contextmanager
from pathlib import Path, PurePosixPath

import mpd

from diypod.covers import thumbnail
from diypod.menu import Album, Now, PlayerUnavailable, Track

QUEUE_BEFORE, QUEUE_MAX = 100, 1000  # przy „Utworach” z całej karty kolejka nie może objąć wszystkiego
NO_ARTIST, NO_ALBUM = "Nieznany wykonawca", "Nieznany album"


def _text(tag) -> str:
    return ", ".join(tag) if isinstance(tag, list) else tag or ""


def _number(song: dict, tag: str) -> int:
    found = re.match(r"\d+", _text(song.get(tag)))
    return int(found.group()) if found else 0


def _order(text: str) -> str:
    """Sortowanie bez względu na wielkość liter i polskie znaki: Ł obok L."""
    plain = unicodedata.normalize("NFKD", text.casefold().replace("ł", "l"))
    return "".join(c for c in plain if not unicodedata.combining(c))


def _track(song: dict) -> Track:
    return Track(song["file"], _text(song.get("title")) or PurePosixPath(song["file"]).stem,
                 _text(song.get("artist")) or NO_ARTIST, _text(song.get("album")) or NO_ALBUM)


def _raw(name: str, fallback: str) -> str:
    return "" if name == fallback else name


class MpdPlayer:
    def __init__(self, client=None, host: str = "/run/mpd/socket", covers: Path = Path("/data/okladki")):
        self._client = client or mpd.MPDClient()
        self._client.timeout = 5
        self._host = host
        self._covers = covers
        self._connected = False

    @contextmanager
    def _mpd(self):
        try:
            if not self._connected:
                self._client.connect(self._host)
                self._connected = True
            yield self._client
        except (mpd.MPDError, OSError) as error:
            self._connected = False
            try:
                self._client.disconnect()
            except (mpd.MPDError, OSError):
                pass
            raise PlayerUnavailable from error

    # --- biblioteka ---

    def artists(self) -> list[str]:
        with self._mpd() as c:
            return sorted({_text(r.get("albumartist")) or NO_ARTIST for r in c.list("albumartist")}, key=_order)

    def albums(self, artist: str | None = None) -> list[Album]:
        with self._mpd() as c:
            if artist is None:
                rows = [r for r in c.list("album", "group", "albumartist") if "album" in r]
            else:
                rows = c.list("album", "albumartist", _raw(artist, NO_ARTIST))
        found = {Album(_text(r.get("album")) or NO_ALBUM, artist or _text(r.get("albumartist")) or NO_ARTIST) for r in rows}
        return sorted(found, key=lambda a: (_order(a.name), _order(a.artist)))

    def tracks(self, album: Album | None = None) -> list[Track]:
        with self._mpd() as c:
            if album is None:
                # shortcut: cała biblioteka naraz, przejść na okna wyników, jeśli „Utwory” otwierają się zbyt długo
                found = [_track(s) for s in c.listallinfo() if "file" in s]
                return sorted(found, key=lambda t: _order(t.title))
            songs = c.find("album", _raw(album.name, NO_ALBUM), "albumartist", _raw(album.artist, NO_ARTIST))
        return [_track(s) for s in sorted(songs, key=lambda s: (_number(s, "disc"), _number(s, "track"), s["file"]))]

    def update_library(self) -> None:
        with self._mpd() as c:
            c.update()
        for file in self._covers.glob("*.jpg"):
            file.unlink(missing_ok=True)

    def cover(self, track: Track) -> bytes | None:
        """Okładka z tagu albo z pliku w folderze albumu. Pusty plik w pamięci podręcznej znaczy: nie ma żadnej."""
        key = track.uri if track.album == NO_ALBUM else f"{PurePosixPath(track.uri).parent}\n{track.album}"
        file = self._covers / (hashlib.sha1(key.encode()).hexdigest() + ".jpg")
        try:
            return file.read_bytes() or None
        except OSError:
            pass
        with self._mpd() as c:
            self._try(c.binarylimit, 1 << 20)  # domyślne kawałki po 8 kB oznaczają setki zapytań na okładkę
            data = self._try(c.readpicture, track.uri) or self._try(c.albumart, track.uri) or {}
        small = thumbnail(data["binary"]) if data.get("binary") else None
        try:
            self._covers.mkdir(parents=True, exist_ok=True)
            file.with_suffix(".tmp").write_bytes(small or b"")
            file.with_suffix(".tmp").replace(file)
        except OSError:
            pass  # bez zapisu okładka wczyta się następnym razem od nowa
        return small

    @staticmethod
    def _try(command, *args):
        """Odmowa MPD (nie ma pliku, nic nie gra) to zwykła odpowiedź, a nie awaria odtwarzacza."""
        try:
            return command(*args)
        except mpd.CommandError:
            return None

    # --- odtwarzanie ---

    def play(self, tracks: list[Track], start: int) -> None:
        first = max(0, start - QUEUE_BEFORE)
        with self._mpd() as c:
            c.command_list_ok_begin()
            c.clear()
            for t in tracks[first:first + QUEUE_MAX]:
                c.add(t.uri)
            c.play(start - first)
            c.command_list_end()

    def toggle(self) -> None:
        with self._mpd() as c:
            state = c.status()["state"]
            c.play() if state == "stop" else c.pause(1 if state == "play" else 0)

    def pause(self) -> None:
        with self._mpd() as c:
            c.pause(1)

    def next(self) -> None:
        self._skip("next")

    def prev(self) -> None:
        self._skip("previous")

    def _skip(self, command: str) -> None:
        with self._mpd() as c:
            self._try(getattr(c, command))

    def change_volume(self, delta: int) -> None:
        with self._mpd() as c:
            c.setvol(min(max(int(c.status().get("volume", 0)) + delta, 0), 100))

    def now(self) -> Now | None:
        with self._mpd() as c:
            status, song = c.status(), c.currentsong()
        if status["state"] == "stop" or "file" not in song:
            return None
        return Now(_track(song), float(status.get("elapsed", 0)), float(status.get("duration", 0)),
                   status["state"] == "play", int(status.get("volume", 0)),
                   int(status.get("song", 0)) + 1, int(status.get("playlistlength", 0)))

    def set_output(self, name: str) -> None:
        with self._mpd() as c:
            outputs = c.outputs()
            if name not in [o["outputname"] for o in outputs]:
                raise PlayerUnavailable(f"MPD nie ma wyjścia {name}")
            for o in outputs:
                if o["outputname"] != name:
                    c.disableoutput(o["outputid"])
            for o in outputs:
                if o["outputname"] == name:
                    c.enableoutput(o["outputid"])
