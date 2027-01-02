"""Test foc core transforms."""

import mlx.core as mx
import pytest
from hypothesis import given
from hypothesis import strategies as st
from mlx.core import array

from foc_mlx import clarke, duty_cycle, inv_clarke, inv_park, park, svm

ZERO = array(0)
ONE = array(1)
EMPTY = array([])
INV_SQRT2 = mx.sqrt(array(0.5))
TWO_PI = 2.0 * mx.pi


def test_clarke() -> None:
    """Test the Clarke transform."""
    # Test valid case.
    theta = ZERO  # motor electrical angle, in radian
    i_a = mx.sin(theta)  # phase currents
    i_b = mx.sin(theta - TWO_PI / 3)
    i_alpha, i_beta = clarke(i_a, i_b)
    assert mx.isclose(i_alpha, ZERO)
    assert mx.isclose(i_beta, -ONE)

    # Ensure error raised for empty input array.
    with pytest.raises(ValueError):
        _ = clarke(EMPTY, i_b)

    # Ensure error raised for mismatched size inputs.
    with pytest.raises(ValueError):
        _ = clarke(array([0, 1]), i_b)

    # Ensure error raised for mismatched shape inputs.
    with pytest.raises(ValueError):
        _ = clarke(mx.ones((3, 1)), mx.ones((1, 3)))

    # Ensure error raised for incorrect input type.
    with pytest.raises(AttributeError):
        _ = clarke(0.0, i_b)  # ty: ignore


def test_park() -> None:
    """Test the Park transform."""
    # Test valid case.
    theta = array(TWO_PI / 8)  # motor electrical angle, in radian
    i_alpha = ZERO  # transformed currents
    i_beta = -ONE
    i_d, i_q = park(i_alpha, i_beta, theta)
    assert mx.isclose(i_d, -INV_SQRT2)
    assert mx.isclose(i_q, -INV_SQRT2)

    # Ensure error raised for empty input array.
    with pytest.raises(ValueError):
        _ = park(EMPTY, i_beta, theta)

    # Ensure error raised for mismatched shape inputs.
    with pytest.raises(ValueError):
        _ = park(mx.ones((3, 1)), mx.ones((1, 3)), mx.ones((3, 1)))

    # Ensure error raised for incorrect input type.
    with pytest.raises(AttributeError):
        _ = park(0.0, i_beta, theta)  # ty: ignore


def test_inv_clarke() -> None:
    """Test the Inverse Clarke transform."""
    # Test valid case.
    v_alpha = -ONE  # transformed voltages
    v_beta = ZERO
    v_a, v_b, v_c = inv_clarke(v_alpha, v_beta)
    assert mx.isclose(v_a, -ONE)
    assert mx.isclose(v_b, array(0.5))
    assert mx.isclose(v_c, array(0.5))

    # Ensure error raised for empty input array.
    with pytest.raises(ValueError):
        _ = inv_clarke(EMPTY, v_beta)


def test_inv_park() -> None:
    """Test the Inverse Park transform."""
    # Test valid case.
    theta = array(TWO_PI / 8)  # motor electrical angle, in radian
    v_d = ZERO  # DQ voltages
    v_q = ONE
    v_alpha, v_beta = inv_park(v_d, v_q, theta)
    assert mx.isclose(v_alpha, -INV_SQRT2)
    assert mx.isclose(v_beta, INV_SQRT2)

    # Ensure error raised for empty input array.
    with pytest.raises(ValueError):
        _ = inv_park(EMPTY, v_q, theta)


def test_duty_cycle() -> None:
    """Test the duty cycle computation."""
    # Test valid case.
    v_bus: float = 48  # bus voltage
    v_in = array(-24)  # input voltage
    t_out = duty_cycle(v_in, v_bus)
    assert mx.isclose(t_out, array(0.25))

    # Check clipping when v_in greater than v_bus.
    v_in = array(50)  # input voltage above v_bus
    t_out = duty_cycle(v_in, v_bus)
    assert mx.isclose(t_out, array(1.0))

    # Ensure error raised when v_bus is zero.
    with pytest.raises(ValueError):
        _ = duty_cycle(v_in, 0)

    # Ensure error raised when v_bus is NaN.
    with pytest.raises(ValueError):
        _ = duty_cycle(v_in, mx.nan)

    # Ensure error raised for empty input array.
    with pytest.raises(ValueError):
        _ = duty_cycle(EMPTY, v_bus)


