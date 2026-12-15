"""Field Oriented Control core transforms.

Power variant forms of the Park/Clarke transforms and Space Vector Modulation.
"""

import math

import mlx.core as mx
from mlx.core import array

_SQRT3 = math.sqrt(3.0)


def clarke(i_a: array, i_b: array) -> tuple[array, array]:
    """Clarke Transform, power variant form.

    Transform 3-phase current into 2-phase orthogonal representation in stationary
    reference frame, with alpha aligned to A-phase axis.

    Parameters:
        i_a: A-phase current array.
        i_b: B-phase current array.

    Returns:
        i_alpha: alpha current array, aligned to `i_a`.
        i_beta: beta current array.

    Raises:
        AttributeError: invalid input type.
        ValueError: invalid array shape.
    """
    if (i_a.size <= 0) or (i_a.shape != i_b.shape):
        msg = "Invalid array shape."
        raise ValueError(msg)

    i_alpha = i_a  # alpha frame aligned with a-phase
    i_beta = (i_a + 2.0 * i_b) / _SQRT3
    return i_alpha, i_beta


def park(i_alpha: array, i_beta: array, theta: array) -> tuple[array, array]:
    """Park Transform.

    Transform stationary alpha-beta frame to rotating DQ frame, given motor electrical angle.

    Parameters:
        i_alpha: alpha current array.
        i_beta: beta current array.
        theta: motor electrical angle array in radian.

    Returns:
        i_d: direct current array.
        i_q: quadrature current array.

    Raises:
        AttributeError: invalid input type.
        ValueError: invalid array shape.
    """
    if (theta.size <= 0) or (i_alpha.shape != theta.shape) or (i_beta.shape != theta.shape):
        msg = "Invalid array shape."
        raise ValueError(msg)

    i_d = i_alpha * mx.cos(theta) + i_beta * mx.sin(theta)
    i_q = -i_alpha * mx.sin(theta) + i_beta * mx.cos(theta)
    return i_d, i_q


def inv_clarke(v_alpha: array, v_beta: array) -> tuple[array, array, array]:
    """Inverse Clarke Transform, power variant form.

    Parameters:
        v_alpha: alpha voltage array.
        v_beta: beta voltage array.

    Returns:
        v_a: A-phase voltage array.
        v_b: B-phase voltage array.
        v_c: C-phase voltage array.

    Raises:
        AttributeError: invalid input type.
        ValueError: invalid array shape.
    """
    if (v_alpha.size <= 0) or (v_alpha.shape != v_beta.shape):
        msg = "Invalid array shape."
        raise ValueError(msg)

    v_a = v_alpha
    v_b = (-v_alpha + _SQRT3 * v_beta) / 2.0
    v_c = (-v_alpha - _SQRT3 * v_beta) / 2.0
    return v_a, v_b, v_c


def inv_park(v_d: array, v_q: array, theta: array) -> tuple[array, array]:
    """Inverse Park Transform.

    Parameters:
        v_d: direct voltage array.
        v_q: quadrature voltage array.
        theta: motor electrical angle array in radian.

    Returns:
        v_alpha: alpha voltage array.
        v_beta: beta voltage array.

    Raises:
        AttributeError: invalid input type.
        ValueError: invalid array shape.
    """
    if (theta.size <= 0) or (v_d.shape != theta.shape) or (v_q.shape != theta.shape):
        msg = "Invalid array shape."
        raise ValueError(msg)

    v_alpha = v_d * mx.cos(theta) - v_q * mx.sin(theta)
    v_beta = v_d * mx.sin(theta) + v_q * mx.cos(theta)
    return v_alpha, v_beta


def svm(v_a: array, v_b: array, v_c: array, v_bus: float) -> tuple[array, array, array]:
    """Space Vector Modulation (SVM).

    Shift phase voltages to minimize torque ripple and convert to duty cycle.

    Parameters:
        v_a: A-phase voltage array.
        v_b: B-phase voltage array.
        v_c: C-phase voltage array.
        v_bus: bus voltage float.

    Returns:
        t_a: A-phase duty cycle array.
        t_b: B-phase duty cycle array.
        t_c: C-phase duty cycle array.

    Raises:
        AttributeError: invalid input type.
        ValueError: invalid array shape or invalid bus voltage.
    """
    if (v_a.size <= 0) or (v_a.shape != v_b.shape) or (v_b.shape != v_c.shape):
        msg = "Invalid array shape."
        raise ValueError(msg)

    if not (v_bus > 0):
        msg = "Invalid bus voltage."
        raise ValueError(msg)

    # Calculate neutral-point voltages.
    v = mx.stack([v_a, v_b, v_c])
    v_np = (mx.max(v, 0) + mx.min(v, 0)) / 2.0

    # Shift voltages and convert to duty cycle.
    t_a = duty_cycle(v_a - v_np, v_bus)
    t_b = duty_cycle(v_b - v_np, v_bus)
    t_c = duty_cycle(v_c - v_np, v_bus)

    return t_a, t_b, t_c


def duty_cycle(v: array, v_bus: float) -> array:
    """Convert phase voltage to duty cycle.

    Note:
        - Input phase voltage `v` is signed. Input bus voltage `v_bus` must be greater than zero.
        - Absolute input voltages greater than `v_bus` are clipped.
        - Output duty cycle `t` is between 0 and 1 (0.5 is zero output voltage).

    Parameters:
        v: input voltage array.
        v_bus: bus voltage float.

    Returns:
        t: duty cycle array.

    Raises:
        AttributeError: invalid input type.
        ValueError: invalid array shape or invalid bus voltage.
    """
    if v.size <= 0:
        msg = "Invalid array shape."
        raise ValueError(msg)

    if not (v_bus > 0):
        msg = "Invalid bus voltage."
        raise ValueError(msg)

    # shift input voltage and scale by bus voltage
    t = (1.0 + v / v_bus) / 2.0
    return mx.clip(t, 0, 1)  # clip to 0-1
