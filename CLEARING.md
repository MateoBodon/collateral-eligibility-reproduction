# Which spreads clear the bill market?

In the three public examples, **every eligible clearing spread exceeds the
control spread**. Hold the eligible investor's quantity fixed at its control
value and the spread falls in all three. The fixed-quantity exercise keeps
the adoption rule unchanged. It is a mechanical comparison of bill demand,
with no claim about causality, equilibrium selection or welfare.

| Public schedule | Control | All eligible spreads | Smallest increase | Eligible, quantity fixed |
|---|---:|---:|---:|---:|
| Capped ineligible | 0.39458058 | 0.52950685, 0.75, 0.86111111 | 0.13492628 | 0.25 |
| Responsive ineligible | 0.5 | 0.66730521, 0.75, 0.84824236 | 0.16730521 | 0.47177979 |
| Unique reversal | 0.5 | 0.50367170 | 0.00367170 | 0.32169906 |

Units are model spreads with exit at 1. Values are rounded to eight decimal
places. The [certificate](code/certify_clearing.py) outputs pairs of exact
rational endpoints, including identical endpoints for exact witnesses.
Run from the repository root with Python 3.12 and its standard library.

```sh
python3 code/reproduce.py --clearing
```

Open `work/reproduction/clearing.stdout.txt` for the intervals. The
[tests](tests/test_clearing.py) independently evaluate the demand formulas in
50-digit decimal arithmetic, check all 5,804 distributed CSV rows and exercise
failure cases. The CSVs supply cross-checks only. No grid enters the root count.

## What the fixed-quantity comparison holds constant

Write the spread as $d$, the fund bill weight as $t=1-d$ before exit and
ineligible demand as $I(d)$. At control clearing $d_0$, the eligible investor
holds $Q_0=S-t(d_0)/4-I(d_0)$ bills. Freeze this quantity in both regimes.
The investor can still switch from direct holdings to the fund, whose bills
per unit are $t$. All other schedules and supply stay fixed.

The control still clears at $d_0$. Under adoption, demand becomes
$t/4+I(d)+tQ_0$. In the capped example, at the tie $d=1/4$ the two pure
choices straddle supply. The investor is indifferent and can divide the
position. Placing about **89.720716%** of it in the fund clears the market.
A root finder that drops this vertical segment would miss the solution.

At the tie, the rest of the market demands $7/16$ bills and supply is
$9/16$. If $m$ is the share of the position in the fund, clearing requires
$Q_0(1-m/4)=1/8$. This gives the mixture weight above.

The exact control quantity lies between the two residual quantities obtained
from its enclosing interval. The fixed-quantity clearing spread is
nondecreasing in that quantity because demand rises with quantity and falls
with spread. The program encloses the result by solving at both endpoints.

## Where the unique example changes direction

Keep the third schedule, wealth limits and supply fixed. For fees
$1/16 \le f < 1/4$, the adopted branch is strictly decreasing. With
$p=f+dt$, the free part of fund bill demand is proportional to $tp^{-3/2}$.
Its derivative has the sign of $-[2(t-1/8)^2+f-1/32]$. The capped part also
falls. Control demand falls to the adoption tie at $\sqrt f$, where the
correspondence fills the downward jump. Demand at exit is below supply.

The unique spread therefore moves above $1/2$ exactly when excess demand
at $1/2$ is positive. The eligible investor is uncapped there. Substitution
gives $(1+4f)^3<2$. Equality gives **$f=(\sqrt[3]{2}-1)/4$**, about
0.06498026. This analytical argument covers the interval. The code
checks two nearby fees whose square roots are rational, so their adoption
ties can be represented exactly.

| Fee | Eligible spread | Direction from 0.5 |
|---:|---:|---|
| 0.06497401 | 0.50000916 | Higher |
| 0.06502500 | 0.49993446 | Lower |

This cutoff applies to the specified calibration and fee interval only.
The chart and the first table use the original fee $1/16$.

## Why the root count covers the whole schedule

1. The control decreases before the tie and exceeds supply there. Beyond exit
   both tails are nonincreasing and already below supply. The program checks
   those bounds, tests the full adoption segment, and splits at the ineligible
   wealth kink and known witnesses. Each interior split point is tested once.
2. On a smooth piece set $R=d(S-t/4-I(d))$. The eligible investor contributes
   $w\min(W,(K/p)^{n/q})$, with $(w,p)=(1,d)$ under control and $(t,f+dt)$
   after adoption. A negative residual means excess demand. For $R\ge0$,
   clearing requires both polynomials below to be nonnegative with at least one zero.

   $$
   C=dwW-R,\qquad E=(dw)^qK^n-R^qp^n.
   $$

   The sign guard on $R$ prevents false roots from squaring in the unique
   case. For a fixed quantity, use $C$ alone with $W$ replaced by $Q_0$.
3. On each open interval $(a,b)$ substitute $d=(a+bz)/(1+z)$ and clear
   positive denominators. Positive $z$ covers the interval exactly. By
   Descartes' rule, a coefficient sequence with no sign change excludes
   roots, while one change gives exactly one positive root. The program
   counts a root only when the other constraint and residual permit it.
   Otherwise it subdivides. A nonpoint bracket must have opposite
   endpoint signs and width at most $10^{-14}$. An unresolved interval
   stops the run.

This procedure is specific to the supplied cases. It requires strictly
positive control excess demand at the adoption tie and strictly negative
excess demand at exit on the branch being tested. Changing supply so
control clears exactly at the tie triggers a stop. It would require a
separate endpoint argument.

Codex wrote this independent check, tests and note using the public v1.0.0
reproduction materials for Mateo Bodon's *When Collateral Eligibility Increases
Treasury Scarcity*. The fixed-quantity and fee comparisons are additional
diagnostics. The check covers the displayed schedules only. It makes no
empirical claim or assessment of the separately held article's proofs.
