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
| PLUGIN | `01a1801e` | networkIndicator 插件（`29022e7`） | 不碰 stack |
| ARCHIVE | `01a25a6a` / `01a25e38` / `01a25d8f` / `01a25e3a` / `01a25d84-fc08` | 已并入 LAUNCH/HDR/INTEG 或已完成 | 待命 |

“合并”是职责/分支层面的合并，不是 transcript 合并。组件 owner 只推自己的分支并报告 SHA；只有 INTEG 更新 stack/pin、实现 build-all、触发构建。

## 当前基线（2026-12-10）

| 组件 | 仓库 | 分支 | commit | 说明 |
| --- | --- | --- | --- | --- |
| Smithay HDR | `KIDult2226/smithay` | `integration/desktop` | `a77b181c6f855bf9503488ea7647e82ab196a265` | 已同步 Smithay `18f064c3`；`cargo test` 95 passed |
| niri | `KIDult2226/niri` | `integration/desktop` / `hdr-rebase` | `9c75aef3af2b23bf6750b5aeaee93ae043933c62` | 融合 `hdr-rebase 7a1f4564` + `feat/tablet-ux 4870a183`；合并 `niri-wm/niri:main 7aa0d0ea`；锁 Smithay `a77b181`；`cargo test -p niri --lib` 402 passed / 0 failed / 4 ignored |
| Dux Shell | `KIDult2226/DankMaterialShell` | `integration/desktop` / `dux-local` | `84ed1ba096593a4c18e752f1d53e129f8007e7d1` | 合并 `upstream/master 283fad488`；连续 Dock peek 拉出、Dux SSD Matugen、IPC 事件信号、`duplicate-handlers` + 附加处理器防回归；子模块 qml `1dbab09f`、qtbase `5045e5a8`；QML/go/node 测试通过 |
| dux-qml-common | `KIDult2226/dux-qml-common` | `integration/desktop` | `1dbab09f810bad1db9d861a79e205aaf0fb1ca28` | 合并 `duxlabs-dev/dux-qml-common:master 91d45a6`；保留 `2d14b9c` 为祖先；59 passed |
| dux-files | `KIDult2226/dux-files` | `integration/desktop` | `16656dc84920778d7fb2d933697d4e095655bd72` | 合并 `upstream/master 7668f1d`；`pr/touch-scroll` 仍为 `deb063a`；70 node + 19 QML + go 全过 |
| dux-qt-base | `duxlabs-dev/dux-qt-base` | `master` | `5045e5a8ee53384369b27058ae8e10f7836376bd` | 上游当前 HEAD |
| Quickshell | `quickshell-mirror/quickshell` | `master` | `9b0f339b19057f4731bf3b48293307d7ef241671` | Dux Shell 2.0 实际使用；本机已装 `0.3.2.r11.g9b0f339` |
| Network-Indicator | `KIDult2226/Network-Indicator` | `main` | `29022e72eb4b40df2384eb4d2e2faf338707dc9e` | 含 `7885112` + `LOCAL_CHANGES.md` + `qmllint` 清理;插件,不在当前 stack 包列表 |
| dux-plugin-zones | `KIDult2226/dux-zones` | `integration/desktop` | `3791b547b751a517caf2de0dc29ba3a603b954e7` | DMS 插件;安装到 `/etc/xdg/quickshell/dms-plugins/duxZones` |
| dux-plugin-virtualkeyboard | `KIDult2226/dux-virtualkeyboard` | `integration/desktop` | `8f22b8ad522b1438614ac5f5265d84612ed95f51` | DMS 插件;安装到 `/etc/xdg/quickshell/dms-plugins/virtualKeyboard` |

### Quickshell 修正

`KIDult2226/quickshell` 的 `dms-preview-local d74f6a5` 是旧版 **ClavisShell 1.x** fork（CMake `project(ClavisShell)`、`Clavis.WindowPreview`），不是 Dux Shell 2.0 的运行时。stack 和 `build/manifest.json` 的可用构建源都已改为 `quickshell-mirror/quickshell:master 9b0f339`；Clavis fork 仅作为 legacy 记录，不得再用 `packages/quickshell/PKGBUILD.in` 编译。

### niri 上游对齐取舍

- 采用 `niri-wm/niri:main 7aa0d0ea` 的触屏手势实现。
- 保留 `OpenMorph` 开窗/关窗动画和 HDR 支持。
- 移除旧的 `TouchResizeGrab` 路径，避免与上游手势仲裁重复。
- 修复 `minimize_capture`、`hdr.frag`、`niri-ipc::Output`；Smithay 改为公开 git rev `a77b181c`，不再使用 `path="../smithay"`。

## 最新融合（HDR Phase 3 + Tablet UX 2A/2B）

- niri：`integration/desktop 9c75aef3` 融合 `hdr-rebase 7a1f4564` + `feat/tablet-ux 4870a183`；HDR Phase 3、Tablet UX 2A/2B 已过测，`cargo test -p niri --lib` 402 passed / 0 failed / 4 ignored。
- Dux Shell：`integration/desktop / dux-local 84ed1ba0`；连续 Dock peek 拉出、Dux SSD Matugen 样式生成、IPC 事件信号、`duplicate-handlers` + 附加处理器防回归；`run-qml.py`、`go test` 70 ok、`node --test` 全过。
- Smithay 仍为 `a77b181c`；`dux-qml-common`、`dux-files`、`dux-qt-base`、`quickshell` 基线不变。

## SSD 融合修复与自动规则

- niri:`9c75aef3` 修复 SSD 标题栏纹理缓存复用旧 location 的问题;滚动/移动窗口时标题栏现在跟随 tile,不再与窗口各滚各的。标题栏按 effective border 内缩并与 client 同宽;client 顶部圆角置零,bar 顶部圆角保留,底部圆角由 client 负责。背景效果区域扩到 bar,resize 期间也持续绘制 bar;按钮增加 hover/press 外框和 pointer cursor。
- Dux:`84ed1ba0` 为已知无 CSD 的 app 自动生成 `ssd-titlebar true` window-rule;当前 allowlist 为 `kitty`,规则写入生成的 `dms/layout.kdl`,并仅在 niri 宣告 `niri.rule-ssd-titlebar` 时生成。
- 实机已确认 kitty 的 SSD 标题栏出现;niri 修复需要在重新登录 niri 后生效。

## 一次编译

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both
```

一次 run 产出 7 个包 × `x86_64`/`aarch64`，独立 artifact，另有 `desktop-stack-bundle`。x86 使用 `archlinux:base`，arm64 使用 Arch Linux ARM rootfs；**仍然只在用户明确说 run 时触发**。

## PR / CI 规则

- 组件源码 PR：各自上游仓库；`dux-files#150`/`dux-qml-common#81` 保持现状。
- 集成 PR：只改本仓库 `stacks/desktop.json`，从 `stack/desktop-YYYY-MM-DD` PR 到 `desktop-env-forks:main`。
- 绝对禁止未授权触发 GitHub Actions CI；workflow 只有 `workflow_dispatch`，推送文档/配置不应产生 run。
