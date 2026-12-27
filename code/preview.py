"""Regenerate the README chart and an adoption experiment. OpenAI Codex."""
from fractions import Fraction as F
from pathlib import Path

import certify_clearing as cc

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/reproduction"
TEAL, RUST, INK = "#106e66", "#ad4b05", "#233950"


def middle(bounds):
    return sum(bounds) / 2


def marker(kind, x, y):
    if kind == "eligible":
        return f'<circle cx="{x:.3f}" cy="{y}" r="9" fill="{TEAL}"/>'
    if kind == "control":
        return (f'<rect x="{x-7:.3f}" y="{y-7}" width="14" height="14" '
                f'fill="#fff" stroke="{INK}" stroke-width="3.5"/>')
    return f'<path d="M{x:.3f} {y-11} l11 11 -11 11 -11 -11 Z" fill="{RUST}"/>'


def chart(result):
    """A common horizontal scale. Stagger symbols vertically to separate near ties."""
    def x(d):
        return float(48 + 840 * (d - F(1, 5)))

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="688" height="440" '
           'viewBox="0 0 688 440" role="img" aria-labelledby="title desc">',
           '<title id="title">All clearing spreads on three schedules</title>',
           '<desc id="desc">Eligible spreads are above control in all three cases. '
           'Holding quantity fixed puts each spread below control. The smallest '
           'rise is 0.00367170 in the unique case.</desc>',
           '<rect width="688" height="440" fill="#f8fafc" rx="14"/>',
           f'<g font-family="Helvetica,Arial,sans-serif" font-size="21" fill="{INK}">',
           '<text x="26" y="38" font-size="23" font-weight="bold">Scarcity spread at clearing</text>',
           '<text x="660" y="38" text-anchor="end">Fund exit = 1</text>']
    for pos, kind, label in [(38, "fixed", "Fixed quantity"), (282, "control", "Control"),
                             (468, "eligible", "With eligibility")]:
        svg += [marker(kind, pos, 78), f'<text x="{pos+19}" y="85">{label}</text>']
    rows = [("capped", "Capped ineligible"), ("responsive", "Responsive ineligible"),
            ("unique", "Unique reversal")]
    for i, (case, name) in enumerate(rows):
        d, y = result[case], 170 + 98*i
        gap = middle(d["least_increase"])
        svg += [f'<text x="26" y="{y-35}" font-weight="bold">{name}</text>',
                f'<text x="660" y="{y-35}" text-anchor="end" fill="{TEAL}">'
                f'Smallest rise  +{float(gap):.8f}</text>',
                f'<path d="M48 {y} H636" stroke="#b9c7d5" stroke-width="2"/>']
        for k in range(2, 10):
            tick = x(F(k, 10))
            svg.append(f'<path d="M{tick:.0f} {y-21} v42" stroke="#d6dee6" stroke-width="1.5"/>')
            if i == 2:
                svg.append(f'<text x="{tick:.0f}" y="419" text-anchor="middle">{k/10:.1f}</text>')
        svg += [marker("fixed", x(middle(d["fixed_at_control"]["spread"])), y+11),
                marker("control", x(middle(d["control"])), y+11)]
        svg.extend(marker("eligible", x(middle(b)), y-11) for b in d["eligible"])
    return "\n".join(svg + ['</g></svg>']) + "\n"


def adoption_example(result):
    # Enclosures are narrower than the displayed precision. Check both endpoints
    # for each direction and the exact mixture, then show rounded values.
    e, d = cc.CASES["capped"], cc.TIE
    base = cc.A*(1-d) + min(e.i_cap, e.i_budget/d)
    fixed = result["capped"]["fixed_at_control"]
    panels = []
    for choice, label, sign in [(0, "No adoption", 1), (1, "Full adoption", -1),
                                (None, "Mix at the tie", 0)]:
        demands = []
        for q, mix in zip(fixed["quantity"], fixed["fraction_adopting"]):
            demand = base + q * (1 - d * (mix if choice is None else choice))
            cc.require(cc.sign(demand - e.supply) == sign, label)
            demands.append(demand)
        share = middle(fixed["fraction_adopting"]) if choice is None else choice
        demand = middle(demands)
        outcome = {1: "Excess demand", -1: "Excess supply", 0: "Market clears"}[sign]
        panels.append(f"""<details{' open' if choice is None else ''}>
<summary>{label} · {float(share):.6%}</summary>
<p>Demand {float(demand):.6f} · supply {float(e.supply):.6f}</p>
<div class="bar"><i style="width:{float(demand/e.supply)*80:.6f}%"></i></div>
<p><b>{outcome}</b> · demand minus supply {float(demand-e.supply):+.6f}</p>
</details>""")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Can a pure choice clear the bill market?</title>
<style>
body{{max-width:43rem;margin:2rem auto;padding:0 1rem;font:110%/1.5 system-ui;color:#233950}}
h1{{font-size:1.65em;line-height:1.2}}img{{width:100%}}details{{border-top:1px solid #cad6df}}
summary{{cursor:pointer;color:#106e66;font-weight:650;padding:.85rem 0}}
p{{margin:.25rem 0 1rem}}.bar{{height:1rem;position:relative;background:#e1e9ed;margin:.8rem 0}}
.bar::after{{content:"";position:absolute;left:80%;top:-6px;bottom:-6px;border-left:3px solid #233950}}
i{{display:block;height:100%;background:#c56011}}
</style>
<h1>Can a pure choice clear the bill market?</h1>
<img src="spreads.svg" alt="With quantity fixed, the capped case clears at spread 0.25.">
<p>Take the orange diamond in the first row. At spread {float(d):.2f} the investor
is indifferent between direct holdings and fund units. Hold the position at its control
size of about {float(middle(fixed["quantity"])):.6f}. Each fund unit uses {float(1-d):.2f}
bills instead of one.</p>
<p>Open each choice to compare demand (orange) with supply (vertical line). The percentage
is the share of the divisible position placed in the fund. Readouts are rounded.</p>
""" + "\n".join(panels) + """
<p>This mechanical comparison holds the adoption rule fixed. See CLEARING.md
for assumptions and bounds. Supplemental comparison by OpenAI Codex.</p></html>
"""


def main():
    result = cc.certify()
    OUT.mkdir(exist_ok=True, parents=True)
    svg = OUT / "spreads.svg"
    svg.write_bytes(chart(result).encode("utf-8"))
    cc.require(svg.read_bytes() == (ROOT / "docs" / svg.name).read_bytes(), "README chart changed")
    (OUT / "adoption.html").write_bytes(adoption_example(result).encode("utf-8"))
    print("PASS README chart. Open work/reproduction/adoption.html")


if __name__ == "__main__":
    main()
