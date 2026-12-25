from diypod.__main__ import NoSystem
from diypod.fake import DEMO, FakePlayer, FakeSystem
from diypod.menu import BtDevice, Event, ListView, Menu, MessageView, NowView, SystemFailed, Track, initial, sort_key


def make(tracks=DEMO, clock=None, **settings):
    p, s = FakePlayer(tracks), FakeSystem()
    return p, s, Menu(p, s, clock=clock or (lambda: 0.0), **settings)


def go(m, label):
    """Z menu głównego wejdź do wiersza o podanej nazwie."""
    for _ in range(m.view().rows.index(label) - m.view().selected):
        m.handle(Event.CW)
    m.handle(Event.SELECT)


def test_main_menu_rows():
    _, _, m = make()
    assert m.view().rows == ("Artyści", "Albumy", "Utwory", "Losuj utwory", "Teraz odtwarzane", "Wyjście audio", "Importuj", "Wyłącz")


def test_wheel_stops_at_both_ends():
    _, _, m = make()
    m.handle(Event.CCW)
    assert m.view().selected == 0
    for _ in range(50):
        m.handle(Event.CW)
    assert m.view().selected == len(m.view().rows) - 1


def test_play_album_by_wheel_only():
    p, _, m = make()
    for _ in range(4):
        m.handle(Event.SELECT)
    assert p.calls[-1][0] == "play"
    assert isinstance(m.view(), NowView)


def test_playing_starts_at_selected_track_and_keeps_the_rest_queued():
    p, _, m = make()
    m.handle(Event.CW)
    m.handle(Event.SELECT)
    m.handle(Event.SELECT)
    album_rows = m.view().rows
    m.handle(Event.CW)
    m.handle(Event.SELECT)
    name, tracks, start = p.calls[-1]
    assert (name, start, len(tracks)) == ("play", 1, len(album_rows))


def test_back_restores_previous_selection():
    _, _, m = make()
    m.handle(Event.CW)
    m.handle(Event.SELECT)
    m.handle(Event.BACK)
    assert m.view().selected == 1


def test_back_on_main_menu_stays():
    _, _, m = make()
    m.handle(Event.BACK)
    assert m.view().title == "diyPod"


def test_wheel_changes_volume_when_playing():
    p, _, m = make()
    for _ in range(4):
        m.handle(Event.SELECT)
    m.handle(Event.CW)
    assert p.calls[-1] == ("set_volume", 32)
    m.handle(Event.CCW)
    assert p.calls[-1] == ("set_volume", 30)


def test_transport_keys_work_from_any_list():
    p, _, m = make()
    for e, call in ((Event.NEXT, "next"), (Event.PREV, "prev"), (Event.PLAY, "toggle")):
        m.handle(e)
        assert p.calls[-1] == (call,)


def test_now_playing_when_nothing_plays():
    _, _, m = make()
    go(m, "Teraz odtwarzane")
    assert m.view() == MessageView("Nic nie gra")


def test_empty_library():
    _, _, m = make([])
    m.handle(Event.SELECT)
    assert m.view() == MessageView("Brak muzyki")
    for e in Event:
        m.handle(e)


def test_player_down_then_back():
    p, _, m = make()
    p.down = True
    m.handle(Event.SELECT)
    assert m.view() == MessageView("Czekam na odtwarzacz")
    p.down = False
    m.tick()
    assert isinstance(m.view(), ListView)


def test_player_dying_during_playback_recovers_to_now_playing():
    p, _, m = make()
    for _ in range(4):
        m.handle(Event.SELECT)
    p.down = True
    m.tick()
    m.tick()
    assert m.view() == MessageView("Czekam na odtwarzacz")
    p.down = False
    m.tick()
    assert isinstance(m.view(), NowView)


def test_poweroff_works_when_player_is_down():
    p, s, m = make()
    p.down = True
    go(m, "Wyłącz")
    assert s.calls[-1] == ("poweroff",)


