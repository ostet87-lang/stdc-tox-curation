import argparse
import platform
import subprocess
import sys
from pathlib import Path

import pandas as pd

from analysis import write_report
from config import LOGS, PROJECT_ROOT, TABLES
from curation import build_all_curation_outputs
from download_data import build_manifest
from figures import make_all_figures
from modeling import run_evaluation
from utils import write_json


def record_environment():
    packages = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    (PROJECT_ROOT / "environment.lock.txt").write_text(packages, encoding="utf-8")
    write_json(
        PROJECT_ROOT / "environment.json",
        {
            "python": sys.version,
            "executable": sys.executable,
            "platform": platform.platform(),
        },
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=["smoke", "full", "extended", "supplemental", "revision"], default="revision")
    parser.add_argument("--force-download", action="store_true")
    args = parser.parse_args()

    record_environment()
    manifest = build_manifest(force=args.force_download)
    manifest.to_csv(TABLES / "dataset_manifest_copy.csv", index=False)

    curation_stats = build_all_curation_outputs()
    curation_stats.to_csv(TABLES / "curation_statistics_copy.csv", index=False)

    results = run_evaluation(profile=args.profile)
    results.to_csv(TABLES / f"model_results_{args.profile}.csv", index=False)

    write_report(profile=args.profile)
    make_all_figures(profile=args.profile)

    print(f"Completed workflow with profile={args.profile}")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Tables: {TABLES}")


if __name__ == "__main__":
    main()
