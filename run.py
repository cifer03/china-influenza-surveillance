"""Run the manuscript analysis in a new directory using only local, verified CSV inputs."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "inputs",
        type=Path,
        help="Frozen zip, extracted root, or directory of 15 input CSVs",
    )
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--no-figures", action="store_true")
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Verify inputs without running analyses",
    )
    args = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        parser.error("Run with assertions enabled.")
    src = args.inputs.resolve()
    items = {}
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if src.is_file():
            with zipfile.ZipFile(src) as archive:
                candidates = [
                    k
                    for k in archive.namelist()
                    if k.split("/")[-1] == name and not k.startswith("audit/")
                ]
                if "data/" + name in candidates:
                    candidates = ["data/" + name]
                if len(candidates) != 1:
                    parser.error(f"Expected one data file: {name}")
                raw = archive.read(candidates[0])
        else:
            path = (
                src / "data" / name if (src / "data" / name).is_file() else src / name
            )
            if not path.is_file():
                parser.error(f"Missing input: {name}")
            raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            parser.error(f"Unexpected input version: {name}")
        items[name] = raw
    print(f"Verified {len(items)} frozen files", flush=True)
    if args.check_only:
        return
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    data = out / "data"
    data.mkdir()
    for name, raw in items.items():
        (data / name).write_bytes(raw)
    env = dict(
        os.environ,
        MPLBACKEND="Agg",
        OPENBLAS_NUM_THREADS="1",
        PYTHONUTF8="1",
        LC_ALL="C",
    )

    def run(script, folder):
        subprocess.run(
            [sys.executable, "-B", str(ROOT / "src" / (script + ".py"))],
            cwd=folder,
            env=env,
            check=True,
        )

    for stage in ["unify", "boot", "peaks", "extra17", "tables", "context", "verify"]:
        run(stage, data)
    if not args.no_figures:
        run("draw", out)
        assert len(list((out / "figures").glob("*.pdf"))) == 10
    print(f"Completed in {out}. Keep the input copies and output directory private.")


if __name__ == "__main__":
    main()