def connect_headphones(m):
    go(m, "Wyjście audio")
    go(m, next(r for r in m.view().rows if "AirPods" in r))


def test_bluetooth_connect_switches_output():
    p, s, m = make()
    connect_headphones(m)
    assert s.calls[-1] == ("bt_connect", s.devices[0].mac)
    assert p.calls[-2:] == [("set_volume", 30), ("set_output", "Bluetooth")]


def test_cable_can_be_chosen_again():
    p, _, m = make()
    connect_headphones(m)
    m.handle(Event.CCW)
    m.handle(Event.CCW)
    m.handle(Event.SELECT)
    assert ("set_output", "DAC") in p.calls[-2:]
    assert m.view().rows[0] == "✓ Słuchawki"


def test_failed_bluetooth_connection_keeps_dac():
    p, s, m = make()
    s.connect_ok = False
    connect_headphones(m)
    assert m.view() == MessageView("Nie udało się połączyć")
    assert ("set_output", "Bluetooth") not in p.calls


def test_bluetooth_lost_pauses_and_returns_to_dac():
    p, s, m = make()
    m.tick()
    connect_headphones(m)
    d = s.devices[0]
    s.devices = [BtDevice(d.mac, d.name, False)]
    m.tick()
    assert p.calls[-3:] == [("pause",), ("set_volume", 30), ("set_output", "DAC")]
    n = len(p.calls)
    m.tick()
    assert len(p.calls) == n


def test_first_tick_selects_dac_once():
    p, _, m = make()
    m.tick()
    m.tick()
    assert p.calls == [("set_volume", 30), ("set_output", "DAC")]


def choose(m, label):
    """Z dowolnego miejsca wybierz wyjście dźwięku."""
    while len(m._stack) > 1:
        m.handle(Event.BACK)
    for _ in range(20):
        m.handle(Event.CCW)
    go(m, "Wyjście audio")
    go(m, next(r for r in m.view().rows if label in r))


def play_from_top(m):
    while len(m._stack) > 1:
        m.handle(Event.BACK)
    for _ in range(20):
        m.handle(Event.CCW)
    for _ in range(4):
        m.handle(Event.SELECT)


def test_each_output_remembers_its_own_level():
    p, _, m = make()
    m.tick()
    play_from_top(m)
    m.handle(Event.CW)
    choose(m, "Wyjście liniowe")
    assert p.volume == 100
    play_from_top(m)
    for _ in range(5):
        m.handle(Event.CCW)
    choose(m, "Słuchawki")
    assert p.volume == 32
    choose(m, "Wyjście liniowe")
    assert p.volume == 90


def test_level_stays_within_0_100():
    p, _, m = make(levels={"Słuchawki": 99})
    play_from_top(m)
    m.handle(Event.CW)
    assert p.volume == 100
    for _ in range(60):
        m.handle(Event.CCW)
    assert p.volume == 0


def test_turns_without_player_do_not_pile_up():
    """Po powrocie odtwarzacza głośność nie może skoczyć o wszystkie ząbki naraz."""
    p, _, m = make()
    m.tick()
    play_from_top(m)
    p.down = True
    m.handle(Event.CW)
    p.down = False
    m.tick()
    m.handle(Event.CW)
    assert p.volume == 32


def test_line_out_pauses_before_it_gets_loud():
    """Oba gniazda grają naraz, więc głośny poziom liniowy nie może zaskoczyć kogoś w słuchawkach."""
    p, _, m = make()
    m.tick()
    play_from_top(m)
    choose(m, "Wyjście liniowe")
    assert not p.playing
    assert p.calls.index(("pause",)) < p.calls.index(("set_volume", 100))


def test_level_drops_before_switching_and_rises_after():
    p, _, m = make(levels={"Słuchawki": 20, "Bluetooth": 60})
    m.tick()
    choose(m, "AirPods")
    assert p.calls[-2:] == [("set_output", "Bluetooth"), ("set_volume", 60)]
    choose(m, "Słuchawki")
    assert p.calls[-2:] == [("set_volume", 20), ("set_output", "DAC")]


