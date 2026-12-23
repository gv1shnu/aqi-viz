import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

import bulletin


def test_city_names():
    assert bulletin.city_name("Greater_Noida") == "Greater Noida"
    assert bulletin.city_name("Greater\nnoida") == "Greater Noida"
    assert bulletin.city_name("Mumbai") is None


def test_numbers():
    assert bulletin.first_number("54/59") == 54
    assert bulletin.first_number("85\n* AQ") == 85


def test_pollutants_with_small_digits_on_the_next_line():
    assert bulletin.pollutants("PM , O\n2.5 3") == "PM2.5, O3"
    assert bulletin.pollutants("CO, PM\n10") == "PM10, CO"
