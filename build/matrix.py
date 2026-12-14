#!/usr/bin/env python3
"""Emit a GitHub Actions build matrix.

Modes:
  --source upstream|local --project ...   legacy branch build (build-arm64.yml)
  --stack desktop --arch both [--project niri]  pinned stack or component (build-all.yml)

Stack pins are commits in ``stacks/<name>.json``. A stack build produces one
matrix entry per package per architecture.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "build" / "manifest.json"
STACKS = ROOT / "stacks"

ARCHES = {
    "x86_64": {"arch": "x86_64", "runner": "ubuntu-24.04", "keyring": "archlinux"},
    "arm64": {"arch": "aarch64", "runner": "ubuntu-24.04-arm", "keyring": "archlinuxarm"},
}
QML_REPOS = {"dux-shell", "dux-files"}


def emit(include: list[dict]) -> int:
    if not include:
        print("no projects selected", file=sys.stderr)
        return 1
    print(json.dumps({"include": include}, separators=(",", ":")))
    return 0


def stack_matrix(stack_name: str, arch_input: str, project: str) -> int:
    # The stack name comes from a manual dispatch input; keep it to file stems.
    if not re.fullmatch(r"[A-Za-z0-9_-]+", stack_name):
        print(f"invalid stack name: {stack_name}", file=sys.stderr)
        return 1
    path = STACKS / f"{stack_name}.json"
    if not path.exists():
        print(f"missing stack: {path}", file=sys.stderr)
        return 1
    stack = json.loads(path.read_text())
    components = stack.get("components", {})
    qml = components.get("dux-qml-common", {})

    # A single-project build must name a component that actually ships a package.
    # Source-only pins (smithay, dux-qml-common) have nothing to build here.
    if project != "all":
        spec = components.get(project)
        if not spec or not spec.get("package"):
            choices = sorted(n for n, s in components.items() if s.get("package"))
            reason = "unknown project in" if spec is None else "project has no package in"
            print(f"{reason} stack {stack_name}: {project} "
                  f"(choose from: all, {', '.join(choices)})", file=sys.stderr)
            return 1

    if arch_input == "both":
        arches = ["x86_64", "arm64"]
    else:
        arches = [arch_input]

    include: list[dict] = []
    for name, spec in components.items():
        if not spec.get("package"):
            continue
        if project != "all" and name != project:
            continue
        for arch_name in arches:
            meta = ARCHES[arch_name]
            is_qml_consumer = name in QML_REPOS
            include.append({
                "name": spec["package"],
                "project": name,
                "package": spec["package"],
                "arch": meta["arch"],
                "runner": meta["runner"],
                "keyring": meta["keyring"],
                "repo": spec["repo"],
                "ref": spec["commit"],
                "src_kind": "commit",
                "qml_url": "https://github.com/KIDult2226/dux-qml-common.git" if is_qml_consumer else "",
                "qml_commit": qml.get("commit", "") if is_qml_consumer else "",
                "pkgbuild": f"packages/{name}/PKGBUILD.in",
                "deps": f"packages/{name}/deps",
            })
    return emit(include)


def legacy_matrix(source: str, project: str) -> int:
    manifest = json.loads(MANIFEST.read_text())
    if project != "all" and project not in manifest:
        print(f"unknown project: {project}", file=sys.stderr)
        return 1

    include = []
    for name, spec in manifest.items():
        if project != "all" and name != project:
            continue
        src = spec[source]
        include.append({
            "name": name,
            "repo": src["repo"],
            "ref": src["ref"],
            "src_kind": "branch",
            "qml_url": spec.get("qml_url", {}).get(source, ""),
            "qml_commit": "",
            "kind": spec["kind"],
            "pkgbuild": f"packages/{name}/PKGBUILD.in",
            "deps": f"packages/{name}/deps",
        })
    return emit(include)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=("upstream", "local"), default="upstream")
    parser.add_argument("--project", default="all")
    parser.add_argument("--stack", default=None)
    parser.add_argument("--arch", choices=("x86_64", "arm64", "both"), default="both")
    args = parser.parse_args()

    if args.stack:
        return stack_matrix(args.stack, args.arch, args.project)
    return legacy_matrix(args.source, args.project)


if __name__ == "__main__":
    raise SystemExit(main())
