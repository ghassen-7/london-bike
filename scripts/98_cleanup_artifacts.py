"""Script 98: remove obsolete/generated artifacts (cleanup pass).

Dry-run by default. Use --apply to actually delete files.

Examples (from project root):
    python scripts/98_cleanup_artifacts.py
    python scripts/98_cleanup_artifacts.py --apply

This script is intentionally conservative: it only targets files that are no longer
produced/used by the minimal pipeline.
"""

from __future__ import annotations

import argparse
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def build_targets(project_root: Path) -> list[Path]:
    targets: list[Path] = []

    # Obsolete pipeline helper (meta-info only)
    targets += [project_root / "scripts" / "99_dataset_span.py"]

    # Obsolete helper scripts (were ad-hoc validation helpers)
    targets += [
        project_root / "validate_connectivity.py",
        project_root / "check_missing.py",
    ]

    # Outputs no longer produced/used in the minimal pipeline
    targets += [
        project_root / "outputs" / "stations_enriched.parquet",
        project_root / "outputs" / "top_hubs_in_degree.csv",
        project_root / "outputs" / "top_hubs_out_degree.csv",
        project_root / "outputs" / "GRAPH_ANALYSIS_GUIDE.md",
        project_root / "outputs" / "STATIONS_ENRICHED_README.md",
    ]

    # Reports no longer produced
    targets += [project_root / "reports" / "02_connectivity_comparison.md"]

    # Figures no longer referenced/produced after EDA/minimal cleanup
    targets += [
        project_root / "figs" / "07_capacity_vs_usage.png",
        project_root / "figs" / "07_distance_vs_duration.png",
        project_root / "figs" / "32_A_submatrix_top100.png",
    ]

    # De-duplicate while keeping order
    seen: set[Path] = set()
    unique_targets: list[Path] = []
    for p in targets:
        if p not in seen:
            seen.add(p)
            unique_targets.append(p)

    return unique_targets


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually delete files (default is dry-run).",
    )
    args = parser.parse_args()

    targets = build_targets(PROJECT_ROOT)

    existing = [p for p in targets if p.exists()]
    missing = [p for p in targets if not p.exists()]

    print("=" * 80)
    print("Cleanup artifacts")
    print("=" * 80)
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Mode: {'APPLY' if args.apply else 'DRY-RUN'}")
    print(f"Targets: {len(targets)} (found={len(existing)}, missing={len(missing)})")

    for p in targets:
        status = "FOUND" if p.exists() else "MISS"
        print(f"- {status} {p.relative_to(PROJECT_ROOT)}")

    if not args.apply:
        print("\nDry-run only. Re-run with --apply to delete found targets.")
        return 0

    deleted = 0
    for p in existing:
        try:
            p.unlink()
            deleted += 1
        except Exception as e:  # pragma: no cover
            print(f"ERROR deleting {p.relative_to(PROJECT_ROOT)}: {e}")

    print(f"\nDeleted: {deleted}/{len(existing)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