def test_device_always_starts_on_headphone_level():
    p, _, m = make(levels={"Słuchawki": 24, "Wyjście liniowe": 100})
    p.volume = 100  # MPD pamięta głośność sprzed wyłączenia
    m.tick()
    assert p.volume == 24
    go(m, "Wyjście audio")
    assert m.view().rows[0] == "✓ Słuchawki"


def test_levels_are_saved_on_switch_sleep_and_poweroff():
    t, saved = [0.0], []
    p, _, m = make(clock=lambda: t[0], save=saved.append)
    m.tick()
    play_from_top(m)
    m.handle(Event.CW)
    assert saved == []  # nie przy każdym ząbku, bo to zapis na kartę
    t[0] = 16.0
    m.tick()
    m.tick()
    assert [s["Słuchawki"] for s in saved] == [32]
    m.handle(Event.CW)  # tylko budzi
    choose(m, "Wyjście liniowe")
    assert saved[-1]["Wyjście liniowe"] == 100
    play_from_top(m)
    m.handle(Event.CCW)
    while len(m._stack) > 1:
        m.handle(Event.BACK)
    go(m, "Wyłącz")
    assert saved[-1]["Wyjście liniowe"] == 98


def test_failed_switch_goes_back_to_headphones():
    p, _, m = make()
    m.tick()
    go(m, "Wyjście audio")
    m.handle(Event.CW)
    p.down = True
    m.handle(Event.SELECT)
    p.down = False
    m.tick()
    assert p.volume == 30
    assert m.view().rows[0] == "✓ Słuchawki"


def test_cable_outputs_work_without_bluetooth():
    _, s, m = make()
    s.bt_devices = NoSystem().bt_devices
    go(m, "Wyjście audio")
    assert m.view().rows == ("✓ Słuchawki", "Wyjście liniowe")


def test_import_locks_menu_until_back():
    p, s, m = make()
    go(m, "Importuj")
    assert p.calls[-1] == ("pause",)
    assert s.calls[-1] == ("import_start",)
    assert m.view() == MessageView("Tryb importu")
    n = len(p.calls)
    for e in (Event.CW, Event.SELECT, Event.PLAY, Event.NEXT):
        m.handle(e)
    assert m.view() == MessageView("Tryb importu") and len(p.calls) == n
    m.handle(Event.BACK)
    assert s.calls[-1] == ("import_stop",)
    assert p.calls[-1] == ("update_library",)
    assert isinstance(m.view(), ListView)


def test_failed_import_stop_stays_in_import():
    p, s, m = make()
    go(m, "Importuj")
    s.fail = True
    m.handle(Event.BACK)
    assert m.view() == MessageView("Import jeszcze trwa")
    assert ("update_library",) not in p.calls
    s.fail = False
    m.handle(Event.BACK)
    assert isinstance(m.view(), ListView)


def test_failed_import_start_returns_to_menu():
    _, s, m = make()
    s.fail = True
    go(m, "Importuj")
    assert m.view() == MessageView("Nie udało się włączyć importu")
    m.handle(Event.BACK)
    assert isinstance(m.view(), ListView)


def test_screen_sleeps_and_first_event_only_wakes():
    t = [0.0]
    _, _, m = make(clock=lambda: t[0])
    t[0] = 15.1
    m.tick()
    assert not m.awake
    m.handle(Event.SELECT)
    assert m.awake and m.view().title == "diyPod"
    m.handle(Event.CW)
    assert m.view().selected == 1


def test_wheel_in_a_pocket_does_not_wake_or_change_volume():
    t = [0.0]
    p, _, m = make(clock=lambda: t[0])
    for _ in range(4):
        m.handle(Event.SELECT)
    t[0] = 20.0
    m.tick()
    for _ in range(36):
        m.handle(Event.CW)
    assert not m.awake and p.volume == 30


