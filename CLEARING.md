<a name="which-spreads-clear-the-bill-market"></a>

# Treasury bill demand and the clearing spread

In each of the three model economies, the spread rises when investors
can post money market fund units as collateral. The first two economies
have several possible clearing spreads. **Every one exceeds its own
control.** Keep the eligible investor’s quantity at its original level
and the spread falls in all three.

Holding the number of units fixed isolates the saving from replacing
one bill with a fund unit that requires only a fraction of a bill.
The investor’s response to cheaper collateral can outweigh that saving.

<a name="three-ways-to-clear-the-market"></a>

## Clearing spreads

The control excludes fund units from eligible collateral. The
fixed-quantity comparison lets the investor switch into the fund
without changing the size of the position. In all three examples
the fund charges 1/16 and exits at a spread of 1 in model units.

In [Figure 1](figures/equilibrium_comparison.pdf) the two economies
differ in how investors who cannot use fund units respond to the
spread.

- **Capped demand.** The control clears at 0.39458058. With
  eligibility, the market can clear at 0.52950685, 0.75 or
  0.86111111. Even the lowest spread rises by 0.13492628.
  Holding quantity fixed brings the spread down to 0.25.
- **Responsive demand.** The control clears at 0.5. Eligibility
  gives three possible spreads, 0.66730521, 0.75 and 0.84824236.
  The smallest increase is 0.16730521. Fixing the investor’s
  quantity instead gives 0.47177979.

[Figure 2](figures/unique_reversal.pdf) isolates the case with
**one equilibrium**. The spread rises from 0.5 to 0.50367170,
an increase of just 0.00367170. At fixed quantity it falls to
0.32169906.

The increases use unrounded values. These comparisons leave
equilibrium selection and welfare open.

<a name="reconstruct-one-point-on-the-chart"></a>

## From the cost of collateral to bill demand

At spread $d$ before exit, one fund unit holds $t=1-d$ bills. It
costs $p=f+dt$ to obtain a unit of collateral through the fund, or
$d$ to hold a bill directly. The difference $p-d=f-d^2$ determines
adoption. The fund is cheaper above $d=\sqrt f$. At equality the
investor can divide the position between both forms.

Let $S$ denote bill supply. Investors who can only hold bills demand
$I(d)=\min(H,B/d)$. The investor who can switch wants
$Q(p)=\min(W,(K/p)^{n/q})$ units at cost $p$. Other fund holdings
contribute $t/4$ bills. Total demand before exit is

$$
\begin{aligned}
D_0(d)&=t/4+I(d)+Q(d),\\
D_+(d)&=t/4+I(d)+tQ(p).
\end{aligned}
$$

Use $D_0$ for direct holdings and $D_+$ for full adoption. At the
tie, all demand levels between them are feasible. The market clears
when supply equals a feasible level of demand.

| Input | Fig. 1 | Fig. 2 |
|---|---:|---:|
| Supply $S$ | 9/16 | 13/8 |
| Cap $W$ | 2 | 3 |
| Scale $K$ | 1/4 | 1/2 |
| Exponent $n/q$ | 4 | 3/2 |

The remaining inputs are the ineligible investors’ budget $B$
and cap $H$. In Figure 1(a) both are 1/4. In Figure 1(b) the
budget is 3/16 and the cap is 1/2. Figure 2 uses a budget of
1/4 and a cap of 1.

### One bill at the control spread

In Figure 2 the control clears at $d=1/2$. Other fund
holdings and ineligible investors account for $1/8+1/2=5/8$ bills.
The eligible investor holds one bill directly. Together these
positions exhaust the $13/8$ supply.

At the same spread the fund costs $1/16+1/4=5/16$ per unit.
The quantity rule gives

$$
Q(5/16)=(8/5)^{3/2}\approx2.02386.
$$

Half a bill backs each unit, so the fund needs about **1.01193
bills** for this investor. The additional 0.01193 is excess demand
at the old spread. It is distinct from the **0.00367 rise in spread**
needed to clear the market. If the investor instead replaces one
bill with just one fund unit, the fund needs only half a bill.

<a name="what-the-fixed-quantity-comparison-holds-constant"></a>

## Fixed quantity and partial adoption

At the control spread $d_0$, the investor holds the residual supply

$$
Q_0=S-(1-d_0)/4-I(d_0).
$$

Hold this quantity fixed under both rules and leave the adoption
decision, other demand and supply unchanged. The control still clears
at $d_0$. With full adoption the last term of demand becomes $tQ_0$.

The first diamond on the [spread chart](docs/spreads.svg) illustrates
a case that a search for a smooth crossing would miss. At the tie
$d=1/4$, other demand is $7/16$ and supply is $9/16$. The investor
must therefore use exactly $1/8$ of a bill. The original position
is about 0.161145 units. Holding all of it directly uses too many
bills. Moving it all into the fund uses too few.

If $m$ is the fraction of the position in the fund, clearing requires

$$
Q_0(1-m/4)=1/8.
$$

