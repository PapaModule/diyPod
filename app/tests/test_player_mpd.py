from io import BytesIO

import mpd
import pytest
from PIL import Image

from diypod.menu import Album, Now, PlayerUnavailable, Track
from diypod.player_mpd import MpdPlayer


class Client:
    """Odpowiada słownikami w formacie python-mpd2 i pamięta polecenia."""

    def __init__(self, **answers):
        self.answers = {"status": {"state": "stop", "volume": "30"}, "currentsong": {}, **answers}
        self.sent = []
        self.broken = False
        self.connects = 0
        self.timeout = None

    def connect(self, host, port=None):
        self.connects += 1
        if self.broken:
            raise ConnectionRefusedError

    def disconnect(self):
        pass

    def __getattr__(self, name):
        def command(*args):
            if self.broken:
                raise mpd.ConnectionError("Connection lost")
            self.sent.append((name, *args))
            answer = self.answers.get(name)
            if isinstance(answer, Exception):
                raise answer
            return answer
        return command


def player(**answers):
    c = Client(**answers)
    return c, MpdPlayer(c)


def test_missing_tags_use_fallbacks():
    _, p = player(listallinfo=[{"directory": "Różne"}, {"file": "Różne/nagranie 01.flac"}])
    assert p.tracks() == [Track("Różne/nagranie 01.flac", "nagranie 01", "Nieznany wykonawca", "Nieznany album")]


def test_tag_given_as_list():
    _, p = player(listallinfo=[{"file": "a.flac", "title": "T", "artist": ["A", "B"], "album": "C"}])
    assert p.tracks()[0].artist == "A, B"


def test_album_order_by_disc_then_track():
    songs = [("2", "1"), ("1", "10"), ("1", "2"), ("1", "1/12"), ("2", "2")]
    _, p = player(find=[{"file": f"{d}-{t.split('/')[0]}", "disc": d, "track": t} for d, t in songs])
    assert [t.uri for t in p.tracks(Album("X", "Y"))] == ["1-1", "1-2", "1-10", "2-1", "2-2"]


def test_artists_sorted_the_polish_way_with_fallback():
    _, p = player(list=[{"albumartist": a} for a in ("Zenon", "Łona", "", "lao", "Ćma")])
    assert p.artists() == ["Ćma", "lao", "Łona", "Nieznany wykonawca", "Zenon"]


def test_albums_keep_their_artist():
    c, p = player(list=[{"albumartist": "B", "album": "Live"}, {"albumartist": "A", "album": "Live"}, {"albumartist": "C"}])
    assert p.albums() == [Album("Live", "A"), Album("Live", "B")]


def test_fallback_names_are_searched_as_empty_tags():
    c, p = player(find=[], list=[])
    p.tracks(Album("Nieznany album", "Nieznany wykonawca"))
    assert c.sent[-1] == ("find", "album", "", "albumartist", "")
    p.albums("Nieznany wykonawca")
    assert c.sent[-1] == ("list", "album", "albumartist", "")


def test_play_replaces_queue_and_starts_at_position():
    c, p = player()
    p.play([Track(u, u, "", "") for u in "abc"], 1)
    assert c.sent == [("command_list_ok_begin",), ("clear",), ("add", "a"), ("add", "b"), ("add", "c"), ("play", 1),
                      ("command_list_end",)]


def test_now():
    _, p = player(status={"state": "pause", "volume": "40", "elapsed": "12.5", "duration": "200.1",
                          "song": "2", "playlistlength": "12"},
                  currentsong={"file": "x/a.flac", "title": "T", "artist": "A", "album": "B"})
    assert p.now() == Now(Track("x/a.flac", "T", "A", "B"), 12.5, 200.1, False, 40, 3, 12)


def test_now_is_none_when_stopped():
    _, p = player()
    assert p.now() is None


def test_now_without_volume_or_duration():
    _, p = player(status={"state": "play"}, currentsong={"file": "a.flac"})
    assert (p.now().volume, p.now().duration, p.now().elapsed) == (0, 0.0, 0.0)


@pytest.mark.parametrize("volume,delta,expected", [("99", 2, 100), ("1", -2, 0), ("30", 2, 32)])
def test_volume_clamped_0_100(volume, delta, expected):
    c, p = player(status={"state": "play", "volume": volume})
    p.change_volume(delta)
    assert c.sent[-1] == ("setvol", expected)


@pytest.mark.parametrize("state,expected", [("play", ("pause", 1)), ("pause", ("pause", 0)), ("stop", ("play",))])
def test_toggle(state, expected):
    c, p = player(status={"state": state})
    p.toggle()
    assert c.sent[-1] == expected


