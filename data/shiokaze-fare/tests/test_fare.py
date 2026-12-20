import pytest

from shiokaze_fare import fare


def test_base():
    assert fare("近距離", 1.0) == 800


def test_extra_weight():
    assert fare("中距離", 4.0) == 1100 + 150 * 2


def test_fraction_rounds_up():
    # 2.5kg は 3kg として 1kg 分を加算する
    assert fare("遠距離", 2.5) == 1500 + 150


def test_cool():
    assert fare("近距離", 2.0, cool=True) == 800 + 330


def test_unknown_zone():
    with pytest.raises(ValueError):
        fare("離島", 1.0)
