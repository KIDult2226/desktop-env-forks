# 集成主线：desktop stack

## 结论

niri、Dux、dux-files 是不同 Git 仓库，**不能真的共享一个 `main` 分支**。用本仓库 `desktop-env-forks:main` 作为唯一集成主线：

- `stacks/desktop.json` 固定每个组件的 repo + commit。
- 组件代码在各自 `integration/desktop` 分支。
- 集成 PR 只改 `stacks/desktop.json` 的 pin；不改组件源码。
- 一次 `build-all` 请求按这个 stack 同时编 x86_64 和 aarch64。

## Session ownership（2026-12-10）

| 工作流 | Session | 职责 | 不做什么 |
| --- | --- | --- | --- |
| INTEG | `01a25b84`（当前） | stack/`main`、build-all x86/arm64、pin、PR 统合、合并决策 | 不再让组件 session 改 stack |
| HDR | `01a25dd8` | niri HDR/Smithay；维护 `integration/desktop`；报告 SHA | 不碰 stack/build-all/Dux |
| LAUNCH | `01a25893` | niri/Dux 开窗动画 + Dux tray；维护 Dux `integration/desktop` | 不碰 HDR；不跑 build |
| DFILES | `01a244af` | dfiles 触控；PR #81/#150；维护 dfiles/qml `integration/desktop` | 不碰 niri/Dux build |
| PLUGIN | `01a1801e` | networkIndicator 插件（`bb15912b`） | 不碰 stack |
| ARCHIVE | `01a25a6a` / `01a25e38` / `01a25d8f` / `01a25e3a` / `01a25d84-fc08` | 已并入 LAUNCH/HDR/INTEG 或已完成 | 待命 |

“合并”是职责/分支层面的合并，不是 transcript 合并。组件 owner 只推自己的分支并报告 SHA；只有 INTEG 更新 stack/pin、实现 build-all、触发构建。

## 当前基线（2026-12-10）

| 组件 | 仓库 | 分支 | commit | 说明 |
| --- | --- | --- | --- | --- |
| Smithay HDR | `KIDult2226/smithay` | `integration/desktop` | `a77b181c6f855bf9503488ea7647e82ab196a265` | 已同步 Smithay `18f064c3`；`cargo test` 95 passed |
| niri | `KIDult2226/niri` | `integration/desktop` / `hdr-rebase` | `d5d59667088c5126b11aa2cac325c9de7e38283b` | 融合 `hdr-rebase 7a1f4564` + `feat/tablet-ux 4870a183`；合并 `niri-wm/niri:main 7aa0d0ea`；锁 Smithay `a77b181`；`cargo test -p niri --lib` 402 passed / 0 failed / 4 ignored |
| Dux Shell | `KIDult2226/DankMaterialShell` | `integration/desktop` / `dux-local` | `15995e7013ebffabc763483a0ea10456245fc02d` | 合并 `upstream/master 283fad488`；连续 Dock peek 拉出、Dux SSD Matugen、IPC 事件信号、`duplicate-handlers` + 附加处理器防回归；子模块 qml `087bf5b`、qtbase `5045e5a8`；QML/go/node 测试通过 |
| dux-qml-common | `KIDult2226/dux-qml-common` | `integration/desktop` | `087bf5b00826df5968654bf8ba25ac36c73b93aa` | 合并 `duxlabs-dev/dux-qml-common:master 91d45a6`；保留 `2d14b9c` 为祖先；59 passed |
| dux-files | `KIDult2226/dux-files` | `integration/desktop` | `7151a69c922da12fa3967c1640f6f9ea674cfa38` | 合并 `upstream/master 7668f1d`；`pr/touch-scroll` 仍为 `deb063a`；70 node + 19 QML + go 全过 |
| dux-qt-base | `duxlabs-dev/dux-qt-base` | `master` | `5045e5a8ee53384369b27058ae8e10f7836376bd` | 上游当前 HEAD |
| Quickshell | `quickshell-mirror/quickshell` | `master` | `9b0f339b19057f4731bf3b48293307d7ef241671` | Dux Shell 2.0 实际使用；本机已装 `0.3.2.r11.g9b0f339` |
| Network-Indicator | `KIDult2226/Network-Indicator` | `main` | `bb15912b2110bdff0ca36e272d6ff91313c2d3e3` | 含 `78851124` 功能 + `LOCAL_CHANGES.md`；插件，不在当前 stack 包列表 |

### Quickshell 修正

`KIDult2226/quickshell` 的 `dms-preview-local d74f6a5` 是旧版 **ClavisShell 1.x** fork（CMake `project(ClavisShell)`、`Clavis.WindowPreview`），不是 Dux Shell 2.0 的运行时。stack 和 `build/manifest.json` 的可用构建源都已改为 `quickshell-mirror/quickshell:master 9b0f339`；Clavis fork 仅作为 legacy 记录，不得再用 `packages/quickshell/PKGBUILD.in` 编译。

### niri 上游对齐取舍

- 采用 `niri-wm/niri:main 7aa0d0ea` 的触屏手势实现。
- 保留 `OpenMorph` 开窗/关窗动画和 HDR 支持。
- 移除旧的 `TouchResizeGrab` 路径，避免与上游手势仲裁重复。
- 修复 `minimize_capture`、`hdr.frag`、`niri-ipc::Output`；Smithay 改为公开 git rev `a77b181c`，不再使用 `path="../smithay"`。

## 最新融合（HDR Phase 3 + Tablet UX 2A/2B）

- niri：`integration/desktop d5d59667` 融合 `hdr-rebase 7a1f4564` + `feat/tablet-ux 4870a183`；HDR Phase 3、Tablet UX 2A/2B 已过测，`cargo test -p niri --lib` 402 passed / 0 failed / 4 ignored。
- Dux Shell：`integration/desktop / dux-local 15995e70`；连续 Dock peek 拉出、Dux SSD Matugen 样式生成、IPC 事件信号、`duplicate-handlers` + 附加处理器防回归；`run-qml.py`、`go test` 70 ok、`node --test` 全过。
- Smithay 仍为 `a77b181c`；`dux-qml-common`、`dux-files`、`dux-qt-base`、`quickshell` 基线不变。

## 一次编译

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both
```

一次 run 产出 5 个包 × `x86_64`/`aarch64`，独立 artifact，另有 `desktop-stack-bundle`。x86 使用 `archlinux:base`，arm64 使用 Arch Linux ARM rootfs；**仍然只在用户明确说 run 时触发**。

## PR / CI 规则

- 组件源码 PR：各自上游仓库；`dux-files#150`/`dux-qml-common#81` 保持现状。
- 集成 PR：只改本仓库 `stacks/desktop.json`，从 `stack/desktop-YYYY-MM-DD` PR 到 `desktop-env-forks:main`。
- 绝对禁止未授权触发 GitHub Actions CI；workflow 只有 `workflow_dispatch`，推送文档/配置不应产生 run。
