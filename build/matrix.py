#!/usr/bin/env python3
"""Emit the GitHub Actions build matrix for build-arm64.yml.

The manifest keeps both source choices: ``upstream`` builds the public
project main/master branch, ``local`` builds the fork branch that carries
the local changes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "build" / "manifest.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=("upstream", "local"), default="upstream")
    parser.add_argument("--project", default="all")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text())
    if args.project != "all" and args.project not in manifest:
        parser.error(f"unknown project: {args.project}")

    include = []
    for name, spec in manifest.items():
        if args.project != "all" and name != args.project:
            continue
        source = spec[args.source]
        qml_url = spec.get("qml_url", {}).get(args.source, "")
        include.append({
            "name": name,
            "repo": source["repo"],
            "ref": source["ref"],
            "qml_url": qml_url,
            "kind": spec["kind"],
            "pkgbuild": f"packages/{name}/PKGBUILD.in",
            "deps": f"packages/{name}/deps",
        })

    if not include:
        print(f"no projects selected for source={args.source} project={args.project}", file=sys.stderr)
        return 1

    # One line: the workflow writes this to $GITHUB_OUTPUT.
    print(json.dumps({"include": include}, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
