import itertools

import pytest
from build123d import Cylinder, Location, Vector

import params as p
from case import back, board, box, components, front, plexi, slab

LAYOUTS = {k: p.layout(k) for k in p.VERSIONS}
FRONTS = {k: front(v) for k, v in LAYOUTS.items()}
BACKS = {k: back(v) for k, v in LAYOUTS.items()}
PANES = {k: plexi(v) for k, v in LAYOUTS.items()}
PARTS = {k: components(v) for k, v in LAYOUTS.items()}
ON_FRONT = ("ekran", "kółko", "DAC")
ON_BACK = ("Raspberry Pi", "ładowarka", "ogniwo")
pytestmark = pytest.mark.parametrize("kind", list(LAYOUTS))
SHIFTS = (1, 3, 6, 10, 15)


def overlap(a, b):
    common = a & b
    return 0.0 if common is None else sum(s.volume for s in common.solids())


def move(part, dy=0.0, dd=0.0):
    return Location((0, dy, -dd)) * part


def test_each_shell_is_one_printable_solid(kind):
    for part in (FRONTS[kind], BACKS[kind]):
        assert len(part.solids()) == 1 and part.is_valid


def test_outer_size(kind):
    size = (PANES[kind] + FRONTS[kind] + BACKS[kind]).bounding_box().size
    assert (size.X, size.Y, size.Z) == pytest.approx({"24": (80, 116, 18.5), "20": (70, 108, 18.5)}[kind], abs=0.01)


def test_components_do_not_touch_each_other(kind):
    for (a, pa), (b, pb) in itertools.combinations(PARTS[kind].items(), 2):
        assert overlap(pa, pb) < 0.01, (a, b)


def test_components_fit_inside_the_shells(kind):
    assert set(PARTS[kind]) == {*ON_FRONT, *ON_BACK}
    for name, part in PARTS[kind].items():
        assert overlap(part, PANES[kind]) < 0.01, (name, "plexi")
        assert overlap(part, FRONTS[kind]) < 0.01, (name, "przód")
        assert overlap(part, BACKS[kind]) < 0.01, (name, "tył")


def test_front_and_back_fit_together(kind):
    assert overlap(FRONTS[kind], BACKS[kind]) < 0.01


def test_battery_is_never_squeezed(kind):
    x0, y0, d0, x1, y1, d1 = LAYOUTS[kind].BATTERY
    c = p.CLEAR - 0.01
    assert p.DEPTH - p.BACK - d1 >= 0.3 - 1e-6, "brak miejsca na taśmę pod ogniwem"
    swollen = board((x0 - c, y0 - c, d0 - p.SWELL, x1 + c, y1 + c, d1), 1.9)
    others = {n: q for n, q in PARTS[kind].items() if n != "ogniwo"}
    for name, part in {**others, "przód": FRONTS[kind], "tył": BACKS[kind]}.items():
        assert overlap(swollen, part) < 0.01, name


def test_battery_does_not_lie_on_the_jacks(kind):
    v = LAYOUTS[kind]
    assert v.BATTERY[1] - (v.DAC[1] + p.JACK_LONG) > 2


def test_plugs_and_card_go_in_from_outside(kind):
    v, shell = LAYOUTS[kind], PANES[kind] + FRONTS[kind] + BACKS[kind]
    y = -v.L / 2
    probes = {name: Location((x, y, -p.JACK_AXIS), (90, 0, 0)) * Cylinder(2.9, 6) for name, x in v.JACKS.items()}
    probes["USB-C"] = box((v.USB_X - 4.5, y - 3, p.USB_AXIS - 1.6, v.USB_X + 4.5, y + 3, p.USB_AXIS + 1.6))
    probes["microSD"] = box((v.SD_X - 5.5, -y - 3, p.SEAM - 0.5, v.SD_X + 5.5, -y + 3, p.SEAM + 0.5))
    for name, probe in probes.items():
        assert overlap(probe, shell) < 0.01, name


def test_plugs_do_not_collide_with_each_other(kind):
    xs = sorted([*LAYOUTS[kind].JACKS.values(), LAYOUTS[kind].USB_X])
    assert min(b - a for a, b in zip(xs, xs[1:])) >= 14  # wtyk słuchawek do 12 mm, wtyk USB-C do 13 mm


