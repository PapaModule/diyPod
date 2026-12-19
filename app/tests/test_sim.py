from diypod.menu import Event, ListView, Now, NowView, Track
from diypod.sim import rotation

NOW = NowView(Now(Track("a", "a", "a", "a"), 0.0, 1.0, True, 30), "DAC")
LIST = ListView("X", ("A", "B"), 0)


def test_up_means_louder_but_previous_row_in_lists():
    assert (rotation(True, NOW), rotation(False, NOW)) == (Event.CW, Event.CCW)
    assert (rotation(True, LIST), rotation(False, LIST)) == (Event.CCW, Event.CW)
