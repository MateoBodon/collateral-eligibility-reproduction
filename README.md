# Reproduction materials

When Collateral Eligibility Increases Treasury Scarcity

Mateo Bodon  
Yale University, New Haven, Connecticut, USA  
Corresponding author: mateo.bodon@yale.edu  
ORCID: 0009-0004-5012-835X

Cheaper collateral can expand financial activity and money market fund subscriptions enough to raise demand for the underlying Treasury bills. The paper establishes an all-equilibria reversal and a separate unique-equilibrium reversal, then identifies expenditure and activity conditions under which eligibility instead relieves scarcity.

This repository contains the calculation and figure code, generated model
values and reproduction instructions for the article. No empirical dataset,
credentials or proprietary software is needed. The proofs and full model
arguments are in the separately held article.

## Reproduce the calculations

Use Python 3.12. From the repository root, run:

```sh
python3 code/reproduce.py
```

The standard checks use only the Python standard library. The run checks the two multiple-equilibrium constructions, the
separate unique-equilibrium construction and the activity interpretation. It
verifies 38 exact comparisons and a polynomial identity, 14 unique-case checks,
and 26 activity diagnostics. These checks support the analytical proofs.

To regenerate all three figures and verify their coordinates, create the pinned
Python environment described in [REPRODUCE.md](REPRODUCE.md). Standard and figure
runs write new outputs under `work/reproduction/` and preserve the supplied files.

## Find the results

`code/` contains the calculations and figure programs. `figures/` contains the
vector figures and their coordinates; its [guide](figures/README.md) explains
units, parameters and interpretation. The programs use explicit
analytical functions and exact arithmetic; they do not search for equilibrium
roots or estimate effects from data.

[REPRODUCE.md](REPRODUCE.md) maps the programs to results and gives the complete
commands. `SCIENTIFIC_MANIFEST.json` records the size and SHA-256 identity of
every distributed file except itself. The runner verifies it before and after
execution.

## Citation and reuse

[CITATION.cff](CITATION.cff) identifies the article and author. Cite the article
title and the version of the reproduction materials used. The original code
and accompanying documentation use the [MIT License](LICENSE); see
[RIGHTS.md](RIGHTS.md) for its scope.
