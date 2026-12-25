"""Menu sterowane kółkiem: zdarzenie wchodzi, widok wychodzi. Nic tu nie wie o sprzęcie."""
import random
import time
import unicodedata
from dataclasses import dataclass
from enum import Enum, auto
from typing import Callable, Protocol

SLEEP_AFTER = 15.0
VOLUME_STEP = 2
HEADPHONES, LINE, BLUETOOTH = "Słuchawki", "Wyjście liniowe", "Bluetooth"
LEVELS = {HEADPHONES: 30, LINE: 100, BLUETOOTH: 30}  # poziomy startowe, potem każde wyjście pamięta swój
IDLE = 0.4  # okładki wczytują się dopiero, gdy kółko stoi, żeby lista się nie zacinała
HOLD = 0.5  # tyle trzeba przytrzymać „wstecz”, żeby wrócić do menu głównego
# Skakanie po literach: wartości do sprawdzenia na prawdziwym kółku.
LETTERS_FROM = 20  # krótszą listę szybciej przewinąć zwyczajnie
FAST_GAP = 0.1  # sekundy między ząbkami przy szybkim kręceniu
FAST_RUN = 8  # tyle szybkich ząbków włącza litery
LETTER_EVERY = 2  # ząbki na jedną literę
LETTER_HOLD = 0.6  # taka przerwa wyłącza litery


class Event(Enum):
    CW = auto()
    CCW = auto()
    SELECT = auto()
    BACK = auto()
    NEXT = auto()
    PREV = auto()
    PLAY = auto()
    BACK_RELEASE = auto()


class PlayerUnavailable(Exception):
    """MPD nie odpowiada."""


class SystemFailed(Exception):
    """Polecenie systemowe się nie powiodło."""


@dataclass(frozen=True)
class Track:
    uri: str
    title: str
    artist: str
    album: str


@dataclass(frozen=True)
class Album:
    name: str
    artist: str


@dataclass(frozen=True)
class Now:
    track: Track
    elapsed: float
    duration: float
    playing: bool
    volume: int
    position: int = 0  # miejsce w kolejce, od 1
    count: int = 0


@dataclass(frozen=True)
class BtDevice:
    mac: str
    name: str
    connected: bool


def sort_key(text: str) -> str:
    """Bez względu na wielkość liter i polskie znaki: Ł obok L."""
    plain = unicodedata.normalize("NFKD", text.casefold().replace("ł", "l"))
    return "".join(c for c in plain if not unicodedata.combining(c))


def initial(text: str) -> str:
    first = sort_key(text)[:1].upper()
    return first if first.isalpha() else "#"


class Player(Protocol):
    def artists(self) -> list[str]: ...
    def albums(self, artist: str | None = None) -> list[Album]: ...
    def tracks(self, album: Album | None = None) -> list[Track]: ...
    def play(self, tracks: list[Track], start: int) -> None: ...
    def toggle(self) -> None: ...
    def pause(self) -> None: ...
    def next(self) -> None: ...
    def prev(self) -> None: ...
    def set_volume(self, level: int) -> None: ...
    def now(self) -> Now | None: ...
    def cover(self, track: Track) -> bytes | None: ...
    def set_output(self, name: str) -> None: ...
    def update_library(self) -> None: ...


class System(Protocol):
    def bt_devices(self) -> list[BtDevice]: ...
    def bt_connect(self, mac: str) -> bool: ...
    def import_start(self) -> None: ...
    def import_stop(self) -> None: ...
    def poweroff(self) -> None: ...


@dataclass(frozen=True)
class ListView:
    title: str
    rows: tuple[str, ...]
    selected: int
    arrow: bool = False  # wybór prowadzi do kolejnego ekranu
    split: bool = False  # druga połowa ekranu na okładkę
    playing: bool | None = None  # None: nic nie gra
    cover: bytes | None = None
    letter: str = ""  # niepusta podczas skakania po literach


@dataclass(frozen=True)
class NowView:
    now: Now
    output: str
    cover: bytes | None = None


@dataclass(frozen=True)
class MessageView:
    text: str


