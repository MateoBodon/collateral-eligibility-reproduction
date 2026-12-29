<a name="reproduction-instructions"></a>

# Reproducing the Treasury bill comparison

To verify the direction of the spread change, check **every** spread
that clears the market. The original calculations give exact examples.
The additional clearing calculation determines whether another
solution could reverse the comparison.

Run the commands from the repository root with Python 3.12. Leave
assertions enabled by omitting `-O` and unsetting `PYTHONOPTIMIZE`.
Use one run per checkout at a time. All calculations work offline.
Only the original figure rebuild needs extra packages.

<a name="optional-check-of-the-complete-clearing-sets"></a>

## Find every clearing spread

```sh
python3 code/reproduce.py \
  --clearing
```

The command runs the original arithmetic, the
[clearing calculation](code/certify_clearing.py) and its
[tests](tests/test_clearing.py). Open
`work/reproduction/clearing.stdout.txt` for the results.
The file contains JSON. Each pair of fractions bounds one value,
with identical endpoints for an exact solution.

Start with `unique`. Its `control` interval has both endpoints
at 1/2. The only interval in `eligible` lies just above 1/2,
near 0.50367. The `spread` under `fixed_at_control` lies below
1/2, near 0.32170. Those are the square, circle and diamond in
the last row of the [chart](docs/spreads.svg).

In `capped` and `responsive`, each `eligible` list contains three
intervals. Compare the **lowest** eligible spread with the control.
The bounds on `least_increase` give the smallest rise that any
choice among the three can produce. The
[clearing argument](CLEARING.md) explains how the calculation
excludes additional solutions between plotted points.

The separate `unique_fee_perturbation` entries give the two nearby
fees as fractions. They test opposite sides of the
[fee threshold](CLEARING.md#where-the-unique-example-changes-direction).
Read `work/reproduction/clearing_tests.stderr.txt` for the test
report, including the independent checks of the supplied CSV rows.
The test runner writes to this stream even on success.

<a name="rebuild-the-readme-chart-and-explore-the-adoption-tie"></a>

## Compare adoption choices offline

```sh
python3 code/preview.py
```

Open `work/reproduction/adoption.html` in a browser with
`spreads.svg` beside it. In the first economy, fix the investor’s
position at its original quantity. At spread 0.25 the investor is
indifferent between bills and fund units. Compare no adoption, full
adoption and the mixture. Only the mixture uses exactly the supply
of 9/16 bills.

The [preview program](code/preview.py) checks all three choices at
both endpoints of the quantity interval. It plots the midpoints of
the clearing intervals and compares the rebuilt SVG with the
supplied chart byte for byte. Vertical spacing separates markers.
Only horizontal position measures the spread. The preview leaves
the main run’s receipt unchanged.

## Standard checks

To run just the article’s arithmetic and algebra, omit `--clearing`.

```sh
python3 code/reproduce.py
```

[The arithmetic runner](code/verify_reproduction.py) saves
`summary.json` and three detailed reports in `work/reproduction/`.

- [`verify_multiple.py`](code/verify_multiple.py) checks the two
  constructions with three eligible spreads, including the polynomial
  identity at unit elasticity. The report is `multiple.json`.
- [`verify_unique.py`](code/verify_unique.py) checks the scalar and
  polynomial identities for the example with a single eligible
  spread. The report is `unique.json`.
- [`verify_activity.py`](code/verify_activity.py) checks expenditure,
  the effect of a fixed obligation and the wealth cap. Two logarithm
  comparisons use floating-point arithmetic. The report is `activity.json`.

To inspect one calculation directly, run its program, for example
`python3 code/verify_unique.py`. That prints the calculation to
the terminal. The runner collects the reports on disk. These
programs check arithmetic used in the article’s proofs.

## Regenerate the original figures

Create an isolated environment with the [pinned packages](requirements.txt).
Installation may need network access.

```sh
python3 -m venv .venv
py=.venv/bin/python
"$py" -m pip install \
  -r requirements.txt
"$py" code/reproduce.py \
  --plot-python "$py"
```

The last command runs the standard checks and
[draws the analytical functions](code/figures.py) in
`work/reproduction/figure_rebuild/figures/`.
Add `--clearing` to include the interval checks in the same run.

### Figure 1. Multiple equilibria

In [the enlarged panels](figures/equilibrium_comparison.pdf),
follow each curve through the dotted supply line three times.
The dot at 3/4 marks one exact solution in each economy. The
[table](figures/equilibrium_curves.csv) evaluates the adopted
formula even where the investor prefers direct holdings. Use it
only where `adopted_formula_valid` is true. The program
draws the segment of possible mixtures at the adoption tie separately.

### Figure 2. A unique equilibrium

The left panel of [the unique example](figures/unique_reversal.pdf)
plots [bill demand](figures/unique_reversal_curves.csv) less supply.
The dot marks the control. The eligible curve crosses zero just
to its right. The right panel gives [sufficient fee bounds](figures/unique_fee_bounds.csv)
for different elasticities under the article’s wealth and supply
assumptions. Its dot marks elasticity 3/2 and fee 1/16.

### Figure 3. Fixed obligations

The [activity boundary](figures/activity_boundary.pdf) separates
two expenditure responses. If fixed obligations absorb a fraction
$m/W$ of capacity, the line is $\rho=1-m/W$. At or above it,
expenditure is nondecreasing in cost. This rules out an increase
in scarcity when both regimes clear and the control spread is
unique. Below it, the condition alone leaves the direction open.

The program draws the line at 401 evenly spaced shares from zero
to one. The endpoint at one represents the limiting case of fully
fixed obligations. Curvature must remain positive.

The runner compares all three CSVs and the generated
[figure guide](figures/README.md) byte for byte. It checks the
names and headers of the three PDFs and PNG previews and records
their six hashes. Image bytes can vary with the plotting environment.

## Checking a failed rerun

Check the command’s exit status before using the files. On success,
`work/reproduction/receipt.json` has `status` set to `passed` and
`all_requested_checks_passed` set to `true`. Check `clearing_requested`
and `plot_requested` before relying on those outputs. If a program
fails, inspect its `.stderr.txt` log in the same directory.

After parsing a valid command, the runner marks the receipt
incomplete before it reads the [manifest](SCIENTIFIC_MANIFEST.json).
It compares the list of names with a fixed digest and verifies file
sizes and SHA-256 hashes. Programs run in a fresh copy. Before moving
outputs into place, the runner rechecks the supplied files and the
manifest. A failed run can leave a mixture of old and new files.

These checks assume a trusted interpreter, runner and dependencies.
They detect inconsistent inputs but cannot authenticate a replacement
of both the runner and its inputs.

```sh
python3 tests/test_receipt.py -v
```

The [receipt tests](tests/test_receipt.py) start with a previous
success in a temporary copy. They require a nonzero exit and an
incomplete receipt after an input change, an empty manifest, a
duplicate name, a wrong version, disabled assertions or a failed
program. They also check that a successful exit without fresh
figures cannot pass by leaving old files in place.