def test_screws_line_up_and_have_material(kind):
    for x, y, dx, dy in LAYOUTS[kind].SCREWS:
        turn = (90, 0, 0) if dy else (0, 90, 0)
        hole = Location((x + dx * 0.3, y + dy * 0.3, -p.SCREW_D)) * Cylinder(1.0, 1.5, rotation=turn)
        assert overlap(hole, FRONTS[kind]) < 0.01, "śruba nie przechodzi swobodnie przez przód"
        sleeve = Location(Vector(x + dx * 2.6, y + dy * 2.6, -p.SCREW_D)) * Cylinder(1.7, 1.0, rotation=turn)
        assert overlap(sleeve, BACKS[kind]) > 4, "wokół śruby w tyle jest za mało materiału"


def test_screen_and_wheel_are_visible(kind):
    v = LAYOUTS[kind]
    x0, y0, x1, y1 = v.LCD_ACTIVE
    assert x0 == -x1, "obraz nie jest na środku"
    assert overlap(box((x0, y0, -1, x1, y1, p.LCD_D[0])), FRONTS[kind]) < 0.01
    for part in (PANES[kind], FRONTS[kind]):
        assert overlap(Location((*v.WHEEL, 0)) * Cylinder(p.WHEEL_D / 2 + 0.3, 9), part) < 0.01


def test_whole_dac_is_visible(kind):
    x0, y0, _, x1, y1, _ = LAYOUTS[kind].DAC
    assert overlap(box((x0, y0, 0, x1, y1, p.DAC_PCB_D[0])), FRONTS[kind]) < 0.01


def test_pane_is_one_flat_sheet_with_room_for_tape(kind):
    v, pane = LAYOUTS[kind], PANES[kind]
    assert len(pane.solids()) == 1 and pane.bounding_box().size.Z == pytest.approx(p.PLEXI)
    assert p.FACE - p.PLEXI >= 0.2 - 1e-6, "brak miejsca na taśmę"
    rim = slab(v.W / 2, v.L / 2, p.R, p.FACE, p.FACE + 0.5) - slab(v.IW, v.IL, p.R - p.WALL, p.FACE - 1, p.FACE + 1)
    assert overlap(rim, FRONTS[kind]) > 0.95 * rim.volume, "taśma nie ma się czego trzymać"


def test_front_boards_have_arms_to_screw_into(kind):
    v = LAYOUTS[kind]
    for holes, depth in ((v.LCD_HOLES, p.LCD_PCB_D), (v.WHEEL_HOLES, v.WHEEL_PCB[2])):
        assert len(holes) == 4
        for x, y in holes:
            ring = Location((x, y, -depth + 0.5)) * (Cylinder(2.0, 0.9) - Cylinder(1.0, 0.9))
            assert overlap(ring, FRONTS[kind]) == pytest.approx(ring.volume, rel=0.02), (x, y)
            assert overlap(Location((x, y, -depth - 0.5)) * Cylinder(2.0, 0.9), FRONTS[kind]) < 0.01, "ramię za grube"
        assert overlap(Location((x, y, -p.FACE - 0.15)) * Cylinder(0.9, 0.28), FRONTS[kind]) > 0.65, "otwór przebija ramię"


def test_back_boards_are_held(kind):
    v = LAYOUTS[kind]
    for x, y in v.PI_HOLES:
        ring = Location((x, y, -p.PI_PCB_D - 0.5)) * (Cylinder(2.0, 0.9) - Cylinder(1.0, 0.9))
        assert overlap(ring, BACKS[kind]) == pytest.approx(ring.volume, rel=0.02), (x, y)
        assert overlap(Location((x, y, -p.DEPTH + 0.35)) * Cylinder(1.0, 0.68), BACKS[kind]) > 2, "otwór przebija plecy"
    for x, y in v.CHARGER_HOLES:
        pin = Location((x, y, -p.CHARGER_D[1] + 0.8)) * Cylinder(1.0, 1.5)
        assert overlap(pin, BACKS[kind]) == pytest.approx(pin.volume, rel=0.02), "brak kołka w otworze ładowarki"