def test_wheel_does_not_change_volume_when_nothing_plays():
    p, _, m = make()
    go(m, "Teraz odtwarzane")
    for _ in range(35):
        m.handle(Event.CW)
    assert m.view() == MessageView("Nic nie gra") and not any(c[0] == "set_volume" for c in p.calls)


def test_screen_stays_on_during_import():
    t = [0.0]
    _, _, m = make(clock=lambda: t[0])
    go(m, "Importuj")
    t[0] = 600.0
    m.tick()
    assert m.awake


def test_poweroff_pauses_first():
    p, s, m = make()
    go(m, "Wyłącz")
    assert p.calls[-1] == ("pause",)
    assert s.calls[-1] == ("poweroff",)
    assert m.view() == MessageView("Wyłączanie…")
    m.handle(Event.BACK)
    assert m.view() == MessageView("Wyłączanie…")


def test_momentary_bluetooth_error_does_not_stop_music():
    p, s, m = make()
    m.tick()
    connect_headphones(m)
    n = len(p.calls)
    working = s.bt_devices

    def broken():
        raise SystemFailed
    s.bt_devices = broken
    m.tick()
    assert len(p.calls) == n
    s.bt_devices = working
    m.tick()
    assert len(p.calls) == n


def test_only_main_menu_is_split():
    _, _, m = make()
    assert m.view().split and m.view().arrow
    m.handle(Event.SELECT)
    assert not m.view().split and m.view().arrow


def test_track_list_has_no_arrow():
    _, _, m = make()
    go(m, "Utwory")
    assert not m.view().arrow


def test_lists_show_play_state():
    p, _, m = make()
    assert m.view().playing is None
    for _ in range(4):
        m.handle(Event.SELECT)
    m.handle(Event.BACK)
    assert m.view().playing is True
    m.handle(Event.PLAY)
    assert m.view().playing is False


def test_now_playing_shows_position_in_queue():
    _, _, m = make()
    m.handle(Event.CW)
    for _ in range(2):
        m.handle(Event.SELECT)
    n = len(m.view().rows)
    m.handle(Event.CW)
    m.handle(Event.SELECT)
    assert (m.view().now.position, m.view().now.count) == (2, n)