def test_svm() -> None:
    """Test the Space Vector Modulation function."""
    # Test valid case.
    v_bus: float = 48  # bus voltage, in Volt
    v_pk: float = 16  # peak voltage, in Volt
    theta = array(TWO_PI / 12)  # motor electrical angle, in radian
    v_a = v_pk * mx.sin(theta)  # phase voltages
    v_b = v_pk * mx.sin(theta - TWO_PI / 3)
    v_c = v_pk * mx.sin(theta - 2 * TWO_PI / 3)
    t_a, t_b, t_c = svm(v_a, v_b, v_c, v_bus)
    assert mx.isclose(t_a, array(0.625))
    assert mx.isclose(t_b, array(0.375))
    assert mx.isclose(t_c, array(0.625))

    # Ensure error raised for empty input array.
    with pytest.raises(ValueError):
        _ = svm(EMPTY, v_b, v_c, v_bus)

    # Ensure error raised when v_bus is zero.
    with pytest.raises(ValueError):
        _ = svm(v_a, v_b, v_c, 0.0)


#
# Test forward-inverse equivalence, using lean proof as reference.
#


def test_fwd_inv() -> None:
    """Test forward-inverse equivalence for Clarke and Park.

    This approach restricts input phases to sinusoids separated by 120°,
    and the inputs to the Park transform come from the outputs of the Clarke.
    """
    theta = mx.arange(-TWO_PI, TWO_PI, TWO_PI / 1000)  # motor electrical angle, in radian
    i_a = mx.sin(theta)  # phase currents, in Amp
    i_b = mx.sin(theta - TWO_PI / 3)

    # Forward -> inverse Clarke.
    i_alpha, i_beta = clarke(i_a, i_b)
    i_ao, i_bo, i_co = inv_clarke(i_alpha, i_beta)
    assert mx.allclose(i_ao, i_a, atol=EPS)
    assert mx.allclose(i_bo, i_b, atol=EPS)
    assert mx.allclose(i_co, -i_a - i_b, atol=EPS)

    # Forward -> inverse Park.
    i_d, i_q = park(i_alpha, i_beta, theta)
    i_alphao, i_betao = inv_park(i_d, i_q, theta)
    assert mx.allclose(i_alphao, i_alpha, atol=EPS)
    assert mx.allclose(i_betao, i_beta, atol=EPS)


# Setup `hypothesis` input parameters.
current = st.floats(-30.0, 30.0, width=32)
angle = st.floats(-12.0, 12.0, width=32)
pairs = st.lists(st.tuples(current, current), min_size=1, max_size=64)
triples = st.lists(st.tuples(current, current, angle), min_size=1, max_size=64)
EPS = 1e-4


@given(pairs)
def test_clarke_fwd_inv(samples: list[tuple[float, float]]) -> None:
    """Test forward-inverse Clarke.

    This approach places no restriction on inputs to the Clarke transform.
    """
    i_a = mx.array([x for x, _ in samples])
    i_b = mx.array([y for _, y in samples])
    i_alpha, i_beta = clarke(i_a, i_b)
    i_ao, i_bo, i_c = inv_clarke(i_alpha, i_beta)
    assert mx.allclose(i_alpha, i_a, atol=EPS)  # `alpha` phase aligned with input `a`
    assert mx.allclose(i_ao, i_a, atol=EPS)
    assert mx.allclose(i_bo, i_b, atol=EPS)
    assert mx.allclose(i_c, -i_a - i_b, atol=EPS)


@given(triples)
def test_park_fwd_inv(samples: list[tuple[float, float, float]]) -> None:
    """Test forward-inverse Park.

    This approach places no restriction on inputs to the Park transform.
    """
    i_alpha = mx.array([x for x, _, _ in samples])
    i_beta = mx.array([y for _, y, _ in samples])
    theta = mx.array([z for _, _, z in samples])
    i_d, i_q = park(i_alpha, i_beta, theta)
    i_alphao, i_betao = inv_park(i_d, i_q, theta)
    assert mx.allclose(i_alphao, i_alpha, atol=EPS)
    assert mx.allclose(i_betao, i_beta, atol=EPS)
