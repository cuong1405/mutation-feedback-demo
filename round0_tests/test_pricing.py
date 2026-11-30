import pytest
from pricing import shipping_cost


def test_basic_light_short():
    assert shipping_cost(1, 100) == 5.0


def test_medium_weight():
    assert shipping_cost(10, 100) == 9.0


def test_heavy_weight():
    assert shipping_cost(25, 100) == 15.0


def test_long_distance():
    assert shipping_cost(1, 1000) == 10.0


def test_express():
    assert shipping_cost(1, 100, express=True) == 7.5


def test_member_discount():
    assert shipping_cost(25, 100, member=True) == 13.0


def test_invalid_weight():
    with pytest.raises(ValueError):
        shipping_cost(0, 100)


def test_invalid_distance():
    with pytest.raises(ValueError):
        shipping_cost(1, -5)
