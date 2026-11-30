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


# ---- Round 1: added after reading the survivor report (mutation feedback) ----
def test_error_message_is_exact():
    with pytest.raises(ValueError) as e:
        shipping_cost(0, 100)
    assert str(e.value) == "weight and distance must be positive"


def test_zero_distance_is_invalid():
    with pytest.raises(ValueError):
        shipping_cost(1, 0)


def test_distance_of_one_is_valid():
    assert shipping_cost(1, 1) == 5.0


def test_weight_boundary_20():
    assert shipping_cost(20, 100) == 9.0      # 20 kg is still the medium tier
    assert shipping_cost(21, 100) == 15.0


def test_weight_boundary_5():
    assert shipping_cost(5, 100) == 5.0       # 5 kg is still the light tier
    assert shipping_cost(6, 100) == 9.0


def test_distance_boundary_500():
    assert shipping_cost(1, 500) == 5.0
    assert shipping_cost(1, 501) == 5.01


def test_member_discount_threshold_exact_10():
    assert shipping_cost(1, 1000, member=True) == 10.0   # base == 10: no discount


def test_member_discount_just_above_10():
    assert shipping_cost(1, 1050, member=True) == 8.5    # base 10.5 -> 8.5


def test_result_is_rounded_to_cents():
    r = shipping_cost(1, 500.5)
    assert r == round(r, 2)
