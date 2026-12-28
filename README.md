# When Collateral Eligibility Increases Treasury Scarcity

**A fund can use fewer Treasury bills per unit and still need more
bills in total.** In these examples from Mateo Bodon’s model, an
investor can choose between holding bills directly and using eligible
fund units as collateral. At the original spread, the fund costs
less. The investor buys enough extra units to outweigh the saving
on each one.

The horizontal axis shows the spread at which bill demand equals supply.
Spreads use model units, with fund exit at 1. The fund fee is 1/16. The
vertical offsets simply separate the markers.

![Across three model schedules, all seven eligible clearing spreads exceed their respective controls. Holding quantity fixed puts all three spreads below control.](docs/spreads.svg)

Read the last row first. Without eligibility the market clears at
**0.5** (square). With eligibility it clears at **0.50367170** (circle).
The difference is **0.00367170**. [Change the fund fee](https://mateobodon.com/work/collateral)
to see when the direction reverses.

At the old spread, each fund unit needs half a bill. The investor buys
just over two units, requiring about **1.01193 bills** in place of one.
Freeze the quantity at one unit and allow the same choice between the
fund and direct holdings. The spread falls to **0.32169906** (diamond).

The first two schedules each have three clearing spreads under
eligibility. All seven circles lie to the right of their controls. All
three diamonds lie to the left. These model calculations leave equilibrium
selection and welfare open. They use no observed market data.

## Reproduce the comparison

Run from the repository root with Python 3.12 and assertions enabled.
Both commands use only the standard library.

```sh
python3 code/reproduce.py --clearing
python3 code/preview.py
```

The first command checks the original arithmetic and isolates the
clearing spreads. Its tests also check all 5,804 rows of the supplied
CSV files. Omit `--clearing` for the original checks alone.

The second command rebuilds the chart and checks it byte for byte.
Open `work/reproduction/adoption.html` with `spreads.svg` beside
it to see why the first diamond requires **partial adoption**.
At a spread of 0.25, full adoption leaves bills unsold while zero
adoption creates excess demand.

## Check the reasoning

The [clearing argument and results](CLEARING.md) reconstruct the last
row. Its direction depends on the fee. In that schedule, raising the
fee from 1/16 to 0.065025 moves the eligible spread just below 0.5.
See the [threshold calculation](CLEARING.md#where-the-unique-example-changes-direction).

- [Original figures](figures/README.md) show demand, supply and the activity boundary.
- [Reproduction guide](REPRODUCE.md) explains the [manifest](SCIENTIFIC_MANIFEST.json),
  exact intervals, test logs and optional figure rebuild.

## Can an old success survive a failed rerun?

A previous run’s files can remain on disk. Check the exit status and
`work/reproduction/receipt.json`. The runner marks the receipt incomplete
before it checks inputs. The [rerun guide](REPRODUCE.md#checking-a-failed-rerun)
explains how the [tests](tests/test_receipt.py) catch stale results.

Codex added the clearing argument, [certificate](code/certify_clearing.py),
[tests](tests/test_clearing.py), fixed-quantity and fee comparisons,
reader previews, rerun checks and runner updates to the public 1.0.0
materials. The original arithmetic programs, tables and article figures
are unchanged.

## Cite and reuse

The software is a development build (`1.1.0-rc.2`). The article is held
separately.
See [citation and authorship](CITATION.cff) and the [scope](RIGHTS.md)
of the [MIT license](LICENSE).
