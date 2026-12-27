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
from tempfile import NamedTemporaryFile, TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
FIGURE_DATA = [
    "equilibrium_curves.csv", "unique_reversal_curves.csv", "unique_fee_bounds.csv",
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# Hash the sorted names separately so a truncated list cannot verify itself.
# The manifest covers this file's contents, so hashing its own bytes here
# would introduce a cycle. This is a consistency check, not a signature.
EXPECTED_PATHS_SHA256 = "0702a628f9c0f572ff7258283bd16dfeb08470ecf94f85a33e892b1ee51dc5f0"


def verify_manifest(root=ROOT):
    raw = (root / "SCIENTIFIC_MANIFEST.json").read_bytes()
    manifest = json.loads(raw)
    if (manifest["schema_version"], manifest["title"], manifest["version"]) != (
        1, "collateral-eligibility-reproduction", "1.1.0-rc.2"
    ):
        raise ValueError("Unexpected manifest identity")
    names = sorted(row["path"] for row in manifest["files"])
    if any("\n" in name for name in names) or (
        hashlib.sha256("\n".join(names).encode()).hexdigest() != EXPECTED_PATHS_SHA256
    ):
        raise ValueError("Unexpected list of supplied files")
    for row in manifest["files"]:
        path = root / row["path"]
        if path.resolve() != path or not path.is_file() or (
            path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]
        ):
            raise ValueError(f"Manifest mismatch for {row['path']}")
    return manifest, hashlib.sha256(raw).hexdigest()


def save_receipt(stage, receipt):
    """Replace the last complete JSON document in a single rename."""
    data = json.dumps(receipt, indent=2) + "\n"
    out = NamedTemporaryFile(mode="w", encoding="utf-8", dir=stage, delete=False)
    tmp = Path(out.name)
    try:
        with out:
            out.write(data)
        tmp.replace(stage / "receipt.json")
    finally:
        tmp.unlink(missing_ok=True)


def figure_hashes(folder, expected):
    """Only credit the PDFs and previews that this invocation generated."""
    outputs = {}
    for suffix, header in ((".pdf", b"%PDF-"), (".png", b"\x89PNG\r\n\x1a\n")):
        names = {path.name for path in folder.glob("*" + suffix)}
        if names != {stem + suffix for stem in expected}:
            raise ValueError(f"Unexpected set of {suffix} figures")
        for name in sorted(names):
            path = folder / name
            with path.open("rb") as stream:
                if stream.read(len(header)) != header:
                    raise ValueError(f"Invalid figure header: {name}")
            outputs[name] = digest(path)
    return outputs


def keep_outputs(fresh, stage):
    """Install generated files one by one. An interruption leaves no pass."""
    for source in sorted(fresh.rglob("*")):
        if source.is_symlink():
            raise ValueError("Unexpected output link")
        if source.is_file():
            target = stage / source.relative_to(fresh)
            if target.resolve() != target or target == stage / "receipt.json":
                raise ValueError(f"Unexpected output path: {target.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            source.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot-python", type=Path,
                        help="Interpreter with the pinned dependencies for figure regeneration.")
    parser.add_argument("--clearing", action="store_true",
                        help="Run the independent clearing certificate and tests.")
    args = parser.parse_args()
    stage = ROOT / "work/reproduction"
    stage.mkdir(parents=True, exist_ok=True)
    # Invalidate any earlier success before reading even the first input.
    save_receipt(stage, {
        "status": "incomplete", "all_requested_checks_passed": False, "checks": [],
    })
    if not __debug__:
        raise SystemExit("Checks require assertions. Unset PYTHONOPTIMIZE and omit -O.")
    manifest, initial_digest = verify_manifest()
    with TemporaryDirectory(dir=stage) as scratch:
        source = Path(scratch)
        for row in manifest["files"]:
            path = source / row["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / row["path"], path)
        shutil.copyfile(ROOT / "SCIENTIFIC_MANIFEST.json", source / "SCIENTIFIC_MANIFEST.json")
        if verify_manifest(source)[1] != initial_digest:
            raise ValueError("The inputs changed while preparing the run")
        receipt = execute(args, source, stage, manifest, initial_digest)
        if verify_manifest(source)[1] != initial_digest or verify_manifest()[1] != initial_digest:
            raise ValueError("The inputs changed during the run")
        keep_outputs(source / "work/reproduction", stage)
    receipt["status"] = "passed"
    receipt["supplied_files_unchanged"] = True
    receipt["all_requested_checks_passed"] = True
    save_receipt(stage, receipt)
    print("Completed; receipt: work/reproduction/receipt.json")


def execute(args, source, stage, manifest, initial_digest):
    fresh = source / "work/reproduction"
    receipt = {"supplied_file_count": len(manifest["files"]), "checks": [],
               "clearing_requested": args.clearing, "plot_requested": bool(args.plot_python)}
    receipt.update(status="incomplete", all_requested_checks_passed=False,
                   manifest_sha256=initial_digest)
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["MPLCONFIGDIR"] = str(stage / "matplotlib")
    env.pop("PYTHONPATH", None)

    def run(name, command, cwd=source):
        result = subprocess.run([str(value) for value in command], cwd=cwd,
                                env=env, capture_output=True, text=True)
        (stage / f"{name}.stdout.txt").write_text(result.stdout)
        (stage / f"{name}.stderr.txt").write_text(result.stderr)
        receipt["checks"].append({"name": name, "returncode": result.returncode})
        if result.returncode:
            save_receipt(stage, receipt)
            raise RuntimeError(f"{name} failed; inspect work/reproduction/{name}.stderr.txt")
        print(f"Ran {name}", flush=True)

    run("arithmetic", [sys.executable, source / "code/verify_reproduction.py"])
    receipt["arithmetic"] = json.loads((fresh / "summary.json").read_text())
    if args.clearing:
        run("clearing", [sys.executable, source / "code/certify_clearing.py"])
        run("clearing_tests", [sys.executable, source / "tests/test_clearing.py", "-v"])
    if args.plot_python:
        plot_stage = fresh / "figure_rebuild"
        (plot_stage / "code").mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / "code/figures.py", plot_stage / "code/figures.py")
        run("figures", [args.plot_python.absolute(), plot_stage / "code/figures.py"], plot_stage)
        figure_source = plot_stage / "figures"
        stems = {"activity_boundary", "equilibrium_comparison", "unique_reversal"}
        graphics = figure_hashes(figure_source, stems)
        identity = {}
        for filename in FIGURE_DATA:
            same = digest(source / "figures" / filename) == digest(figure_source / filename)
            if not same:
                raise ValueError(f"Generated figure data differ: {filename}")
            identity[filename] = {"sha256": digest(figure_source / filename), "byte_identical": True}
        if (source / "figures/README.md").read_bytes() != (figure_source / "README.md").read_bytes():
            raise ValueError("The generated figure guide differs from the supplied guide")
        receipt["figure_data_identity"] = identity
        receipt["generated_figures"] = {
            name: value for name, value in graphics.items() if name.endswith(".pdf")
        }
        receipt["generated_previews"] = {
            name: value for name, value in graphics.items() if name.endswith(".png")
        }
        receipt["generated_figure_directory"] = "work/reproduction/figure_rebuild/figures"

    return receipt


if __name__ == "__main__":
    main()
