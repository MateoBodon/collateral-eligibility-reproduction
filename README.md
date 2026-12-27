# When Collateral Eligibility Increases Treasury Scarcity

**A fund can use fewer Treasury bills per unit while buying more bills
in total.** If eligibility makes collateral cheaper, investors may buy
enough additional fund units to outweigh the saving on each one. A higher
scarcity spread then clears the bill market.

![Across three model schedules, all seven eligible clearing spreads exceed their respective controls. Holding quantity fixed puts all three spreads below control.](docs/spreads.svg)

Read each row from left to right. The square marks clearing without
eligibility. Circles mark **every** clearing spread with eligibility.
There are three in each of the first two examples and one in the third.
All seven lie to the right of their controls. Even the smallest increase,
**0.00367170** in the third row, survives a check over the whole schedule.

The diamonds ask a different question. What happens if the investor can
switch into the fund but must keep the original position size? With the
adoption rule unchanged, each spread falls below control. This mechanical
comparison illustrates the role of quantity. The model examples neither
select an equilibrium nor measure real-world effects or welfare.

## Reproduce the comparison

Run from the repository root with Python 3.12 and assertions enabled.
Both commands use only the standard library.

```sh
python3 code/reproduce.py --clearing
python3 code/preview.py
```

The first command runs the original arithmetic checks, isolates the
clearing spreads and runs eight tests, including a separate evaluation of
all 5,804 CSV rows. Omit `--clearing` for the original checks alone.
The second verifies the chart byte for byte and writes
`work/reproduction/adoption.html`. Open it locally to see why the first
diamond requires **partial adoption**. At spread 0.25, full adoption
leaves bills unsold while zero adoption creates excess demand.

## Check the reasoning

OpenAI Codex wrote the [clearing argument and results](CLEARING.md),
[certificate](code/certify_clearing.py), [tests](tests/test_clearing.py),
reader previews and integration edits from the public 1.0.0 schedules.
The argument also shows how a small fee change can reverse the third
comparison. The original arithmetic programs, tables and article figures
are unchanged.

- [Original figures](figures/README.md) show demand, supply and the activity boundary.
- [Reproduction guide](REPRODUCE.md) explains the [manifest](SCIENTIFIC_MANIFEST.json),
  exact intervals, test logs and optional figure rebuild.

## Cite and reuse

Version `1.1.0-rc.1` identifies this development copy of the software.
It does not identify an article version or indicate a hosted release.
The article is held separately.
See [citation and authorship](CITATION.cff) and the [scope](RIGHTS.md)
of the [MIT license](LICENSE).
