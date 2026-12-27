"""Codex-authored independent checks of the clearing certificate and public curves."""
import csv
from collections import Counter
from dataclasses import replace
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
import certify_clearing as cc


def rows(filename):
    with (ROOT / "figures" / filename).open(newline="") as source:
        yield from csv.DictReader(source)


def schedule(label, d, fee=D(".0625")):
    # This second implementation uses neither the certificate constants
    # nor its denominator clearing, cap branching or sign tests.
    t = max(1 - d, D(0))
    p = fee + d * t
    if label == "unique":
        base = t / 4 + min(1, D(".25") / d)
        direct = base + min(3, ((D(".5") / d)**3).sqrt())
        fund = base + t * min(3, ((D(".5") / p)**3).sqrt())
        return direct, fund, D("1.625")
    budget, cap = {"capped": (D(".25"), D(".25")),
                   "responsive": (D(".1875"), D(".5"))}[label]
    base = t / 4 + min(cap, budget / d)
    direct = base + min(2, (D(".25") / d)**4)
    fund = base + t * min(2, (D(".25") / p)**4)
    return direct, fund, D(".5625")


def grid_errors():
    """Evaluate schedules directly in decimal, independently of the polynomials."""
    with localcontext() as context:
        context.prec = 50
        labels = {"Capped ineligible": "capped", "Responsive ineligible": "responsive"}
        for row in rows("equilibrium_curves.csv"):
            d = D(row["spread"])
            direct, fund, supply = schedule(labels[row["case"]], d)
            # The file includes the adopted formula even when inadmissible.
            if D(row["supply"]) != supply or row["adopted_formula_valid"] != str(d > D(".25")):
                raise ValueError("Unexpected supply or adoption mask")
            yield row["case"], max(abs(D(row["control_demand"]) - direct),
                                   abs(D(row["adopted_formula"]) - fund))

        for row in rows("unique_reversal_curves.csv"):
            direct, fund, supply = schedule("unique", D(row["spread"]))
            if D(row["supply"]) != supply:
                raise ValueError("Unexpected supply")
            yield "unique", max(abs(D(row["control_demand"]) - direct),
                                abs(D(row["eligible_demand"]) - fund))

        for row in rows("unique_fee_bounds.csv"):
            elasticity = D(row["elasticity"])
            lower = (elasticity - 1)**2 / (4 * (2 * elasticity - 1))
            upper = (D(2)**(1 - 1 / elasticity) - 1) / 4
            yield "fees", max(abs(D(row["lower_fee_bound"]) - lower),
                              abs(D(row["upper_fee_bound"]) - upper))


class ClearingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = cc.certify()

    def test_every_supplied_row(self):
        errors = list(grid_errors())
        self.assertEqual(Counter(k for k, _ in errors),
                         {"Capped ineligible": 2201, "Responsive ineligible": 2201,
                          "unique": 701, "fees": 701})
        self.assertLess(max(error for _, error in errors), D("2e-14"))

    def test_root_counts_and_order(self):
        for label, expected in [("capped", 3), ("responsive", 3), ("unique", 1)]:
            data = self.results[label]
            self.assertEqual(len(data["eligible"]), expected)
            last = data["fixed_at_control"]["spread"]
            self.assertTrue(0 <= last[1] - last[0] <= F(1, 10**14))
            for pair in [data["control"], *data["eligible"]]:
                self.assertLess(last[1], pair[0])
                self.assertTrue(0 <= pair[1] - pair[0] <= F(1, 10**14))
                last = pair
            if expected == 3:
                self.assertEqual(data["eligible"][1], (F(3, 4),) * 2)
                self.assertGreater(data["eligible"][0][0], F(1, 2))
            if label != "capped":
                self.assertEqual(data["control"], (F(1, 2),) * 2)

    def test_direct_excess_at_certified_brackets(self):
        def decimal(x):
            return D(x.numerator) / x.denominator

        def check(label, pair, adopted, fee=F(1, 16)):
            excess = []
            for endpoint in pair:
                direct, fund, supply = schedule(label, decimal(endpoint), decimal(fee))
                excess.append((fund if adopted else direct) - supply)
            if pair[0] == pair[1]:
                self.assertEqual(excess, [0, 0])
            else:
                self.assertLess(excess[0] * excess[1], 0)

        with localcontext() as context:
            context.prec = 50
            for name in ("capped", "responsive", "unique"):
                check(name, self.results[name]["control"], False)
                for bracket in self.results[name]["eligible"]:
                    check(name, bracket, True)
            for fee, bracket in self.results["unique_fee_perturbation"].items():
                check("unique", bracket, True, F(fee))

    def test_explicit_polynomials(self):
        # Independently cleared denominators on the indicated branches.
        a, b, c = (self.results[label] for label in ("capped", "responsive", "unique"))
        cases = [
            (a["control"], lambda d: 64*d**5 + 16*d**4 - 1),
            (a["eligible"][-1], lambda d: 36*d - 31),
            (b["eligible"][-1], lambda d: 12*d**2 - 9*d - 1),
            (b["fixed_at_control"]["spread"], lambda d: 5*d**2 + 4*d - 3),
            (c["fixed_at_control"]["spread"], lambda d: 10*d**2 + 3*d - 2),
        ]
        for (lo, hi), polynomial in cases:
            self.assertLessEqual(polynomial(lo), 0)
            self.assertGreaterEqual(polynomial(hi), 0)

    def test_adoption_tie_is_essential(self):
        fixed = self.results["capped"]["fixed_at_control"]
        self.assertEqual(fixed["spread"], (F(1, 4),) * 2)
        for q, share in zip(fixed["quantity"], fixed["fraction_adopting"]):
            other = F(3, 16) + F(1, 4)
            self.assertLess(other + F(3, 4) * q, F(9, 16))
            self.assertGreater(other + q, F(9, 16))
            self.assertEqual(other + (1 - share / 4) * q, F(9, 16))

    def test_fee_flip(self):
        fees = self.results["unique_fee_perturbation"]
        self.assertLess(fees["2601/40000"][1], F(1, 2))
        self.assertGreater(fees["6497401/100000000"][0], F(1, 2))

    def test_uncertified_domain_stops(self):
        for supply in (F(0), F(17, 4)):
            with self.assertRaisesRegex(ValueError, "Outer exclusion"):
                cc.isolate(replace(cc.CASES["unique"], supply=supply), True)
        with self.assertRaisesRegex(ValueError, "Infeasible"):
            cc.isolate(cc.CASES["capped"], True, fixed=F(3))

    def test_squaring_requires_positive_residual(self):
        # With an oversized background position, squaring would give a false deficit.
        e = replace(cc.CASES["unique"], supply=F(1, 100), i_cap=F(2), i_budget=F(1))
        d = F(3, 4)
        r, _, free = cc.terms(e, d, F(1), False, False, cc.TIE, None)
        self.assertLess(r, 0)
        self.assertLess(free, 0)
        self.assertEqual(cc.excess_sign(e, d, False), 1)


if __name__ == "__main__":
    unittest.main()
