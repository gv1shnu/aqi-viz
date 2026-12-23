import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

import bulletin
import update_data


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


def test_bad_rows_are_refused():
    delhi = {"city": "Delhi", "aqi": 300}
    update_data.check([delhi], date(2026, 1, 1))
    with pytest.raises(ValueError):
        update_data.check([delhi, delhi], date(2026, 1, 1))
    with pytest.raises(ValueError):
        update_data.check([{"city": "Delhi", "aqi": 900}], date(2026, 1, 1))
