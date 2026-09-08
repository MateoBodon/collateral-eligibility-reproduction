#!/usr/bin/env python3
"""Rational scalar checks for the activity extension; proofs are in the article, Appendix D.

These checks are illustrative algebra/accounting diagnostics, not a parameter
search, empirical validation, or substitute for the full-interval proofs.
Uses only Python's standard library and writes no files.
"""

from fractions import Fraction as F
import json
import math


checks = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)


def quarter_curvature(m, wealth, k, scale, h, p):
    """rho=1/4, G'(x)=scale*x**(-1/4), with exact rational arithmetic."""
    x_cap = (wealth - m) / k
    x_free = (scale / (h + k * p)) ** 4
    x = min(x_cap, x_free)
    q = m + k * x
    interior = x_free < x_cap
    dq = -4 * k * k * x / (h + k * p) if interior else F(0)
    alpha = k * x / q
    theta = k * p / (h + k * p)
    epsilon = -p * dq / q
    return x, q, dq, alpha, theta, epsilon, interior


m, wealth, k, scale = F(1, 16), F(2), F(1), F(1, 4)
rho = F(1, 4)

for label, h, p in [
    ("zero_noncollateral_cost", F(0), F(1, 4)),
    ("positive_noncollateral_cost", F(1, 16), F(3, 16)),
    ("wealth_cap", F(1, 16), F(1, 32)),
    ("high_price", F(1, 16), F(100)),
]:
    x, q, dq, alpha, theta, eps, interior = quarter_curvature(
        m, wealth, k, scale, h, p
    )
    check(label + ": wealth feasible", m <= q <= wealth)
    if interior:
        check(label + ": elasticity factorization", eps == alpha * theta / rho)
        check(label + ": expenditure derivative", q + p * dq == q * (1 - eps))
    else:
        check(label + ": capped elasticity zero", eps == 0)

# A positive noncollateral cost does not force expenditure monotonicity.
x, q, dq, alpha, theta, eps, interior = quarter_curvature(
    m, wealth, k, scale, F(1, 16), F(3, 16)
)
check("positive h interior activity", interior and x == 1)
check("positive h can have elastic collateral", eps == F(48, 17) and eps > 1)

# Same-spread eligibility comparison: all forms of the exact secant test agree.
b, fee, delta = F(1), F(1, 16), F(3, 4)
t = 1 - b * delta
c = fee + delta * t
xc, qc, *_ = quarter_curvature(m, wealth, k, scale, F(0), c)
xd, qd, *_ = quarter_curvature(m, wealth, k, scale, F(0), delta)
bill_change = t * qc - qd
activity_change = k * t * (xc - xd) - (1 - t) * (m + k * xd)
check("adoption and positive fee wedge", 0 < t < 1 and t * delta < c < delta)
check("activity-expansion identity", bill_change == activity_change)
check(
    "expenditure secant identity",
    (bill_change > 0) == (c * qc / (delta * qd) > c / (t * delta)),
)
arc = math.log(float(qc / qd)) / math.log(float(delta / c))
threshold = math.log(float(1 / t)) / math.log(float(delta / c))
check("arc threshold above one", threshold > 1)
check("arc and exact signs agree", (arc > threshold) == (bill_change > 0))

# At the CRRA boundary, the interior expenditure derivative is positive and
# approaches zero at release from the wealth cap (rho=1/4, m/W=3/4).
m_boundary, w_boundary = F(3, 2), F(2)
check("global CRRA boundary equality", rho == 1 - m_boundary / w_boundary)
for x_interior in [F(1, 4), F(1, 3), F(49, 100)]:
    eps_x = x_interior / (m_boundary + x_interior) / rho
    check("boundary expenditure nondecrease at x=" + str(x_interior), eps_x < 1)

# Positive mandatory demand remains after all bill holdings by funds vanish.
x, q, *_ = quarter_curvature(m, wealth, k, scale, F(1, 16), F(100))
check("mandatory floor approached from above", q > m and x > 0)
check("terminal fund bill weight is zero", max(F(0), 1 - F(100)) == 0)

# Noncollateral cost can reduce the zero-price activity limit below wealth.
h = F(1, 2)
x_zero = min((wealth - m) / k, (scale / h) ** 4)
q_zero = m + k * x_zero
check("noncollateral cost changes upper positive-spread limit", q_zero == F(1, 8))
check("unused wealth at zero-cost activity optimum", q_zero < wealth)

print(json.dumps({
    "status": "PASS",
    "number_of_checks": len(checks),
    "checks": checks,
    "scope": "Exact rational diagnostics plus two floating-point log-form checks; analytical proofs establish theorem scope.",
}, indent=2))
