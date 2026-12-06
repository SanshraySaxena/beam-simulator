import numpy as np


def bracket(x, a, n):
    """<x - a>^n, for many x values at once."""
    x = np.asarray(x, dtype=float)
    if n == 0:
        return np.where(x >= a, 1.0, 0.0)
    return np.where(x > a, (x - a) ** n, 0.0)


def solve_beam(L, EI, support, point_loads=(), moments=(), dist_loads=()):
    terms = []            # each term is (coefficient, a, n): coefficient * <x - a>^n in M(x)
    total_force = 0.0
    moment_about_A = 0.0

    # 1. Loads -> bracket terms in M(x)
    for P, a in point_loads:
        terms.append((-P, a, 1))
        total_force += P
        moment_about_A += P * a

    for M0, a in moments:
        terms.append((M0, a, 0))
        moment_about_A += M0

    for w1, w2, a, b in dist_loads:
        k = (w2 - w1) / (b - a)
        terms.append((-w1 / 2, a, 2))
        terms.append((-k / 6, a, 3))
        terms.append((w2 / 2, b, 2))
        terms.append((k / 6, b, 3))
        total_force += (w1 + w2) / 2 * (b - a)
        moment_about_A += w1 * (b**2 - a**2) / 2 + k * ((b**3 - a**3) / 3 - a * (b**2 - a**2) / 2)

    # 2. Reactions
    if support == "Simply supported":
        By = moment_about_A / L
        Ay = total_force - By
        terms.append((Ay, 0, 1))
        reactions = {"Ay": Ay, "By": By}
    else:
        Ay = total_force
        MA = -moment_about_A
        terms.append((Ay, 0, 1))
        terms.append((MA, 0, 0))
        reactions = {"Ay": Ay, "MA": MA}

    beam = {"L": L, "EI": EI, "support": support, "terms": terms,
            "reactions": reactions, "C1": 0.0, "C2": 0.0}

    # 3. Integration constants
    if support == "Simply supported":
        beam["C2"] = -EIy_raw(beam, 0.0)
        beam["C1"] = -(EIy_raw(beam, L) + beam["C2"]) / L
    else:
        beam["C1"] = -EIt_raw(beam, 0.0)
        beam["C2"] = -EIy_raw(beam, 0.0)
    return beam


def EIt_raw(beam, x):
    return sum(c / (n + 1) * bracket(x, a, n + 1) for c, a, n in beam["terms"])


def EIy_raw(beam, x):
    return sum(c / ((n + 1) * (n + 2)) * bracket(x, a, n + 2) for c, a, n in beam["terms"])


def shear(beam, x):
    x = np.asarray(x, dtype=float)
    return sum((c * n * bracket(x, a, n - 1) for c, a, n in beam["terms"] if n >= 1),
               np.zeros_like(x))


def moment(beam, x):
    return sum(c * bracket(x, a, n) for c, a, n in beam["terms"])


def slope(beam, x):
    return (EIt_raw(beam, x) + beam["C1"]) / beam["EI"]


def deflection(beam, x):
    return (EIy_raw(beam, x) + beam["C1"] * x + beam["C2"]) / beam["EI"]