A mixture with about **89.720716%** of the position in the fund
clears the market. At this spread every mixture is optimal for the
investor. Together they trace a vertical segment on a graph of
demand against spread.

To bound rounding error in $d_0$, the program computes the
residual quantity at both ends of its enclosing interval. The
quantity rises weakly with $d_0$. The fixed-quantity clearing spread
also rises weakly with quantity, since demand increases with quantity
and falls with spread. Solving at the two endpoints encloses the result.

## Where the unique example changes direction

Keep the last economy’s wealth caps, supply and other parameters
fixed. Let $1/16\le f<1/4$. At $d=1/2$ the investor prefers the
fund and the wealth cap does not bind. Replacing the original bill
raises demand precisely when

$$
\frac12\left(\frac{1/2}{f+1/4}\right)^{3/2}>1.
$$

Equivalently, $(1+4f)^3<2$. The two regimes clear at the same
spread when

$$
f=\frac{\sqrt[3]{2}-1}{4}\approx0.06498026.
$$

To see why this comparison at a single spread determines the
direction of the change, consider the whole demand curve. Before
adoption, control demand decreases up to the tie. At the tie,
mixtures fill the downward jump. After adoption, the uncapped
part of the investor’s bill demand is proportional to $tp^{-3/2}$.
Its derivative with respect to $d$ has the sign of

$$
-\big[2(t-1/8)^2+f-1/32\big],
$$

which is negative throughout this fee interval. The capped part
also falls. Demand at exit is below supply, so the clearing spread
is unique. Positive excess demand at $1/2$ puts it above $1/2$.
Negative excess demand puts it below.

The argument covers the stated interval for this economy. The
program checks two fees on opposite sides of the threshold. Their
square roots are rational, so it can represent the adoption ties
exactly.

| Fund fee | Eligible spread |
|---:|---:|
| 0.06497401 | 0.50000916 |
| 0.06502500 | 0.49993446 |

[Figure 2(b)](figures/unique_reversal.pdf) shows sufficient fee
bounds as elasticity varies, subject to the article’s wealth and
supply conditions. The calculation here fixes elasticity at 3/2
and asks exactly where the sign changes in this one economy.

<a name="why-the-root-count-covers-the-whole-schedule"></a>

## Counting all clearing spreads

A drawing grid can skip a crossing or a mixture at indifference.
The [certificate](code/certify_clearing.py) instead counts solutions
between known breakpoints using rational arithmetic.

### Endpoints and changes in demand

Control demand decreases up to the adoption tie and exceeds supply
there. Beyond exit both tails are nonincreasing and already below
supply. The program checks these bounds, tests the adoption segment,
then splits the remaining interval at the ineligible wealth cap and
the reference spreads $1/2$ and $3/4$. It checks each interior split
point exactly once.

### The wealth cap and the uncapped quantity

On each smooth piece put $R=d(S-t/4-I(d))$. A negative residual
already means excess demand. For $R\ge0$, write $(w,p)=(1,d)$
under control and $(w,p)=(t,f+dt)$ after adoption. The investor
contributes $w\min(W,(K/p)^{n/q})$ bills. To meet the residual,
both the cap and the uncapped quantity must suffice, and at least
one must match it exactly.

After clearing positive denominators, this requires two nonnegative
expressions with at least one zero.

$$
\begin{aligned}
C&=dwW-R,\\
E&=(dw)^qK^n-R^qp^n.
\end{aligned}
$$

Checking the sign of $R$ first prevents spurious roots from squaring
a negative residual in the unique case. With fixed quantity, use
$C$ alone and replace $W$ by $Q_0$.

### Exact counts on open intervals

For an open interval $(a,b)$, substitute $d=(a+bz)/(1+z)$ and
clear positive denominators. Positive $z$ now covers the interval
exactly. By Descartes’ rule of signs, no sign change in the nonzero
coefficients excludes a positive root. One change gives exactly one.

The program accepts a root only when the other constraint and
residual allow it. It subdivides intervals that remain undecided. Every nonpoint root
bracket must have opposite endpoint signs and width at most
$10^{-14}$. If an interval remains unresolved, the program stops.
It also stops when the outer checks fail. For instance, a supply that
makes the control clear exactly at the adoption tie would need a
separate endpoint argument.

## Reproduce the intervals

Run `python3 code/reproduce.py --clearing` from the repository root
with Python 3.12. The [reproduction guide](REPRODUCE.md) identifies
the output files. In `work/reproduction/clearing.stdout.txt` each
pair of rational endpoints encloses one value. Equal endpoints
identify an exact solution.

The [tests](tests/test_clearing.py) evaluate demand independently
with 50-digit decimal arithmetic and check all 5,804 rows of the
[figure tables](figures/README.md). None of the plotted coordinates
enters the root count.

Codex wrote this supplemental argument, check and tests from Mateo
Bodon’s public 1.0.0 reproduction materials for *When Collateral
Eligibility Increases Treasury Scarcity*. The fixed-quantity and
fee comparisons extend the checks of the three schedules.