def test_next_when_stopped_is_harmless():
    _, p = player(next=mpd.CommandError("[55@0] {next} Not playing"))
    p.next()


OUTPUTS = [{"outputid": "0", "outputname": "DAC", "outputenabled": "1"},
           {"outputid": "1", "outputname": "Bluetooth", "outputenabled": "0"}]


def test_set_output_leaves_exactly_one_enabled():
    c, p = player(outputs=OUTPUTS)
    p.set_output("Bluetooth")
    assert c.sent[1:] == [("disableoutput", "0"), ("enableoutput", "1")]


def test_unknown_output_changes_nothing():
    c, p = player(outputs=OUTPUTS[:1])
    with pytest.raises(PlayerUnavailable):
        p.set_output("Bluetooth")
    assert c.sent == [("outputs",)]


def test_connection_error_becomes_player_unavailable_then_reconnects():
    c, p = player()
    p.now()
    c.broken = True
    for _ in range(2):
        with pytest.raises(PlayerUnavailable):
            p.now()
    c.broken = False
    assert p.now() is None
    assert c.connects == 3


def test_rejected_command_does_not_crash_the_app():
    _, p = player(command_list_end=mpd.CommandError("[50@1] {add} No such directory"))
    with pytest.raises(PlayerUnavailable):
        p.play([Track("zniknął.flac", "", "", "")], 0)


@pytest.mark.parametrize("start,first,position", [(0, "0", 0), (30, "0", 30), (20000, "19900", 100), (49999, "49899", 100)])
def test_huge_library_queues_only_the_neighbourhood(start, first, position):
    c, p = player()
    p.play([Track(str(i), "", "", "") for i in range(50000)], start)
    added = [cmd[1] for cmd in c.sent if cmd[0] == "add"]
    assert len(added) <= 1000 and added[0] == first
    assert ("play", position) in c.sent and added[position] == str(start)


PNG = BytesIO()
Image.new("RGB", (500, 500), "red").save(PNG, "PNG")
PNG = PNG.getvalue()
SONG = Track("Zespół/Album/01.flac", "T", "Zespół", "Album")
NO_FILE = mpd.CommandError("[50@0] {albumart} No file exists")


def asked(c):
    return [cmd[0] for cmd in c.sent if cmd[0] in ("readpicture", "albumart")]


def test_embedded_cover_is_shrunk_and_remembered(tmp_path):
    c = Client(readpicture={"binary": PNG})
    small = MpdPlayer(c, covers=tmp_path / "okladki").cover(SONG)
    assert Image.open(BytesIO(small)).size == (240, 240)
    again = MpdPlayer(c, covers=tmp_path / "okladki")
    assert again.cover(Track("Zespół/Album/02.flac", "U", "Zespół", "Album")) == small
    assert asked(c) == ["readpicture"]


def test_cover_file_next_to_the_music(tmp_path):
    c = Client(readpicture={}, albumart={"binary": PNG})
    assert MpdPlayer(c, covers=tmp_path).cover(SONG)
    assert asked(c) == ["readpicture", "albumart"]


def test_missing_cover_is_not_a_player_failure_and_is_remembered(tmp_path):
    c = Client(readpicture={}, albumart=NO_FILE, binarylimit=mpd.CommandError("[5@0] {} unknown command"))
    p = MpdPlayer(c, covers=tmp_path)
    assert p.cover(SONG) is None and p.cover(SONG) is None
    assert c.connects == 1 and asked(c) == ["readpicture", "albumart"]


def test_tracks_without_album_keep_their_own_covers(tmp_path):
    c = Client(readpicture={"binary": PNG})
    p = MpdPlayer(c, covers=tmp_path)
    for name in ("a", "b"):
        p.cover(Track(f"Różne/{name}.flac", name, "X", "Nieznany album"))
    assert asked(c) == ["readpicture"] * 2


def test_cover_works_when_it_cannot_be_saved(tmp_path):
    (tmp_path / "plik").write_text("")
    assert MpdPlayer(Client(readpicture={"binary": PNG}), covers=tmp_path / "plik").cover(SONG)


def test_library_update_forgets_old_covers(tmp_path):
    c = Client(readpicture={"binary": PNG})
    p = MpdPlayer(c, covers=tmp_path)
    p.cover(SONG)
    p.update_library()
    p.cover(SONG)
    assert asked(c) == ["readpicture"] * 2


def test_lost_connection_during_cover_is_a_player_failure(tmp_path):
    with pytest.raises(PlayerUnavailable):
        MpdPlayer(Client(readpicture=mpd.ConnectionError("lost")), covers=tmp_path).cover(SONG)
