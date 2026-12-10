# 集成主线：desktop stack

## 结论

niri、Dux、dux-files 是不同 Git 仓库，**不能真的共享一个 `main` 分支**。用本仓库 `desktop-env-forks:main` 作为唯一集成主线：

- `stacks/desktop.json` 固定每个组件的 repo + commit。
- 组件代码仍走各自仓库的 `integration/desktop` 分支。
- 集成 PR 只改 `stacks/desktop.json` 的 pin；不改组件源码。
- 一次 `build-all` 请求按这个 stack 同时编 x86_64 和 aarch64。

## Session ownership（2026-12-10）

| 工作流 | Session | 职责 | 不做什么 |
| --- | --- | --- | --- |
| INTEG | `01a25b84`（当前） | stack/`main`、build-all x86/arm64、pin、PR 统合、合并决策 | 不再让组件 session 改 stack |
| HDR | `01a25dd8` | niri HDR/Smithay；推 niri `integration/desktop`；报告 SHA | 不碰 stack/build-all/Dux |
| LAUNCH | `01a25893` | niri/Dux 开窗动画 + Dux tray；bump Dux submodule；推 Dux `integration/desktop` | 不碰 HDR；不跑 build |
| DFILES | `01a244af` | dfiles 触控；PR #81/#150 | 不碰 niri/Dux build |
| PLUGIN | `01a1801e` | networkIndicator 插件 | 不碰 stack |
| ARCHIVE | `01a25a6a` | 开窗动画已并入 LAUNCH | 待命 |
| ARCHIVE | `01a25e38` | HDR 早期分支已并入 HDR | 待命 |
| ARCHIVE | `01a25d8f` | Dux tray 已并入 LAUNCH | 待命 |
| ARCHIVE | `01a25e3a` | niri exit 已处理完 | 待命 |
| ARCHIVE | `01a25d84-fc08` | PR 维护已并入 INTEG | 待命 |

“合并”是职责/分支层面的合并，不是 transcript 合并。组件 owner 只推自己的分支并报告 SHA；只有 INTEG 更新 stack/pin、实现 build-all、触发构建。

## 目标

把所有本地改动合成一个可复现的 stack：

- niri：HDR + 触摸手势 + AOSP 开窗/关窗动画。
- Dux：ICC/色温 + 托盘触摸 + 启动占位 + Dock/手势。
- dux-files + dux-qml-common：触控、多选、鼠标一致性。
- dux-qt-base：Quickshell runtime。
- quickshell：窗口预览补丁。

## 当前 pin

| 组件 | 仓库 | 分支 | commit | 状态 |
| --- | --- | --- | --- | --- |
| niri | `KIDult2226/niri` | `integration/desktop` | `dc019c6b93f0afa78fa413e20f150643abb808f5` | 待推送；`hdr-rebase` 已包含 `touch-rebase 33077419` |
| dux-shell | `KIDult2226/DankMaterialShell` | `integration/desktop` | `b498281ba9b592624eb66f1e2e7ef0b15c882ca3` | 待推送；GitHub `dux-local` 还停在 `c4c27b236` |
| dux-files | `KIDult2226/dux-files` | `integration/desktop` | `deb063a252e61cab92199a22332861670c4d40ba` | 可由 `pr/touch-scroll` 创建 |
| dux-qml-common | `KIDult2226/dux-qml-common` | `integration/desktop` | `2d14b9cc499ee004f4e53d6d711c839e824443bf` | 可由 `pr/touch-scroll` 创建 |
| dux-qt-base | `duxlabs-dev/dux-qt-base` | `master` | `5045e5a8ee53384369b27058ae8e10f7836376bd` | 无本地改动 |
| quickshell | `KIDult2226/quickshell` | `integration/desktop` | `d74f6a503fe6a26982bc785378e26b77f181db52` | 可由 `dms-preview-local` 创建 |

## 必须先做的集成修正

1. **niri**：`hdr-rebase` 已包含 `touch-rebase`，不要再单独 rebase touch。直接把 `hdr-rebase` 推成 `integration/desktop`。
2. **Dux**：`dux-local` 的 `dux-qml-common` 指针还是 `6eef681`，必须 bump 到 `2d14b9c`；`dux-qt-base` 指针 `053a45d` bump 到 `5045e5a8`。提交后再更新 stack pin。ICC 已在 `dux-local` 历史里（`e809733`）。
3. **dux-files / dux-qml-common / quickshell**：从现有 PR/工作分支各建一个 `integration/desktop` 分支，指向当前 pin；不复制代码。
4. **stack**：所有 commit 必须是 public fork 上实际存在的 SHA；push 后再填。
5. **构建**：`build-all.yml` 增加 `arch=both|x86_64|arm64`；x86 用 `archlinux:base`，arm64 用 Arch Linux ARM rootfs；两者共用 `build/makepkg-in-arch.sh`。
6. **PKGBUILD**：`arch=(x86_64 aarch64)`；stack 模式 `source=git+...#commit=<sha>`，不要用会漂移的 branch。
7. **本机验证**：先在本机 x86 把 5 个包全部 `makepkg` 通过，再允许 GitHub run。

## 一次编译

目标命令：

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both
```

一次 run 产出：

- `niri`、`dux-shell`、`dux-files`、`dux-qt-base-git`、`quickshell-git` 的 `x86_64` 和 `aarch64` 包；
- 每个包独立 artifact；
- `desktop-stack-bundle` 汇总 tar.gz。

仍然只在用户明确说 run 时触发；fork Actions 保持禁用。

## PR 规则

- 组件源码 PR：各自上游仓库（niri / dux-shell / dux-files / quickshell）。
- 集成 PR：只改本仓库 `stacks/desktop.json`，从 `stack/desktop-YYYY-MM-DD` 分支 PR 到 `desktop-env-forks:main`。
- 不把 HDR、触摸、ICC、托盘混进同一个组件 PR；每个组件先在自己的 `integration/desktop` 汇总，再更新 stack。