class _List:
    def __init__(self, title: str, items: list[tuple[str, Callable[[], None]]], arrow: bool = False,
                 split: bool = False, letters: bool = False, empty: str = "Brak muzyki"):
        self.title = title
        self.arrow = arrow
        self.split = split
        self.letters = letters and len(items) >= LETTERS_FROM
        self.rows = tuple(label for label, _ in items)
        self.actions = [action for _, action in items]
        self.empty = empty
        self.selected = 0


class _Now:
    pass


class _Message:
    def __init__(self, text: str):
        self.text = text


class _Waiting(_Message):
    """Znika sam, gdy odtwarzacz znów odpowiada."""


class _Import(_Message):
    """Zostaje do udanego zakończenia importu."""


class _Off(_Message):
    """System się zamyka, klawisze już nie działają."""


class Menu:
    def __init__(self, player: Player, system: System, clock: Callable[[], float] = time.monotonic,
                 levels: dict[str, int] | None = None, save: Callable[[dict[str, int]], None] = lambda levels: None):
        self._player = player
        self._system = system
        self._clock = clock
        self._last_event = clock()
        self.awake = True
        self._now: Now | None = None
        self._output: str | None = None  # None: nieustawione (start, nieudana zmiana), tick wróci na słuchawki
        self._levels = LEVELS | (levels or {})
        self._save = save
        self._bt_mac: str | None = None
        self._cover: bytes | None = None
        self._cover_track: Track | None = None
        self._want_random_cover = True
        self._back_since: float | None = None
        self._turned_at = clock()
        self._direction = 0
        self._run = 0  # ząbki pod rząd bez przerwy
        self._letters = False
        self._stack: list = [_List("diyPod", [
            ("Artyści", self._artists),
            ("Albumy", self._all_albums),
            ("Utwory", self._all_tracks),
            ("Losuj utwory", self._shuffle),
            ("Teraz odtwarzane", self._show_now),
            ("Wyjście audio", self._outputs),
            ("Importuj", self._import),
            ("Wyłącz", self._poweroff),
        ], arrow=True, split=True)]

    # --- wejście i wyjście ---

    def handle(self, event: Event, at: float | None = None) -> None:
        """`at`: czas zdarzenia z jądra, bo pętla mogła odebrać kilka zdarzeń naraz z opóźnieniem."""
        now = self._clock() if at is None else at
        if event is Event.BACK_RELEASE:
            self._check_hold(now)
            self._back_since = None
            return
        if not self.awake:
            if event not in (Event.CW, Event.CCW):  # w kieszeni obrót kółka nic nie robi, budzi tylko przycisk
                self._last_event = now
                self.awake = True
            return
        self._last_event = now
        if event is Event.BACK:
            self._back_since = now
        try:
            self._dispatch(event, now)
        except PlayerUnavailable:
            self._wait_for_player()

    def _check_hold(self, now: float | None = None) -> None:
        now = self._clock() if now is None else now
        if self._back_since is not None and now - self._back_since >= HOLD:
            self._back_since = None
            if not isinstance(self._top, (_Import, _Off)):
                del self._stack[1:]

    def tick(self) -> None:
        self._check_hold()
        if self._clock() - self._turned_at >= LETTER_HOLD:
            self._letters = False
        if isinstance(self._top, _Import):
            return
        if self.awake and self._clock() - self._last_event >= SLEEP_AFTER:
            self.awake = False
            self._save(dict(self._levels))
        try:
            self._now = self._player.now()
            if self._output is None:
                if self._now and self._now.playing:
                    self._player.pause()  # po restarcie aplikacji muzyka z Bluetooth nie może ruszyć z kabla
                self._set_output(HEADPHONES)
            self._check_headphones()
            self._load_cover()
        except PlayerUnavailable:
            if isinstance(self._top, _Now):
                self._wait_for_player()
            return
        if isinstance(self._top, _Waiting):
            self._stack.pop()

    def view(self) -> ListView | NowView | MessageView:
        top = self._top
        if isinstance(top, _Message):
            return MessageView(top.text)
        if isinstance(top, _Now):
            return NowView(self._now, self._output or HEADPHONES, self._current_cover()) if self._now else MessageView("Nic nie gra")
        if not top.rows:
            return MessageView(top.empty)
        return ListView(top.title, top.rows, top.selected, top.arrow, top.split,
                        self._now.playing if self._now else None, self._cover if top.split else None,
                        initial(top.rows[top.selected]) if self._letters else "")

    # --- zdarzenia ---

    @property
    def _top(self):
        return self._stack[-1]

    def _dispatch(self, event: Event, now: float) -> None:
        top = self._top
        if event not in (Event.CW, Event.CCW):
            self._run, self._letters = 0, False
        if isinstance(top, _Off):
            return
        if isinstance(top, _Import):
            if event is Event.BACK:
                self._finish_import()
            return
        if event is Event.BACK:
            if len(self._stack) > 1:
                self._stack.pop()
        elif event in (Event.NEXT, Event.PREV, Event.PLAY):
            {Event.NEXT: self._player.next, Event.PREV: self._player.prev, Event.PLAY: self._player.toggle}[event]()
            self._now = self._player.now()
        elif isinstance(top, _Now) and event in (Event.CW, Event.CCW) and self._now:
            output = self._output or HEADPHONES
            level = min(max(self._levels[output] + (VOLUME_STEP if event is Event.CW else -VOLUME_STEP), 0), 100)
            self._player.set_volume(level)
            self._levels[output] = level
            self._now = self._player.now()
        elif isinstance(top, _List) and top.rows:
            if event is Event.SELECT:
                top.actions[top.selected]()
            else:
                self._turn(top, 1 if event is Event.CW else -1, now)

    def _turn(self, top: _List, step: int, now: float) -> None:
        gap, self._turned_at = now - self._turned_at, now
        if gap >= LETTER_HOLD or not self._letters and (gap > FAST_GAP or step != self._direction):
            self._run, self._letters = 0, False
        self._direction = step
        self._run += 1
        self._letters = self._letters or top.letters and self._run > FAST_RUN
        if not self._letters:
            top.selected = min(max(top.selected + step, 0), len(top.rows) - 1)
        elif self._run % LETTER_EVERY == 0:
            self._jump(top, step)

    @staticmethod
    def _jump(top: _List, step: int) -> None:
        """Na początek następnej litery albo poprzedniej; na końcach listy do skrajnego wiersza."""
        rows, i = top.rows, top.selected
        last = len(rows) - 1 if step > 0 else 0
        here = initial(rows[i])
        while i != last and initial(rows[i]) == here:
            i += step
        if step < 0:
            here = initial(rows[i])
            while i > 0 and initial(rows[i - 1]) == here:
                i -= 1
        top.selected = i

    def _wait_for_player(self) -> None:
        if not isinstance(self._top, _Waiting):
            self._stack.append(_Waiting("Czekam na odtwarzacz"))

    # --- muzyka ---

    def _artists(self) -> None:
        self._stack.append(_List("Artyści", [(a, lambda a=a: self._albums_of(a)) for a in self._player.artists()],
                                 arrow=True, letters=True))

    def _albums_of(self, artist: str) -> None:
        albums = self._player.albums(artist)
        self._stack.append(_List(artist, [(a.name, lambda a=a: self._album(a)) for a in albums], arrow=True))

    def _all_albums(self) -> None:
        albums = self._player.albums()
        self._stack.append(_List("Albumy", [(f"{a.name} – {a.artist}", lambda a=a: self._album(a)) for a in albums],
                                 arrow=True, letters=True))

    def _album(self, album: Album) -> None:
        self._push_tracks(album.name, self._player.tracks(album), lambda t: t.title)

    def _all_tracks(self) -> None:
        self._push_tracks("Utwory", self._player.tracks(), lambda t: f"{t.title} – {t.artist}", letters=True)

    def _shuffle(self) -> None:
        tracks = self._player.tracks()
        if not tracks:
            self._stack.append(_Message("Brak muzyki"))
            return
        random.shuffle(tracks)
        self._play(tracks, 0)

    def _push_tracks(self, title: str, tracks: list[Track], label: Callable[[Track], str], letters: bool = False) -> None:
        items = [(label(t), lambda i=i: self._play(tracks, i)) for i, t in enumerate(tracks)]
        self._stack.append(_List(title, items, letters=letters))

    def _play(self, tracks: list[Track], start: int) -> None:
        self._player.play(tracks, start)
        self._show_now()

    def _show_now(self) -> None:
        self._now = self._player.now()
        self._stack.append(_Now())

    # --- okładki ---

    def _current_cover(self) -> bytes | None:
        """Przy zmianie albumu lepiej przez chwilę nie mieć okładki, niż pokazać cudzą."""
        place = lambda t: (t.uri.rpartition("/")[0], t.album)
        return self._cover if self._cover_track and place(self._cover_track) == place(self._now.track) else None

    def _load_cover(self) -> None:
        # shortcut: pierwsze wczytanie okładki blokuje kółko, przenieść do wątku, jeśli na urządzeniu trwa ponad 0,3 s
        if not self.awake or self._clock() - self._last_event < IDLE:
            return
        track = self._now.track if self._now else None
        if track is None and self._want_random_cover:
            albums = self._player.albums()
            self._want_random_cover = not albums
            tracks = self._player.tracks(random.choice(albums)) if albums else []
            track = tracks[0] if tracks else None
        if track and track != self._cover_track:
            self._cover = self._player.cover(track)
            self._cover_track = track

    # --- wyjście dźwięku ---

    def _outputs(self, selected: int = 0) -> None:
        try:
            devices = self._system.bt_devices()
        except SystemFailed:
            devices = []  # gniazda mają działać także bez Bluetooth
        mark = lambda on: "✓ " if on else ""
        current = self._output or HEADPHONES
        items = [(mark(current == name) + name, lambda name=name: self._use_cable(name)) for name in (HEADPHONES, LINE)]
        items += [(mark(d.mac == self._bt_mac) + d.name, lambda d=d: self._use_headphones(d)) for d in devices]
        screen = _List("Wyjście audio", items)
        screen.selected = min(selected, len(items) - 1)
        self._stack.append(screen)

    def _refresh_outputs(self) -> None:
        self._outputs(self._stack.pop().selected)

    def _use_cable(self, name: str) -> None:
        if name == LINE and self._output != LINE:
            self._player.pause()  # oba gniazda grają naraz: czas na zdjęcie słuchawek, zanim zrobi się głośno
        self._set_output(name)
        self._refresh_outputs()

    def _use_headphones(self, device: BtDevice) -> None:
        # shortcut: łączenie blokuje ekran na czas próby, przenieść do wątku, jeśli na urządzeniu to przeszkadza
        if not self._system.bt_connect(device.mac):
            self._stack.append(_Message("Nie udało się połączyć"))
            return
        self._set_output(BLUETOOTH)
        self._bt_mac = device.mac
        self._refresh_outputs()

    def _set_output(self, name: str) -> None:
        """Ciszej przed przełączeniem, głośniej dopiero po nim, żeby stare wyjście nie huknęło."""
        old, self._output = self._output, None
        before = self._levels[old] if old else 100
        steps = [lambda: self._player.set_volume(self._levels[name]),
                 lambda: self._player.set_output("Bluetooth" if name == BLUETOOTH else "DAC")]
        for step in steps if self._levels[name] <= before else reversed(steps):
            step()
        self._output = name
        if name != BLUETOOTH:
            self._bt_mac = None
        self._now = self._player.now()
        if old:
            self._save(dict(self._levels))

    def _check_headphones(self) -> None:
        if self._bt_mac is None:
            return
        try:
            connected = any(d.mac == self._bt_mac and d.connected for d in self._system.bt_devices())
        except SystemFailed:
            return  # chwilowy błąd odczytu to jeszcze nie rozłączenie
        if not connected:
            self._player.pause()  # najpierw pauza, żeby muzyka nie ruszyła sama po kablu
            self._set_output(HEADPHONES)

    # --- system ---

    def _import(self) -> None:
        self._player.pause()
        try:
            self._system.import_start()
        except SystemFailed:
            self._stack.append(_Message("Nie udało się włączyć importu"))
            return
        self._stack.append(_Import("Tryb importu"))

    def _finish_import(self) -> None:
        try:
            self._system.import_stop()
        except SystemFailed:
            self._top.text = "Import jeszcze trwa"
            return
        self._stack.pop()
        self._cover_track = None
        self._want_random_cover = True
        self._player.update_library()

    def _poweroff(self) -> None:
        try:
            self._player.pause()
        except PlayerUnavailable:
            pass  # bez MPD i tak trzeba móc wyłączyć urządzenie
        self._save(dict(self._levels))
        try:
            self._system.poweroff()
        except SystemFailed:
            self._stack.append(_Message("Nie udało się wyłączyć"))
            return
        self._stack.append(_Off("Wyłączanie…"))
