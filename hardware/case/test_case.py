import itertools

import pytest
from build123d import Cylinder, Location, Vector

import params as p
from case import back, board, box, components, front, slab

KINDS = ("thin", "deep")
FRONT = front()
BACKS = {k: back(k) for k in KINDS}


def overlap(a, b):
    common = a & b
    if common is None:
        return 0.0
    return sum(s.volume for s in common.solids())


@pytest.mark.parametrize("part", [FRONT, *BACKS.values()])
def test_each_part_is_one_printable_solid(part):
    assert len(part.solids()) == 1 and part.is_valid


@pytest.mark.parametrize("kind,depth", [("thin", 17.0), ("deep", 24.0)])
def test_outer_size(kind, depth):
    size = (FRONT + BACKS[kind]).bounding_box().size
    assert (size.X, size.Y, size.Z) == pytest.approx((80, 125, depth), abs=0.01)


@pytest.mark.parametrize("kind", KINDS)
def test_components_do_not_touch_each_other(kind):
    parts = components(kind)
    for (a, pa), (b, pb) in itertools.combinations(parts.items(), 2):
        assert overlap(pa, pb) < 0.01, (a, b)


@pytest.mark.parametrize("kind", KINDS)
def test_components_fit_inside_the_shells(kind):
    for name, part in components(kind).items():
        assert overlap(part, FRONT) < 0.01, (name, "przód")
        assert overlap(part, BACKS[kind]) < 0.01, (name, "tył")


@pytest.mark.parametrize("kind", KINDS)
def test_front_and_back_fit_together(kind):
    assert overlap(FRONT, BACKS[kind]) < 0.01


@pytest.mark.parametrize("kind", KINDS)
def test_battery_is_never_squeezed(kind):
    x0, y0, d0, x1, y1, d1 = p.BATTERY[kind]
    swollen = board((x0 - 0.9, y0 - 0.9, d0, x1 + 0.9, y1 + 0.9, d1 + p.SWELL - 0.01), 1.9)
    others = {n: c for n, c in components(kind).items() if n != "ogniwo"}
    for name, part in {**others, "przód": FRONT, "tył": BACKS[kind]}.items():
        assert overlap(swollen, part) < 0.01, name


@pytest.mark.parametrize("kind", KINDS)
def test_plugs_and_card_go_in_from_outside(kind):
    shell = FRONT + BACKS[kind]
    y = -p.L / 2
    probes = {name: Location((x, y, -p.JACK_AXIS), (90, 0, 0)) * Cylinder(2.5, 6) for name, x in p.JACKS.items()}
    probes["USB-C"] = box((p.USB_X - 4.5, y - 3, p.USB_AXIS - 1.6, p.USB_X + 4.5, y + 3, p.USB_AXIS + 1.6))
    probes["microSD"] = box((p.SD_X - 5.5, -y - 3, p.SEAM - 0.5, p.SD_X + 5.5, -y + 3, p.SEAM + 0.5))
    for name, probe in probes.items():
        assert overlap(probe, shell) < 0.01, name


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("x,y,dx,dy", p.SCREWS)
def test_screws_line_up_and_have_material(kind, x, y, dx, dy):
    turn = (90, 0, 0) if dy else (0, 90, 0)
    hole = Location((x + dx * 0.3, y + dy * 0.3, -p.SCREW_D)) * Cylinder(1.0, 1.5, rotation=turn)
    assert overlap(hole, FRONT) < 0.01, "śruba nie przechodzi swobodnie przez przód"
    centre = Vector(x + dx * 2.6, y + dy * 2.6, -p.SCREW_D)
    sleeve = Location(centre) * Cylinder(1.7, 1.0, rotation=turn)
    assert overlap(sleeve, BACKS[kind]) > 4, "wokół śruby w tyle jest za mało materiału"


def test_screen_and_wheel_are_visible():
    x0, y0, x1, y1 = p.LCD_ACTIVE
    assert overlap(box((x0, y0, -1, x1, y1, p.FACE + 0.1)), FRONT) < 0.01
    assert overlap(Location((*p.WHEEL, 0)) * Cylinder(p.WHEEL_D / 2 + 0.3, 4), FRONT) < 0.01


@pytest.mark.parametrize("holes,depth", [(p.LCD_HOLES, p.LCD_PCB_D), (p.WHEEL_HOLES, p.WHEEL_PCB[2]),
                                         (p.PI_HOLES, p.PI_PCB_D), (p.CHARGER_HOLES, p.CHARGER[2])])
def test_every_board_has_posts_to_screw_into(holes, depth):
    assert len(holes) == 4
    for x, y in holes:
        ring = Location((x, y, -depth + 0.5)) * (Cylinder(2.0, 0.9) - Cylinder(1.0, 0.9))
        assert overlap(ring, FRONT) == pytest.approx(ring.volume, rel=0.02), (x, y)
        above = Location((x, y, -depth - 0.5)) * Cylinder(2.0, 0.9)
        assert overlap(above, FRONT) < 0.01, "słupek jest za wysoki"


@pytest.mark.parametrize("kind", KINDS)
def test_nothing_sticks_out_except_the_wheel_and_the_card(kind):
    hull = slab(p.W / 2, p.L / 2, p.R, 0, p.DEPTH[kind])
    for name, part in components(kind).items():
        outside = part.volume - overlap(part, hull)
        if name == "kółko":
            assert 0 < outside < 3.15 * (p.WHEEL_D / 2) ** 2 * p.WHEEL_PROUD
        elif name == "Raspberry Pi":
            assert 0 <= outside < 11 * 1.0 * 0.5  # karta wystaje najwyżej pół milimetra
        else:
            assert outside < 0.01, name


@pytest.mark.parametrize("shift", [1, 3, 6, 10, 15])
def test_boards_slide_into_the_front_from_behind(shift):
    for name, part in components("thin").items():
        if name != "ogniwo":
            assert overlap(Location((0, 0, -shift)) * part, FRONT) < 0.01, name


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("shift", [1, 3, 6, 10, 15])
def test_back_with_battery_closes_over_mounted_electronics(kind, shift):
    parts = components(kind)
    battery = parts.pop("ogniwo")
    for moving in (Location((0, 0, -shift)) * BACKS[kind], Location((0, 0, -shift)) * battery):
        for name, part in {**parts, "przód": FRONT}.items():
            assert overlap(moving, part) < 0.01, name
