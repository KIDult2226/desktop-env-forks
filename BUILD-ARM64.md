# x86_64 / aarch64 构建（GitHub Actions）

## 状态

构建脚本和 matrix workflow 已搭好，**尚未在 GitHub 上运行过**。workflow 只有 `workflow_dispatch`，push 不会触发。

当前 baseline 由 `stacks/desktop.json` 固定（niri `0d39d0ee` / Smithay `a77b181c`、Dux `c14ed5ad`、dfiles `16656dc8`、qml-common `1dbab09f`、qtbase `5045e5a8`、Quickshell `9b0f339b`）。本地 x86 版本编译通过、确认要跑 arm64 后，再手动触发：

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both
```

## 集成 stack 一次构建

`stacks/desktop.json` 固定 Smithay/niri/Dux/dfiles/qml-common/dux-qt-base/Quickshell 的 commit。一次手动 run：

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both
```

`arch=both` 会为 7 个包各编 `x86_64` + `aarch64`，独立 artifact，另有 `desktop-stack-bundle`。x86 使用 `archlinux:base`，arm64 使用 Arch Linux ARM rootfs；仍然只在你明确说 run 时触发。

## 产物

每个 matrix 项产出 Arch 包（`*.pkg.tar.zst`），作为独立 artifact 上传：

| 项目 | 包名 | 运行时依赖 |
| --- | --- | --- |
| niri | `niri` | 常规 Wayland 依赖 |
| dux-qt-base | `dux-qt-base-git` | Qt6、Wayland |
| dux-shell | `dux-shell` | `quickshell`、`accountsservice` |
| dux-files | `dux-files` | `dux-qt-base-git`、`qt6-declarative` |
| quickshell | `quickshell-git` | Qt6、Wayland |

建议安装顺序：`niri`、`dux-qt-base-git`、`quickshell-git`、`dux-shell`、`dux-files`。

每个包单独上传 artifact；`bundle` job 会把本次矩阵的所有包汇总成 `desktop-stack-bundle`（`desktop-stack-<arch>.tar.gz`）。

## 工作方式

- runner：x86_64 用 `ubuntu-24.04` + `archlinux:base`；aarch64 用 `ubuntu-24.04-arm` + Arch Linux ARM rootfs。
- 两者都在 Arch 容器内用 `makepkg` 构建，产物链接 Arch 的库，而不是 Ubuntu 的库。
- 每个 matrix 项独立下载/缓存 rootfs、安装该项目的构建依赖、`makepkg --nodeps --cleanbuild --nocheck`，只上传包。
- `--nodeps` 是有意的：运行时依赖写进包元数据，但 CI 不安装 AUR 包（例如 `dgop`、`quickshell`）；构建依赖由 `packages/<name>/deps` 显式安装。

## 目录

```
.github/workflows/build-all.yml     手动触发的 stack matrix workflow
.github/workflows/build-arm64.yml   旧版单架构 workflow
stacks/desktop.json                 集成基线 commit pins
build/manifest.json                 upstream/local 的 repo+ref 映射
build/matrix.py                     生成 matrix JSON
build/makepkg-in-arch.sh            Arch ARM 容器内构建入口
packages/niri/PKGBUILD.in
packages/dux-qt-base/PKGBUILD.in
packages/dux-shell/PKGBUILD.in
packages/dux-files/PKGBUILD.in
packages/quickshell/PKGBUILD.in
packages/*/deps                     每个项目的构建依赖
```

PKGBUILD 里的 `@SRC_URL@`、`@SRC_REF@`、`@SRC_KIND@`、`@QML_URL@`、`@QML_COMMIT@` 由 workflow 根据 matrix 替换。`dux-shell`/`dux-files` 的 `prepare()` 会把 fork 分支里可能存在的 `file://` submodule URL 改回公开 URL。

## 切换到本地改动

`build/manifest.json` 已包含两套来源：

- `upstream`：`niri-wm/niri` main、`duxlabs-dev/dux-shell` master 等。
- `local`：`KIDult2226/niri`/`dux-files`/`dux-qml-common` 的 `integration/desktop`、`KIDult2226/DankMaterialShell` `integration/desktop`；Quickshell 的 `local` 也指 `quickshell-mirror/quickshell:master`。

改 `manifest.json` 里的 repo/ref 即可，不需要改 workflow 或 PKGBUILD。local 模式下 `dux-qml-common` 的 submodule URL 会指向 `KIDult2226/dux-qml-common`。`KIDult2226/quickshell` 的 `dms-preview-local` 是 legacy ClavisShell 1.x，不能用于 Dux Shell 2.0。

## 已知限制

- **尚未运行**：第一次运行可能需要调整 Arch ARM 包名、Qt6 版本或 submodule 行为。
- `dux-shell`/`dux-files` 的运行时依赖（`quickshell`、`dux-qt-base`、`dgop`）不会在构建阶段安装；只保证编译通过和包元数据正确。
- Quickshell/dux-qt-base 必须针对目标 Qt 版本重建；用 CachyOS 当前 Qt6 版本对应的 Arch ARM 包。
- 14 GB 磁盘对 Qt6 + Rust 全量构建偏紧；workflow 已清理 pacman 缓存，但首次跑仍需观察。
- 没有自动发布 Release；需要时在 workflow 里加 `gh release upload`，或手动下载 artifact。
