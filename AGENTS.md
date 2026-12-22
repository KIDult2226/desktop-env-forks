# Working rules for this repo

This repository is the index + x86_64/aarch64 build orchestration for the local desktop forks.

## Status (2026-12-10)

- Stack baseline (2026-12-22): niri `56eec22e`, Smithay `9d669a11`, Dux `8a010c8b`, qml-common `77f13165`, dux-files `4fd25caf`, dux-qt-runtime `9de26830` (v0.4.88 + icon thread fix), Quickshell upstream `9b0f339b`. Components now track `main`.
- `stacks/desktop.json` is the source of truth; `build-all.yml` is manual-only (`workflow_dispatch`) and runs only on explicit user request.
- `dux-qml-common#81` head `2d14b9c` fixes the review findings; `dux-files#150` head `deb063a` bumps the submodule. They are ancestors of the integration branches.
- Quickshell stack is `quickshell-mirror/quickshell`; `KIDult2226/quickshell` `dms-preview-local` is legacy ClavisShell 1.x and must not be built.
- Fork GitHub Actions are disabled. The summary repo workflow is manual-only. Do not trigger any run without explicit user approval.
- `strata` is out of scope.

## Local clones

- Summary / build repo: `~/projects/desktop-env-forks`
- Smithay: `~/projects/smithay` (`main`)
- niri: `~/projects/niri` (`main`)
- dux-files: `~/projects/dux-files` (`main`)
- dux-qml-common: `~/projects/dux-qml-common` (`main`)
- Dux Shell / DMS: `~/.config/aur-local/dux-shell-local/dux-work` (`main`)
- Quickshell: `/usr/share/quickshell`/upstream source; legacy Clavis clone is only historical.

## Rules

- **Packaging standard (2026-12-23):** all new Y900 application landings, local packages, ARM64 repacks, fork/source recipes and update flows use the private `KIDult2226/y900-local-pkgs` (`[y900-local]`, `inventory.json`, `STANDARD.md`, managed skill `y900-local-pkgs-standard`); this repository's `[y900]` remains the dual-architecture desktop stack release source. See `y900-porting/docs/PACKAGING-STANDARD.md`; do not duplicate new local recipes here unless they are part of the dual-arch stack manifest.
- Integration owner is the current `01a25b84` session. Component owners push their branch and report SHAs; only INTEG updates `stacks/desktop.json` and runs `build-all`.

1. Work in a persistent clone: `~/projects/desktop-env-forks` (pull before editing).
2. This repo owns README/BUILD docs and `build/`, `packages/`, `.github/workflows/`.
3. Source changes go to the matching integration branch:
   - Smithay: `KIDult2226/smithay` `main`
   - niri: `KIDult2226/niri` `main` (legacy `touch-rebase` is history)
   - Dux: `KIDult2226/DankMaterialShell` `main`
   - dux-files: `KIDult2226/dux-files` `main` (PR original `pr/touch-scroll` is `deb063a`)
   - dux-qml-common: `KIDult2226/dux-qml-common` `main` (PR original `pr/touch-scroll` is `2d14b9c`)
   - Quickshell: `quickshell-mirror/quickshell` `master`; do NOT build legacy `KIDult2226/quickshell` ClavisShell 1.x.
4. Do not trigger GitHub Actions on every commit. Local x86 build must pass first; arm64 runs only when the user explicitly says run. Never trigger CI during docs/stack alignment.
5. Commit and push docs/build changes here. For upstream changes, create a topic branch and open a PR; do not push to a default branch that triggers CI.
6. Keep each fork's `LOCAL_CHANGES.md` and this repo's README/BUILD-ARM64 in sync.
7. Never force-push or rewrite history on published PR branches unless the user asks.

## Useful commands

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both   # only on request
python3 build/matrix.py --stack desktop --arch both | jq .
python3 build/matrix.py --source local --project all | jq .
```
