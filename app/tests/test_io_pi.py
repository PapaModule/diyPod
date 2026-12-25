import struct

from PIL import Image

from diypod.io_pi import Screen, find_framebuffer, open_new, parse_events, parse_timed, to_rgb565
from diypod.menu import Event, MessageView

EV_SYN, EV_KEY, EV_REL = 0, 1, 2


def packet(kind, code, value, sec=0, usec=0):
    return struct.pack("llHHi", sec, usec, kind, code, value)


def test_rgb565():
    img = Image.new("RGB", (4, 1))
    for x, color in enumerate([(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)]):
        img.putpixel((x, 0), color)
    assert to_rgb565(img) == bytes.fromhex("00f8" "e007" "1f00" "ffff")


def test_rgb565_mixed_color():
    assert to_rgb565(Image.new("RGB", (1, 1), (0xCF, 0xE0, 0xEC))) == struct.pack("<H", (0xCF >> 3) << 11 | (0xE0 >> 2) << 5 | 0xEC >> 3)


def test_parse_rotation_and_keys():
    data = b"".join([packet(EV_REL, 0, 2), packet(EV_SYN, 0, 0), packet(EV_REL, 0, -1),
                     packet(EV_KEY, 28, 1), packet(EV_KEY, 28, 0), packet(EV_KEY, 28, 2)])
    assert parse_events(data) == [Event.CW, Event.CW, Event.CCW, Event.SELECT]


def test_every_button():
    data = b"".join(packet(EV_KEY, code, 1) for code in (28, 1, 163, 165, 164))
    assert parse_events(data) == [Event.SELECT, Event.BACK, Event.NEXT, Event.PREV, Event.PLAY]


def test_unknown_key_is_ignored():
    assert parse_events(packet(EV_KEY, 116, 1)) == []


def test_partial_packet_is_ignored():
    assert parse_events(b"\x00" * 10) == []
    assert parse_events(packet(EV_REL, 0, 1) + b"\x00" * 10) == [Event.CW]


def test_framebuffer_found_by_driver_name(tmp_path):
    for fb, name in (("fb0", "vc4drmfb"), ("fb1", "fb_ili9341")):
        (tmp_path / fb).mkdir()
        (tmp_path / fb / "name").write_text(name + "\n")
    assert find_framebuffer(tmp_path) == "/dev/fb1"


def test_framebuffer_of_2_inch_screen(tmp_path):
    for fb, name in (("fb0", "vc4drmfb"), ("fb1", "fb_st7789v")):
        (tmp_path / fb).mkdir()
        (tmp_path / fb / "name").write_text(name + "\n")
    assert find_framebuffer(tmp_path) == "/dev/fb1"


def screen(tmp_path):
    (tmp_path / "fb").touch()
    (tmp_path / "bl_power").write_text("0")
    return Screen(str(tmp_path / "fb"), [str(tmp_path / "bl_power")])


def test_screen_writes_whole_frame_once_per_change(tmp_path):
    s = screen(tmp_path)
    s.update(MessageView("A"), awake=True)
    assert (tmp_path / "fb").stat().st_size == 320 * 240 * 2
    (tmp_path / "fb").write_bytes(b"")
    s.update(MessageView("A"), awake=True)
    assert (tmp_path / "fb").read_bytes() == b""


def test_backlight_follows_sleep_and_wake(tmp_path):
    s = screen(tmp_path)
    s.update(MessageView("A"), awake=True)
    s.update(MessageView("A"), awake=False)
    assert (tmp_path / "bl_power").read_text() == "4"
    (tmp_path / "fb").write_bytes(b"")
    s.update(MessageView("B"), awake=False)
    assert (tmp_path / "fb").read_bytes() == b""
    s.update(MessageView("B"), awake=True)
    assert (tmp_path / "bl_power").read_text() == "0"
    assert (tmp_path / "fb").stat().st_size == 320 * 240 * 2


def test_only_back_reports_release():
    data = b"".join(packet(EV_KEY, code, 0) for code in (28, 1, 163, 165, 164))
    assert parse_events(data) == [Event.BACK_RELEASE]


def test_event_time_comes_from_the_kernel():
    data = packet(EV_REL, 0, 1, sec=12, usec=500000) + packet(EV_KEY, 28, 1, sec=13)
    assert parse_timed(data) == [(Event.CW, 12.5), (Event.SELECT, 13.0)]


def test_headphone_play_and_pause_keys():
    assert parse_events(packet(EV_KEY, 200, 1) + packet(EV_KEY, 201, 1)) == [Event.PLAY, Event.PLAY]


def test_backlight_without_permission_does_not_stop_the_screen(tmp_path):
    s = screen(tmp_path)
    (tmp_path / "bl_power").chmod(0o444)
    s.update(MessageView("A"), awake=True)
    s.update(MessageView("A"), awake=False)
    assert (tmp_path / "fb").stat().st_size == 320 * 240 * 2


def test_new_input_devices_are_opened_once(tmp_path):
    a, b = tmp_path / "event0", tmp_path / "event1"
    a.touch()
    opened = {}
    open_new(opened, [str(a), str(tmp_path / "event9")])
    assert list(opened) == [str(a)]
    b.touch()
    first = opened[str(a)]
    open_new(opened, [str(a), str(b)])
    assert list(opened) == [str(a), str(b)] and opened[str(a)] == first
