# Reproduction instructions

When Collateral Eligibility Increases Treasury Scarcity

Run every command below from the repository root with Python 3.12. The model
parameters are specified in the programs and the figure guide. No external
dataset is downloaded. Do not use Python's `-O` option: the checks intentionally
use assertions.

## Standard checks

```sh
python3 code/reproduce.py
```

The runner verifies the manifest, executes the three arithmetic programs through
`verify_reproduction.py`, and rechecks that the supplied files are unchanged.
It writes a receipt and program outputs under `work/reproduction/`. A failure
stops the run and identifies the output to inspect.

| Article result | Program in `code/` | Checks |
|---|---|---|
| Two multiple-equilibrium constructions | `verify_multiple.py` | 38 exact comparisons and one polynomial identity |
| Separate unique-equilibrium construction | `verify_unique.py` | 14 scalar and polynomial checks |
| Endogenous activity and expenditure conditions | `verify_activity.py` | 26 diagnostics, including two floating-point logarithm checks |

Each program can also be run directly with `python3 code/PROGRAM.py`, replacing
`PROGRAM.py` with the chosen filename. The analytical proofs establish existence,
equilibrium ordering and global conditions; these programs check their supporting
arithmetic and algebra.

## Optional check of the complete clearing sets

```sh
python3 code/reproduce.py --clearing
```

This adds the independent [clearing check](CLEARING.md) to the standard run
using only Python's standard library. The runner writes rational intervals to
`work/reproduction/clearing.stdout.txt`, test output to
`work/reproduction/clearing_tests.stderr.txt` and the status of both steps to
`work/reproduction/receipt.json`. The independent check covers the three public
schedules, a fixed-quantity comparison and two nearby fees in the third case.

## Rebuild the README chart and explore the adoption tie

```sh
python3 code/preview.py
```

The [preview program](code/preview.py) recomputes the clearing intervals,
plots their midpoints and compares the rebuilt SVG byte for byte with
[the supplied chart](docs/spreads.svg). Vertical offsets separate nearby
markers. Only horizontal position measures spread. The program checks
demand against supply for three adoption choices at the capped tie using
both quantity bounds. Open `work/reproduction/adoption.html` in a
browser to compare them. Keep `spreads.svg` beside it.

The preview uses only the standard library and works offline. It writes
under `work/reproduction/` and leaves the original figures untouched.

## Regenerate the original figures

Create an isolated environment and install the pinned dependencies:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python code/reproduce.py --plot-python .venv/bin/python
```

Installation may require network access; reproduction does not. The final
command also runs the standard checks. It regenerates three vector PDFs and
PNG previews in `work/reproduction/figure_rebuild/figures/`, and compares all
three CSV coordinate files byte for byte with the supplied values.

`code/figures.py` draws all three figures from explicit analytical functions:

| Figure | Output | Coordinates or construction |
|---|---|---|
| 1: Multiple-equilibrium comparisons | `equilibrium_comparison.pdf` | `equilibrium_curves.csv`; exact adoption-tie segments are drawn separately |
| 2: Unique reversal and sufficient fee bounds | `unique_reversal.pdf` | `unique_reversal_curves.csv`, `unique_fee_bounds.csv` |
| 3: Activity and expenditure boundary | `activity_boundary.pdf` | Line `rho = 1 - m/W` on 401 equally spaced shares in `[0,1]` |

Read [figures/README.md](figures/README.md) for the model parameters, units and
interpretation of the curves. Figure generation uses neither root search nor
empirical estimation. Image bytes may depend on the plotting environment; the
runner compares the underlying coordinates exactly.
