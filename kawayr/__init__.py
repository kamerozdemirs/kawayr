"""Educational cable calculations; not an installation design tool."""
from dataclasses import dataclass, asdict
from math import sqrt, isfinite

__version__ = '0.2.0'
SIZES = (0.5, 0.75, 1, 1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240, 300, 400, 500, 630, 800, 1000)
# Approximate bulk resistivity at 20 C (ohm mm2/m) and temperature coefficient /C.
MATERIALS = {'copper': (0.01724, 0.00393), 'aluminium': (0.02826, 0.00403)}

def number(name, value, minimum=0, strict=False):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not isfinite(value) or value < minimum or (strict and value == minimum):
        raise ValueError(f'{name} must be finite and {">" if strict else ">="} {minimum}')
    return float(value)

def factors(system, pf):
    if system not in ('dc', 'single', 'three'):
        raise ValueError('system must be dc, single or three')
    pf = number('power_factor', pf, strict=True)
    if pf > 1 or (system == 'dc' and pf != 1):
        raise ValueError('power factor must be in (0, 1]; DC requires 1')
    return (sqrt(3) if system == 'three' else 1), (3 if system == 'three' else 2), pf

def load_current(power_w, voltage_v, system='single', power_factor=1.0):
    """Current from electrical input active power, not motor shaft power."""
    k, _, pf = factors(system, power_factor)
    return number('power_w', power_w) / (k * number('voltage_v', voltage_v, strict=True) * pf)

def resistance_ohm_per_m(area_mm2, material='copper', temperature_c=70):
    if material not in MATERIALS:
        raise ValueError('material must be copper or aluminium')
    t = number('temperature_c', temperature_c, -20)
    if t > 120:
        raise ValueError('temperature_c must not exceed 120 C')
    rho, alpha = MATERIALS[material]
    return rho * (1 + alpha * (t - 20)) / number('area_mm2', area_mm2, strict=True)

@dataclass(frozen=True)
class Estimate:
    area_mm2: float
    current_a: float
    drop_v: float
    drop_percent: float
    conductor_loss_w: float
    within_drop_limit: bool


def evaluate(area_mm2, current_a, voltage_v, length_m, *, system='single', material='copper', power_factor=1.0, temperature_c=70, reactance_ohm_per_km=0.0, max_drop_percent=3.0):
    """Approximate steady-state drop for lagging PF; length is one way.

    No ampacity, short circuit, protection or installation compliance check.
    """
    _, conductors, pf = factors(system, power_factor)
    i = number('current_a', current_a)
    v = number('voltage_v', voltage_v, strict=True)
    length = number('length_m', length_m)
    x = number('reactance_ohm_per_km', reactance_ohm_per_km) / 1000
    limit = number('max_drop_percent', max_drop_percent, strict=True)
    if limit >= 100 or (system == 'dc' and x != 0):
        raise ValueError('drop limit must be below 100%; DC reactance must be zero')
    r = resistance_ohm_per_m(area_mm2, material, temperature_c)
    multiplier = sqrt(3) if system == 'three' else 2
    drop = multiplier * i * length * (r * pf + x * sqrt(max(0, 1 - pf**2)))
    percent = 100 * drop / v
    return Estimate(area_mm2, i, drop, percent, conductors * i**2 * r * length, percent <= limit)


def select_by_voltage_drop(current_a, voltage_v, length_m, **kwargs):
    """Smallest listed candidate meeting only the specified drop limit; None if none."""
    for area in SIZES:
        result = evaluate(area, current_a, voltage_v, length_m, **kwargs)
        if result.within_drop_limit:
            return result
    return None