def test_nothing_sticks_out_except_the_wheel_and_the_card(kind):
    v = LAYOUTS[kind]
    hull = slab(v.W / 2, v.L / 2, p.R, 0, p.DEPTH)
    for name, part in PARTS[kind].items():
        outside = part.volume - overlap(part, hull)
        if name == "kółko":
            assert 0 < outside < 3.15 * (p.WHEEL_D / 2) ** 2 * p.WHEEL_PROUD
        elif name == "Raspberry Pi":
            assert 0 <= outside < 11 * 1.0 * 0.5  # karta wystaje najwyżej pół milimetra
        else:
            assert outside < 0.01, name


def test_front_can_be_assembled(kind):
    parts, shell = PARTS[kind], FRONTS[kind]
    for name in ("kółko", "ekran"):  # od tyłu
        for dd in SHIFTS:
            assert overlap(move(parts[name], 0, dd), shell) < 0.01, (name, dd)
    for dd in SHIFTS:  # potem DAC, od przodu, a na koniec plexi
        for other in (shell, parts["kółko"], parts["ekran"]):
            assert overlap(move(parts["DAC"], 0, -dd), other) < 0.01, ("DAC", dd)
        for name in ON_FRONT:
            assert overlap(move(PANES[kind], 0, -dd), parts[name]) < 0.01, ("plexi", name, dd)


def test_dac_cannot_move_when_a_plug_is_pushed_or_pulled(kind):
    dac = PARTS[kind]["DAC"]
    for dy, dd in ((0.5, 0), (-0.5, 0), (0, 0.5)):
        assert overlap(move(dac, dy, dd), FRONTS[kind]) > 0.3, (dy, dd)
    assert overlap(move(dac, 0, -0.5), PANES[kind]) > 0.3, "plexi nie trzyma DAC-a od przodu"


def test_back_can_be_assembled(kind):
    for name in ON_BACK:
        for s in SHIFTS:
            assert overlap(move(PARTS[kind][name], 0, -s), BACKS[kind]) < 0.01, (name, s)


@pytest.mark.parametrize("shift", SHIFTS)
def test_halves_close_with_everything_mounted(kind, shift):
    fixed = {"plexi": PANES[kind], "przód": FRONTS[kind], **{n: PARTS[kind][n] for n in ON_FRONT}}
    moving = {"tył": BACKS[kind], **{n: PARTS[kind][n] for n in ON_BACK}}
    for (a, pa), (b, pb) in itertools.product(moving.items(), fixed.items()):
        assert overlap(move(pa, 0, shift), pb) < 0.01, (a, b)


def test_screws_m2x4_keep_away_from_the_parts(kind):
    from case import rod
    v = LAYOUTS[kind]
    for x, y, dx, dy in v.SCREWS:
        screw = rod(x, y, p.SCREW_D, dx, dy, 1.0, 0, 4.0)
        for name, part in PARTS[kind].items():
            assert screw.distance_to(part) >= 0.5, (name, x, y)


def test_card_can_be_pulled_with_a_fingernail(kind):
    v, top = LAYOUTS[kind], LAYOUTS[kind].L / 2
    nail = box((v.SD_X - 5, top - 1.2, p.SEAM - 4, v.SD_X + 5, top, p.SEAM + 4))  # paznokcie z obu stron karty
    for shell in (FRONTS[kind], BACKS[kind]):
        assert overlap(shell, nail) < 0.01


def test_pi_antenna_is_away_from_metal(kind):
    v, parts = LAYOUTS[kind], PARTS[kind]
    antenna = box(v.ANTENNA)
    assert antenna.distance_to(parts["ogniwo"]) >= 10, "antena przy ogniwie"
    x0, y0, _, x1, y1, _ = v.ANTENNA
    covered = max(0, min(x1, v.LCD[3]) - max(x0, v.LCD[0])) * max(0, min(y1, v.LCD[4]) - max(y0, v.LCD[1]))
    assert covered <= 0.25 * (x1 - x0) * (y1 - y0), "antena zasłonięta płytką ekranu"


def test_pi_sits_on_pins_through_its_holes(kind):
    v = LAYOUTS[kind]
    for x, y in v.PI_HOLES:
        pin = Location((x, y, -p.PI_PCB_D + 0.5)) * Cylinder(1.0, 0.9)
        assert overlap(pin, BACKS[kind]) == pytest.approx(pin.volume, rel=0.02), "brak kołka w otworze Pi"
