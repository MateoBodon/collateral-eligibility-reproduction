"""Count clearing spreads of the three public schedules using exact arithmetic.

Codex-authored independent check, based on the public figure specifications in
'When Collateral Eligibility Increases Treasury Scarcity' (materials v1.0.0).
Run from the repository root with Python 3.12. See CLEARING.md for the argument.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import json


@dataclass(frozen=True)
class Economy:
    supply: F
    i_budget: F
    i_cap: F
    e_cap: F
    scale: F
    n: int  # Eligible quantity before capping is (scale / price) ** (n / q).
    q: int


A = F(1, 4)
TIE = F(1, 4)
TOL = F(1, 10**14)
CASES = {
    "capped": Economy(F(9, 16), F(1, 4), F(1, 4), F(2), F(1, 4), 4, 1),
    "responsive": Economy(F(9, 16), F(3, 16), F(1, 2), F(2), F(1, 4), 4, 1),
    "unique": Economy(F(13, 8), F(1, 4), F(1), F(3), F(1, 2), 3, 2),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sign(value):
    return (value > 0) - (value < 0)


class Poly:
    """Univariate polynomial, constant coefficient first."""
    def __init__(self, *coefficients):
        self.coeff = coefficients

    def __add__(self, other):
        out = [0] * max(len(self.coeff), len(other.coeff))
        for vec in (self.coeff, other.coeff):
            for j, value in enumerate(vec):
                out[j] += value
        return Poly(*out)

    def __sub__(self, other):
        return self + (-1) * other

    def __mul__(self, other):
        if not isinstance(other, Poly):
            return Poly(*(x * other for x in self.coeff))
        out = [0] * (len(self.coeff) + len(other.coeff) - 1)
        for i, a in enumerate(self.coeff):
            for j, b in enumerate(other.coeff):
                out[i + j] += a * b
        return Poly(*out)

    __rmul__ = __mul__

    def __pow__(self, power):
        out = Poly(1)
        for _ in range(power):
            out = out * self
        return out

    def signs(self):
        """Definite sign on z > 0 if available, then Descartes variations."""
        s = [sign(c) for c in self.coeff if c]
        require(s, "Identically zero polynomial. Resolve this case separately.")
        v = sum(a != b for a, b in zip(s, s[1:]))
        return (s[0] if v == 0 else 0), v


def terms(e, x, u, adopted, i_capped, tie, fixed):
    """Homogeneous residuals for spread d=x/u, evaluated on numbers or polynomials."""
    t = u - x
    w = t if adopted else u
    i = e.i_cap * x * u if i_capped else e.i_budget * u**2
    r = x * (e.supply * u - A * t) - i
    cap = x * w * (e.e_cap if fixed is None else fixed) - r
    if fixed is not None:
        return r, cap, u  # Positive sentinel. There is no free-quantity branch.
    price = tie**2 * u**2 + x * t if adopted else x * u
    free = (x * w)**e.q * (e.scale * u**2)**e.n - r**e.q * price**e.n
    return r, cap, free


def excess_sign(e, d, adopted, tie=TIE, fixed=None):
    r, cap, free = terms(e, d, F(1), adopted, d * e.i_cap <= e.i_budget, tie, fixed)
    return 1 if r < 0 else min(sign(cap), sign(free))


def count_open(e, a, b, adopted, tie, fixed):
    """Return 0 or 1 certified roots in (a,b), or None to request subdivision."""
    r, cap, free = terms(e, Poly(a, b), Poly(1, 1), adopted,
                         b * e.i_cap <= e.i_budget, tie, fixed)
    # Negative residual already means excess demand. Otherwise both cap
    # and free quantity must cover it. Never infer a deficit by squaring
    # a residual whose sign has not been established.
    sr, _ = r.signs()
    sc, vc = cap.signs()
    sf, vf = free.signs()
    if sr < 0 or sc < 0 or (sr > 0 and sf < 0) or (sc > 0 and sf > 0):
        return 0
    if (sf > 0 and vc == 1) or (sr > 0 and sc > 0 and vf == 1):
        return 1
    return None


def isolate(e, adopted, tie=TIE, fixed=None):
    """Isolate roots on (tie,1), checking the adoption correspondence separately."""
    require(0 < tie < F(1, 2), "Check the adoption threshold")
    require(fixed is None or 0 < fixed <= e.e_cap, "Infeasible fixed quantity")

    def point(d):
        return excess_sign(e, d, adopted, tie, fixed)

    # Control falls up to the tie. Both tails are nonincreasing beyond exit.
    require(excess_sign(e, tie, False, tie, fixed) > 0 and point(F(1)) < 0,
            "Outer exclusion failed. Expand the domain.")
    breakpoints = {tie, F(1, 2), F(3, 4), F(1)}
    i_kink = e.i_budget / e.i_cap
    if tie < i_kink < 1:
        breakpoints.add(i_kink)
    knots = sorted(breakpoints)
    roots = [(d, d) for d in knots[1:-1] if point(d) == 0]
    if adopted and point(tie) <= 0:
        roots.append((tie, tie))  # Some optimal mixture clears exactly here.

    def visit(a, b, depth):
        count = count_open(e, a, b, adopted, tie, fixed)
        if count == 0:
            return
        if count == 1 and b - a <= TOL and point(a) * point(b) < 0:
            roots.append((a, b))
            return
        require(depth < 80, f"Unresolved branch in ({a}, {b})")
        mid = (a + b) / 2
        if point(mid) == 0:
            roots.append((mid, mid))
        visit(a, mid, depth + 1)
        visit(mid, b, depth + 1)

    for a, b in zip(knots, knots[1:]):
        visit(a, b, 0)
    return sorted(roots)


def fixed_control(e, control):
    # At control clearing the eligible investor holds the residual bill supply.
    quantities = [e.supply - A * (1 - d) - min(e.i_cap, e.i_budget / d)
                  for d in control]
    brackets = []
    for quantity in quantities:
        roots = isolate(e, True, fixed=quantity)
        require(len(roots) == 1, "Expected one fixed-quantity solution")
        brackets.append(roots[0])
    # The residual and the fixed-quantity clearing spread are nondecreasing.
    result = {"spread": (brackets[0][0], brackets[1][1]), "quantity": quantities}
    if result["spread"] == (TIE, TIE):
        other = A * (1 - TIE) + min(e.i_cap, e.i_budget / TIE)
        shares = sorted((other + q - e.supply) / (TIE * q) for q in quantities)
        require(0 <= shares[0] <= shares[1] <= 1, "Infeasible adoption mix")
        result["fraction_adopting"] = shares
    return result


def certify():
    result = {}
    for name, e in CASES.items():
        (control,) = isolate(e, False)
        eligible = isolate(e, True)
        fixed = fixed_control(e, control)
        gap = eligible[0][0] - control[1], eligible[0][1] - control[0]
        require(gap[0] > 0 and fixed["spread"][1] < control[0], name)
        result[name] = dict(control=control, eligible=eligible, least_increase=gap,
                            fixed_at_control=fixed)

    fees = {}
    for tie in [F(2549, 10000), F(51, 200)]:
        (root,) = isolate(CASES["unique"], True, tie=tie)
        test = sign(2 - (1 + 4 * tie**2)**3)
        require(test != 0 and all(sign(d - F(1, 2)) == test for d in root),
                "Fee comparison disagrees with the clearing spread")
        fees[str(tie**2)] = root
    result["unique_fee_perturbation"] = fees
    return result


if __name__ == "__main__":
    print(json.dumps(certify(), default=str, indent=2))