class Clock:
    """Każdy odczyt z testu przesuwa się ręcznie."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def with_covers():
    clock = Clock()
    p, s, m = make(clock=clock)
    p.asked = []

    def cover(track):
        p._check()
        p.asked.append(track)
        return track.album.encode()
    p.cover = cover
    return p, m, clock


def rest(m, clock):
    """Kółko stoi przez sekundę, potem mija takt pętli."""
    clock.now += 1
    m.tick()


def play_first(m):
    for _ in range(4):
        m.handle(Event.SELECT)


def test_cover_appears_only_after_wheel_stops():
    p, m, clock = with_covers()
    play_first(m)
    m.tick()
    assert p.asked == [] and m.view().cover is None
    rest(m, clock)
    assert m.view().cover == m.view().now.track.album.encode()
    rest(m, clock)
    assert len(p.asked) == 1


def test_main_menu_starts_with_a_random_cover_and_then_shows_what_plays():
    p, m, clock = with_covers()
    rest(m, clock)
    rest(m, clock)
    assert m.view().cover in {t.album.encode() for t in DEMO} and len(p.asked) == 1
    play_first(m)
    rest(m, clock)
    playing = m.view().now.track.album.encode()
    for _ in range(4):
        m.handle(Event.BACK)
    assert m.view().cover == playing


def test_cover_of_another_album_is_never_shown():
    p, m, clock = with_covers()
    play_first(m)
    rest(m, clock)
    p.queue, p.index = [t for t in DEMO if t.album == "Peron trzeci"], 0
    m.handle(Event.PLAY)
    assert m.view().cover is None


def test_next_track_of_the_same_album_keeps_the_cover():
    p, m, clock = with_covers()
    play_first(m)
    rest(m, clock)
    m.handle(Event.NEXT)
    assert m.view().cover is not None


def test_no_covers_are_read_while_the_screen_sleeps():
    p, m, clock = with_covers()
    play_first(m)
    clock.now = 20.0
    m.tick()
    assert not m.awake and p.asked == []


def test_covers_with_empty_library():
    clock = Clock()
    _, _, m = make([], clock=clock)
    rest(m, clock)
    assert m.view().cover is None


def test_demo_covers_are_pictures_and_one_is_missing():
    covers = {t.album: FakePlayer().cover(t) for t in DEMO}
    assert [a for a, c in covers.items() if c is None] == ["Koncert w stodole"]
    assert len({c for c in covers.values() if c}) == 4


def test_shuffle_plays_whole_library_in_random_order():
    p, _, m = make()
    go(m, "Losuj utwory")
    name, tracks, start = p.calls[-1]
    assert (name, start) == ("play", 0) and isinstance(m.view(), NowView)
    assert tracks != p.tracks() and sorted(tracks, key=lambda t: t.uri) == sorted(DEMO, key=lambda t: t.uri)


def test_shuffle_with_empty_library():
    p, _, m = make([])
    go(m, "Losuj utwory")
    assert m.view() == MessageView("Brak muzyki") and p.calls == []


def test_demo_lists_are_sorted_like_on_the_device():
    p = FakePlayer()
    assert p.artists() == ["Anna Przykładowa", "Nocny Ekspres", "Zespół Żółw"]
    titles = [t.title for t in p.tracks()]
    assert titles == sorted(titles, key=sort_key)


def test_initial_letter():
    assert [initial(x) for x in ("Łąka", "świt", "Zorza", "99 balonów", "(Intro)", "")] == ["L", "S", "Z", "#", "#", "#"]


TITLES = [f"{letter}{i:02d}" for letter in "ABCDEFGH" for i in range(30)]


def long_list(titles=TITLES):
    clock = Clock()
    _, _, m = make([Track(t, t, "X", "Y") for t in titles], clock=clock)
    go(m, "Utwory")
    clock.now += 5
    return m, clock


def spin(m, clock, n, event=Event.CW, gap=0.03):
    for _ in range(n):
        clock.now += gap
        m.handle(event)


def test_slow_wheel_moves_row_by_row():
    m, clock = long_list()
    spin(m, clock, 40, gap=0.2)
    assert m.view().selected == 40 and m.view().letter == ""


def test_fast_wheel_jumps_by_letters():
    m, clock = long_list()
    spin(m, clock, 8)
    assert m.view().selected == 8 and m.view().letter == ""
    spin(m, clock, 4)
    assert m.view().rows[m.view().selected].startswith("C00") and m.view().letter == "C"


def test_letters_go_back_to_the_start_of_the_previous_letter():
    m, clock = long_list()
    spin(m, clock, 12)
    spin(m, clock, 2, Event.CCW)
    assert m.view().rows[m.view().selected].startswith("B00") and m.view().letter == "B"


def test_letters_stop_at_both_ends():
    m, clock = long_list()
    spin(m, clock, 200)
    assert m.view().selected == len(TITLES) - 1
    spin(m, clock, 200, Event.CCW)
    assert m.view().selected == 0


def test_pause_returns_to_single_rows():
    m, clock = long_list()
    spin(m, clock, 12)
    before = m.view().selected
    clock.now += 1
    m.tick()
    assert m.view().letter == ""
    m.handle(Event.CW)
    assert m.view().selected == before + 1


def test_no_letters_in_short_lists_menus_and_albums():
    m, clock = long_list(TITLES[:12])
    spin(m, clock, 30)
    assert m.view().letter == "" and m.view().selected == 11
    clock = Clock()
    _, _, m = make([Track(t, t, "X", "Y") for t in TITLES], clock=clock)
    go(m, "Albumy")
    m.handle(Event.SELECT)
    spin(m, clock, 30)
    assert m.view().letter == "" and m.view().selected == 30


def test_choosing_ends_letter_mode():
    m, clock = long_list()
    spin(m, clock, 12)
    m.handle(Event.SELECT)
    m.handle(Event.BACK)
    assert m.view().letter == ""


def deep():
    clock = Clock()
    p, s, m = make(clock=clock)
    for _ in range(3):
        m.handle(Event.SELECT)
    return p, s, m, clock


def test_short_back_goes_one_screen_up():
    _, _, m, clock = deep()
    m.handle(Event.BACK)
    clock.now += 0.1
    m.handle(Event.BACK_RELEASE)
    clock.now += 2
    m.tick()
    assert m.view().title != "diyPod"


def test_holding_back_returns_to_main_menu():
    _, _, m, clock = deep()
    m.handle(Event.BACK)
    clock.now += 0.7
    m.tick()
    assert m.view().title == "diyPod"


def test_holding_back_does_not_leave_import_or_poweroff():
    for row, text in (("Importuj", "Import jeszcze trwa"), ("Wyłącz", "Wyłączanie…")):
        clock = Clock()
        _, s, m = make(clock=clock)
        go(m, row)
        s.fail = True
        m.handle(Event.BACK)
        clock.now += 1
        m.tick()
        assert m.view() == MessageView(text)


def test_waking_with_back_does_not_leave_the_screen():
    _, _, m, clock = deep()
    title = m.view().title
    clock.now += 20
    m.tick()
    m.handle(Event.BACK)
    clock.now += 1
    m.tick()
    assert m.awake and m.view().title == title


def test_releasing_back_does_not_wake_the_screen():
    _, _, m, clock = deep()
    clock.now += 20
    m.tick()
    m.handle(Event.BACK_RELEASE)
    assert not m.awake


def test_hold_counts_even_when_released_between_ticks():
    _, _, m, clock = deep()
    m.handle(Event.BACK)
    clock.now += 0.6
    m.handle(Event.BACK_RELEASE)
    assert m.view().title == "diyPod"


def test_same_album_title_in_another_folder_does_not_borrow_the_cover():
    clock = Clock()
    p, _, m = make([Track(f"{a}/Live/1.flac", "T", a, "Live") for a in "AB"], clock=clock)
    p.cover = lambda t: t.artist.encode()
    play_first(m)
    rest(m, clock)
    p.queue = [p.library[1]]
    m.handle(Event.PLAY)
    assert m.view().cover is None


def test_first_music_after_import_brings_a_cover_to_the_menu():
    clock = Clock()
    p, _, m = make([], clock=clock)
    rest(m, clock)
    p.library = list(DEMO)
    p.cover = lambda t: b"x"
    rest(m, clock)
    assert m.view().cover == b"x"


def test_import_refreshes_the_menu_cover():
    p, m, clock = with_covers()
    rest(m, clock)
    go(m, "Importuj")
    m.handle(Event.BACK)
    rest(m, clock)
    assert len(p.asked) == 2


def test_slow_turns_read_late_still_move_row_by_row():
    m, clock = long_list()
    start = clock.now
    clock.now += 3  # pętla stała, zdarzenia przyszły naraz
    for i in range(12):
        m.handle(Event.CW, at=start + i * 0.15)
    assert m.view().rows[m.view().selected].startswith(TITLES[12]) and m.view().letter == ""


def test_short_back_read_late_goes_one_screen_up():
    _, _, m, clock = deep()
    title, pressed = m.view().title, clock.now
    clock.now += 0.6
    m.handle(Event.BACK, at=pressed)
    m.handle(Event.BACK_RELEASE, at=pressed + 0.1)
    assert m.view().title not in (title, "diyPod")


def test_restart_while_playing_pauses_before_switching_to_cable():
    p, _, m = make()
    p.play(DEMO, 0)
    p.calls.clear()
    m.tick()
    assert p.calls[0] == ("pause",) and ("set_output", "DAC") in p.calls
