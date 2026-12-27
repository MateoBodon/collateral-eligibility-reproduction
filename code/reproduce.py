"""Verify the supplied calculations and optionally regenerate the figures.

Run from the repository root. Generated files go under work/reproduction/;
the supplied code, coordinates and figures remain unchanged.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FIGURE_DATA = [
    "equilibrium_curves.csv", "unique_reversal_curves.csv", "unique_fee_bounds.csv",
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest():
    manifest = json.loads((ROOT / "SCIENTIFIC_MANIFEST.json").read_text())
    for record in manifest["files"]:
        path = ROOT / record["path"]
        if not path.is_file() or path.stat().st_size != record["bytes"] or digest(path) != record["sha256"]:
            raise ValueError(f"A supplied file differs from its manifest: {record['path']}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot-python", type=Path,
                        help="Interpreter with the pinned dependencies for figure regeneration.")
    parser.add_argument("--clearing", action="store_true",
                        help="Run the independent clearing certificate and tests.")
    args = parser.parse_args()
    stage = ROOT / "work/reproduction"
    stage.mkdir(parents=True, exist_ok=True)
    manifest = verify_manifest()
    receipt = {"supplied_file_count": len(manifest["files"]), "checks": [],
               "plot_requested": bool(args.plot_python)}
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["MPLCONFIGDIR"] = str(stage / "matplotlib")
    env.pop("PYTHONPATH", None)

    def run(name, command, cwd=ROOT):
        result = subprocess.run([str(value) for value in command], cwd=cwd,
                                env=env, capture_output=True, text=True)
        (stage / f"{name}.stdout.txt").write_text(result.stdout)
        (stage / f"{name}.stderr.txt").write_text(result.stderr)
        receipt["checks"].append({"name": name, "returncode": result.returncode})
        if result.returncode:
            (stage / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
            raise RuntimeError(f"{name} failed; inspect work/reproduction/{name}.stderr.txt")
        print(f"PASS {name}", flush=True)

    run("arithmetic", [sys.executable, ROOT / "code/verify_reproduction.py"])
    receipt["arithmetic"] = json.loads((stage / "summary.json").read_text())
    if args.clearing:
        run("clearing", [sys.executable, ROOT / "code/certify_clearing.py"])
        run("clearing_tests", [sys.executable, ROOT / "tests/test_clearing.py", "-v"])
    if args.plot_python:
        plot_stage = stage / "figure_rebuild"
        (plot_stage / "code").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "code/figures.py", plot_stage / "code/figures.py")
        run("figures", [args.plot_python.absolute(), plot_stage / "code/figures.py"], plot_stage)
        figure_source = plot_stage / "figures"
        identity = {}
        for filename in FIGURE_DATA:
            same = digest(ROOT / "figures" / filename) == digest(figure_source / filename)
            if not same:
                raise ValueError(f"Generated figure data differ: {filename}")
            identity[filename] = {"sha256": digest(figure_source / filename), "byte_identical": True}
        if (ROOT / "figures/README.md").read_bytes() != (figure_source / "README.md").read_bytes():
            raise ValueError("The generated figure guide differs from the supplied guide")
        receipt["figure_data_identity"] = identity
        receipt["generated_figures"] = {
            path.name: digest(path) for path in sorted(figure_source.glob("*.pdf"))
        }
        receipt["generated_figure_directory"] = "work/reproduction/figure_rebuild/figures"

    verify_manifest()
    receipt["supplied_files_unchanged"] = True
    receipt["all_requested_checks_passed"] = True
    (stage / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("Completed; receipt: work/reproduction/receipt.json")


if __name__ == "__main__":
    main()
