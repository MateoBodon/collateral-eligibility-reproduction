# Reading and reproducing the figures

The figures draw explicit analytic functions from the article. They contain no
empirical estimates, fitted parameters, or numerical equilibrium-root search.

1. `equilibrium_comparison.pdf`: full schedules for the two distinct multiple-
   equilibrium constructions, followed by larger views near supply. Shading in
   the full panels excludes eligible equilibria; dots mark the exact equilibrium
   at spread 3/4. The vertical adoption segment contains all optimal mixtures at
   the tie. Supply is 9/16 in both economies.
2. `unique_reversal.pdf`: the exact third construction near its control spread,
   plus the sufficient lower and upper fee bounds in the unique-reversal theorem.
   Markers denote the exact control and (elasticity, normalized fee) = (3/2, 1/16).
   No numerical eligible root is marked. The fee panel requires the theorem's
   wealth slack and supply choice; it is not the exact boundary for all reversals
   and does not imply a fixed-fee near-unit limit.
3. `activity_boundary.pdf`: the exact expenditure classification for marginal
   activity value V'(x)=K x^(-rho), with rho>0. The condition rules out a scarcity
   increase where both regimes clear and the control spread is unique. Below the
   line, reversal is a separate question. The right endpoint is the limiting
   pure-fixed case m=W; rho=0 is outside the domain.

Spreads in the demand figures use b=1 and exit spread L=1. Bill quantities,
wealth, and supply use the same model market-value unit. Activity shares and
curvature are dimensionless. Line styles, shading patterns, and captions make
the comparisons understandable without relying only on color.

The CSV files record line-drawing coordinates:

- `equilibrium_curves.csv` identifies the economy in `case`, and records `spread`,
  `control_demand`, and `supply`. `adopted_formula` is the post-adoption formula
  D+ only where `adopted_formula_valid` is true. The adoption-tie segment is
  constructed separately; this column is not the full equilibrium correspondence.
- `unique_reversal_curves.csv` records `spread`, `control_demand`,
  `eligible_demand`, and the third economy's `supply`; Figure 2(a) subtracts that
  supply to display excess bill demand.
- `unique_fee_bounds.csv` records `elasticity`, `lower_fee_bound`, and
  `upper_fee_bound`. Fees are normalized as beta=bf=f/L. These are the theorem's
  sufficient bounds, conditional on its wealth slack and supply choice.

The root [reproduction guide](../REPRODUCE.md) explains figure regeneration
and comparison with the supplied coordinates.
