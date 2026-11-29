"""refrigerant.py - which gases leak from a heat pump, by the refrigerant chosen.

Shared by electric_heat_pump.py and gas_engine_heat_pump.py (revision of
November 2026). Not an energy system: it has no compute() and no entry in
config.SYSTEMS.

The inventory inherited from LCA4DHC emitted pentafluoroethane (R-125) AND
difluoromethane (R-32), each at the full leaked mass, whatever the gas, and
used the gas only to switch leakage off for R290. Here the leaked mass is split
by the mass composition of the refrigerant, so that R32 leaks only R-32 and
R410a leaks half R-125 and half R-32. R290 (propane) is not inventoried, as
before, but now in every leakage row.
"""

import numpy as np

# Mass shares of the two leakage flows of the inventory (R-410A: 50/50 by mass).
COMPOSITION = {
    "R32":   {"R125": 0.0, "R32": 1.0},
    "R410A": {"R125": 0.5, "R32": 0.5},
    "R290":  {"R125": 0.0, "R32": 0.0},
}

# Gas assumed when the worksheet has no 'Refrigerant gas' column (gas engine heat pump).
DEFAULT_GAS = "R32"


def _key(gas):
    return str(gas).strip().upper().replace("-", "").replace(" ", "")


def shares(gases):
    """Mass shares of the two leakage flows, per building.

    Parameters
    ----------
    gases : array-like of str
        The 'Refrigerant gas' of each building ('R32', 'R410a', 'R290';
        case, hyphens and spaces ignored).

    Returns
    -------
    tuple of numpy.ndarray
        r125 and r32, the mass shares of pentafluoroethane and difluoromethane,
        and tracked (0 for R290, 1 otherwise), which scales the refill.

    Raises
    ------
    ValueError
        If a gas is not in COMPOSITION, instead of guessing its composition.
    """
    keys = [_key(g) for g in np.atleast_1d(gases)]
    unknown = sorted({k for k in keys if k not in COMPOSITION})
    if unknown:
        raise ValueError(
            f"Refrigerant gas {unknown} not supported; use one of "
            f"{sorted(COMPOSITION)} (energy_systems/refrigerant.py)")
    r125 = np.array([COMPOSITION[k]["R125"] for k in keys], dtype=float)
    r32 = np.array([COMPOSITION[k]["R32"] for k in keys], dtype=float)
    tracked = np.array([0.0 if k == "R290" else 1.0 for k in keys])
    return r125, r32, tracked
