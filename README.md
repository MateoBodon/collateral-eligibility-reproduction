# When Collateral Eligibility Increases Treasury Scarcity

A money market fund can use fewer Treasury bills per unit of collateral
and still need more bills in total. Once investors can post fund units
as collateral, the lower cost can induce them to buy enough extra units
to outweigh the saving on each one.

In one of Mateo Bodon’s model economies, an investor initially holds
one bill. At the original spread, a unit of collateral costs **1/2**
through a direct holding and **5/16** through the fund. The investor
buys just over two fund units. Each needs half a bill, so together
they require **1.01193 bills**. With supply fixed, the old spread
leaves buyers short.

<a name="check-the-reasoning"></a>

## Bill demand and the scarcity spread

A higher clearing spread signals greater scarcity. In this example
the spread must rise from **0.5 to 0.50367** to bring demand back
in line with supply. Let the investor switch into the fund but
keep the position at one unit, and the spread falls to **0.32170**.
The last row shows both outcomes.

![In three model economies every spread with eligibility is higher than its control. Holding the investor’s quantity fixed puts each spread below its control.](docs/spreads.svg)

Each circle marks a possible clearing spread with eligibility. In the
first two economies, demand crosses supply three times. Even the lowest
of those spreads exceeds the spread without eligibility (square).
The diamonds show the reversal when quantity stays fixed. Only
horizontal position measures spread. The fund exits at 1 in model units.

The [clearing argument](CLEARING.md) accounts for every crossing.
It leaves open which equilibrium investors reach and whether they
benefit. The [original figures](figures/README.md) show the demand
curves and the role of fixed collateral obligations.

## The fee that reverses the result

All three examples use a fund fee of 1/16, or 0.0625. In the last
economy the increase in scarcity disappears at a fee near **0.06498**.
A fee of 0.065025 puts the clearing spread just below 0.5.

[Change the fund fee](https://mateobodon.com/work/collateral) or
[derive the threshold](CLEARING.md#where-the-unique-example-changes-direction)
for this economy.

## Reproduce the comparison

Run both commands from the repository root with Python 3.12 and
assertions enabled. They use only the standard library.

```sh
python3 code/reproduce.py \
  --clearing
python3 code/preview.py
```

The first command checks the original arithmetic and brackets the
clearing spreads. The second rebuilds the chart. In `work/reproduction/`,
open `adoption.html` with `spreads.svg` beside it to examine the first
diamond. At a spread of 0.25, only a mix of fund units and direct
holdings clears that market.

<a name="can-an-old-success-survive-a-failed-rerun"></a>

A failed rerun can leave earlier outputs on disk. The
[reproduction guide](REPRODUCE.md) explains the
[input manifest](SCIENTIFIC_MANIFEST.json), the intervals and
[how to check the latest run](REPRODUCE.md#checking-a-failed-rerun).

## Cite and reuse

Cite Mateo Bodon’s article and the [software](CITATION.cff) separately.
This development build (`1.1.0-rc.2`) preserves the original arithmetic
programs, tables and article figures. Codex added the
[clearing certificate](code/certify_clearing.py), its [tests](tests/test_clearing.py),
the fixed-quantity and fee comparisons, reader previews,
[rerun checks](tests/test_receipt.py), runner updates and guide revisions
to the public 1.0.0 materials.

The [MIT license](LICENSE) applies to the [code and documentation](RIGHTS.md).
The article is held separately.
