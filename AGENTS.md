# Working rules for this repo

This repository is the index + arm64 build orchestration for the local desktop forks.

## Status (2026-12-10)

- Forks and their `LOCAL_CHANGES.md` are published.
- `dux-qml-common#81` head `2d14b9c` fixes the review findings (grid `touchSelection`, single-owner touch, long-press release); `dux-files#150` head `deb063a` bumps the submodule.
- `build-arm64.yml` is manual-only (`workflow_dispatch`). It has not been run.
- Fork GitHub Actions are disabled. The summary repo workflow is manual-only.
- `strata` is out of scope.

## Local clones

- Summary / build repo: `~/projects/desktop-env-forks`
- niri: `~/projects/niri` (`touch-rebase` / `niri-local`)
- dux-files: `~/projects/dux-files` (`pr/touch-scroll`)
- dux-qml-common: `~/projects/dux-qml-common` (`pr/touch-scroll`)
- Dux Shell / DMS: `~/.config/aur-local/dux-shell-local/dux-work` (`dux-local`)

## Rules

- Integration owner is the current `01a25b84` session. Component owners push their branch and report SHAs; only INTEG updates `stacks/desktop.json` and runs `build-all`.

1. Work in a persistent clone: `~/projects/desktop-env-forks` (pull before editing).
2. This repo owns README/BUILD docs and `build/`, `packages/`, `.github/workflows/`.
3. Source changes go to the matching fork branch:
   - niri: `KIDult2226/niri` `touch-rebase` / `niri-local`
   - Dux: `KIDult2226/DankMaterialShell` `dux-local` / `icc-per-output`
   - dux-files: `KIDult2226/dux-files` `pr/touch-scroll`
   - dux-qml-common: `KIDult2226/dux-qml-common` `pr/touch-scroll`
   - Quickshell: `KIDult2226/quickshell` `dms-preview-local`
4. Do not trigger GitHub Actions on every commit. Local x86 build must pass first; arm64 runs only when the user explicitly says run.
5. Commit and push docs/build changes here. For upstream changes, create a topic branch and open a PR; do not push to a default branch that triggers CI.
6. Keep each fork's `LOCAL_CHANGES.md` and this repo's README/BUILD-ARM64 in sync.
7. Never force-push or rewrite history on published PR branches unless the user asks.

## Useful commands

```bash
gh workflow run build-arm64.yml -f source=upstream -f project=all   # only on request
python3 build/matrix.py --source local --project all | jq .
```
