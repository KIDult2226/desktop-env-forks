> [!IMPORTANT]
> **Y900 / 8E (SM8750) fork modifications** — maintained by [KIDult2226](https://github.com/KIDult2226) · part of the [Y900 / TB522FU Linux porting hub](https://github.com/KIDult2226/y900-porting).
>
> **通用 / Universal**
> - Desktop stack manifest (`stacks/desktop.json`), PKGBUILD templates, dual-architecture (aarch64 + x86_64) GitHub Actions build, AUR recipes, `stack.json`/`SHA256SUMS` release tooling and integration/PR status documentation.
> - Builds the touch desktop stack: niri, Dux Shell, Dux Files, dux-qml-common, dux-qt-runtime, Quickshell, Dux Zones and Dux Virtual Keyboard.
> - Host-verified performance/animation pass (2026-12-26): Dux system-monitor lazy page/row/item-index fixes, niri blur ROI narrowing, xdg/IME popup geometry animation and focus-ring transitions. No Y900 hardware validation is implied until the dual-architecture release is installed and measured.
>
> **Y900 / 8E (SM8750) 专用 / specific**
> - Publishes the `[y900]` pacman repository (`y900.db`) and packages validated for the Y900 3x tablet desktop; historical package names (`niri-dux-touch`, `dux-shell-touch`, `dux-files-touch`) are retained for compatibility.
> - Pending-board: verify UX7 (`120 Hz`, 8.33 ms budget) and UX6 cold-open/frame-interval after pinning and building the 2026-12-26 host candidates.
>
> **Branches**: `main` is the integration branch; isolated milestone branches are review-only, not release channels. **Release**: latest on [Releases](https://github.com/KIDult2226/desktop-env-forks/releases) (version/tag may change — `[y900]` always follows `releases/latest/download`) — 7 aarch64 + 7 x86_64 packages, `stack.json`, `y900.db` and `SHA256SUMS` (superseded dated desktop releases and legacy bundles have been cleaned up). The release `dux-shell-touch` package ships a `dms.service` wrapper that ignores stale user `DMS_SHELL_DIR` drop-ins unless `DMS_ALLOW_SHELL_OVERRIDE=1`, and keeps `epoch=1` in `.PKGINFO` (epoch colon is stripped from archive filenames for artifact storage). Release builds run on GitHub-hosted runners (`build-all.yml` with optional `changelog`), never on Y900.
>
> **Pacman distribution split (2027-01-01, in progress):** universal desktop packages are moving to the central [`KIDult2226/dux-kidult226-pacman`](https://github.com/KIDult2226/dux-kidult226-pacman) repository under `[dux-aarch64]` / `[dux-x86_64]`; Y900-specific packages go to `KIDult2226/y900-pacman`. The legacy `[y900]` source and this repository's releases remain valid until the migration guide is published. Do not switch existing systems manually before signed indexes and migration tooling are available. See the [design and migration plan](https://github.com/KIDult2226/Y900-13-TB522FU-Linux-Mainline/blob/main/docs/pacman/README.md).
>
> **Packaging & build standard (2026-12-25):** Y900 NEVER compiles. Builds run on GitHub-hosted Actions (preferred for releases) or on the maintainer workstation (for small test builds installed on Y900 to test and capture logs). New Y900 application landings and local recipes follow `KIDult2226/y900-local-pkgs` (`STANDARD.md`), which now publishes prebuilt `.pkg.tar.zst` releases built on GitHub-hosted runners; Y900 syncs prebuilt packages via `scripts/sync_release_repo.py`.

---

## 总览 / Overview

Frozen tablet package and public-release reconciliation (2027-01-01):
[docs/FROZEN-DESKTOP-2027-01-01.md](docs/FROZEN-DESKTOP-2027-01-01.md). The
staged ARM64 evidence archive is deliberately partial and must not be installed
or published until the exact frozen niri package is verified.

![Y900 Dux 桌面栈实机（Dux Files + Dux Edit + Dock）](docs/assets/y900/overview.png)

实机：Lenovo Y900 13"（TB522FU / SM8750）· Arch Linux ARM64 · niri 26.04 + Dux Shell 2.2.0 + Dux Files + Dux Edit · 3840×2560 @120Hz 3× HiDPI。

### 一眼看懂有什么改变 / At a glance

| 方面 | 上游原版 | Y900 / 本仓库 |
| --- | --- | --- |
| 桌面栈清单 | 无统一清单 | `stacks/` manifest 汇总 niri / Dux Shell / Dux Files / Zones / Virtual Keyboard / Quickshell / dux-qt-runtime / xwayland 版本与哈希 |
| 打包 | 上游源码 | PKGBUILD 模板与双架构（aarch64 / x86_64）构建流程 |
| Y900 定制包 | — | `niri-dux-touch`、`dux-shell-touch`、`dux-files-touch` 等 aarch64/x86_64 包及桌面栈总包 |
| 文档 | — | 集成版本、历史分支、验证与 PR 状态集中记录 |

### GIF 演示 / Demos

| 功能 | 演示 |
| --- | --- |
| 已装桌面栈包版本（`pacman -Q`） | ![Installed desktop stack packages](docs/assets/y900/demo-stack.gif) |

---

# 桌面环境 Fork 与本地改动总览

本仓库汇总本机对桌面环境相关项目的修改：每个项目的目标、已实现内容、验证方式和待办，以及对应 fork 分支和 PR 状态。

- 账号：`KIDult2226`
- 整理日期：2026-12-14
- 目标：Y900 与桌面机使用同一套 Dux + niri。触摸、笔、触控板和键鼠不切换模式；连接实体键盘只抑制软键盘自动弹出。安装包是用户态组件，不含启动镜像、内核或固件。

## 索引

| 项目 | 上游 | Fork / 分支 | 主题 | 状态 |
| --- | --- | --- | --- | --- |
| niri | `niri-wm/niri` | `KIDult2226/niri:main` | HDR、手势、OpenMorph、整屏旋转、拖动与编辑焦点事件 | 已推送，安装版可能较旧 |
| Dux Shell | `duxlabs-dev/dux-shell` | `KIDult2226/DankMaterialShell:main` | Dock、托盘、触控、转屏、输入事件转发 | 已推送，安装版可能较旧 |
| Dux Zones | 独立插件 | `KIDult2226/dux-zones:main` | 拖动分区、跨屏与取消 | 纳入 stack |
| 虚拟键盘 | `sitolam/dux-plugins` | `KIDult2226/dux-virtualkeyboard:main` | 分离键盘、Fcitx5、实体键盘检测 | 纳入 stack |
| dux-files | `duxlabs-dev/dux-files` | `KIDult2226/dux-files`：`main`（PR #150 原分支 `pr/touch-scroll`） | 触控文件浏览器、QML CI | 已对齐；PR #150 open |
| dux-qml-common | `duxlabs-dev/dux-qml-common` | `KIDult2226/dux-qml-common`：`main`（PR #81 原分支 `pr/touch-scroll`） | 共享 FileBrowser 的触控/鼠标一致性与多选 | 已对齐；PR #81 open |
| dux-qt-runtime | `duxlabs-dev/dux-qt-runtime` | `KIDult2226/dux-qt-runtime:main`（基于 `v0.4.88`） | 为 `dms qs` 和 `dfiles qs` 提供共享运行库；修复 icon image provider 在 pixmap 线程创建平台 icon engine 的崩溃 | 纳入 stack |
| Quickshell | `quickshell-mirror/quickshell` | `master` | 独立程序；不是 Dux 的共享运行库 | legacy Clavis 不参与构建 |
| Dux Shell / ICC（DankMaterialShell） | `duxlabs-dev/dux-shell` | `KIDult2226/DankMaterialShell`：`icc-per-output` | 每输出 ICC 色彩配置 + 色温 | PR #3388 已合并 |
| Network-Indicator | `gemb0-0/Network-Indicator` | `KIDult2226/Network-Indicator`：`main` | 进程网速卡片、排序、汉化 | 已推送；本机 DMS 验证 |

> `KIDult2226/DankMaterialShell` 的 GitHub parent 现在是 `duxlabs-dev/dux-shell`（仓库名保留了历史名称）。账号下已有这个 fork，GitHub 不允许在同一 fork network 再建一个 `dux-shell` fork，因此 `dux-local` 和 `icc-per-output` 都放在这里。

## 集成版本与历史分支

| 仓库 | 分支 | 提交 | 说明 |
| --- | --- | --- | --- |
| `KIDult2226/smithay` | `main` | `9d669a11` | 修正矩形嵌套输出的触点纵坐标，保留 HDR 与截图修复；允许 libdisplay-info 0.4 |
| `KIDult2226/niri` | `main` | `28a0d5a7`（`stacks/desktop.json` pin；新增非 shell Wayland/X11 拖拽源自动通知中转站 `dragBegin/dragEnd`；含半分辨率 live blur ROI 映射、模糊 ROI 收窄、blur-region effect geometry 收缩与 popup/focus-ring 动画） | 触屏手势固定表、实时预览、边缘橡皮筋、HDR 状态同步；libdisplay-info 0.4 兼容 |
| `KIDult2226/niri` | `touch-rebase` | `33077419` | 旧 touch 分支 |
| `KIDult2226/DankMaterialShell` | `main` | `4ebf886e68`（`stacks/desktop.json` 当前 pin；含 Wi-Fi 网络信息显示 IPv4/IPv6 地址/网关/DNS、多显示器抽屉/弹窗先聚焦触发输出、系统监视器延迟建页、window-minimize/popup 动效；此前 `1bd3f2366b`、`020444034c`、`cae001ca7`） | Dock、触控、转屏与启动器集成；自动亮度/注视不息屏快控、锁屏空白门控、触控双击熄屏与竖屏时钟；dms.service wrapper 忽略旧 `DMS_SHELL_DIR` |
| `KIDult2226/dux-files` | `main` | `e98b15ae`（`2.2.2`） | 基于上游 `cc5f8ec` 的触控文件浏览器；按需加载对话框/菜单/排序、选择栏上下文菜单、长按/拖动/多选；主机冷启动基准映射中位 670.8→572.8 ms |
| `KIDult2226/dux-files` | `pr/touch-scroll` | `deb063a` | PR #150 原分支 |
| `KIDult2226/dux-qml-common` | `main` | `a04d0ec2` | 基于上游 `bf6906c` 的 FileBrowser 触控/鼠标一致性与按需排序下拉；Qt 6 qmllint 干净 |
| `KIDult2226/dux-qml-common` | `pr/touch-scroll` | `2d14b9c` | PR #81 原分支 |
| `KIDult2226/dux-qt-runtime` | `main` | `8c96c388`（含 QML cache restore 与空闲帧计时优化；此前 `9de26830`） | 基于上游 `v0.4.88`；`libdux-qt-runtime.so`；icon provider 线程安全修复 |
| `quickshell-mirror/quickshell` | `master` | `9b0f339b` | stack 实际使用 |
| `KIDult2226/quickshell` | `dms-preview-local` | `d74f6a5` | legacy ClavisShell 1.x，不参与构建 |
| `KIDult2226/DankMaterialShell` | `icc-per-output` | `a1919760` | ICC PR |
| `KIDult2226/Network-Indicator` | `main` | `874f572f` | 上传、下载分别预留宽度；独立安装 |
| `KIDult2226/dux-zones` | `main` | `8c16a423` | DMS 插件 `duxZones`；仅指针进入布局条时接管，区域外保持 niri 原生拖拽 |
| `KIDult2226/dux-virtualkeyboard` | `main` | `fc0356f3` | 恢复快捷键语音输入按钮与 WowType 语音条、全键盘宽度手写区（分离模式跨左右键盘和中间间距）、工具栏/键盘在避让输入框时不再移动或改间距（只上下抬升窗口），并保留空格滑动移动光标、分离数字行、磁吸键盘识别 |

当前 stack 以 [`stacks/desktop.json`](stacks/desktop.json) 为准；上游对齐记录见 [INTEGRATION.md](INTEGRATION.md)。

> **CI 约束**：`.github/workflows/` 只有 `workflow_dispatch`；禁止未授权触发 GitHub Actions。推送文档/stack 不应产生 run，推送后用 `gh run list` 复核。

## niri

Fork：<https://github.com/KIDult2226/niri>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/niri/blob/main/LOCAL_CHANGES.md)

`main` 已融合 HDR、触摸和 OpenMorph，使用 Smithay `9d669a11`。拖动取消与松手分开处理；进入或退出编辑时只传递布尔状态。重触同一个编辑框有独立事件，不传递输入内容，也不向新订阅者重放焦点。下面保留历史分支说明。

### 目标

让 niri 在触摸屏/二合一设备上可用，并把开窗、关窗、最小化做成从触发点连续过渡的原生动画，而不是均匀缩放或纯淡入。

### 已实现

`83e11951`、`90bb0cec`、`24c6908d`：Dock 的真实窗口从图标位置展开。应用很晚才连接或补报应用标识时，仍按启动来源匹配；不把无关窗口当成目标。系统手势接管触点时向客户端发取消，避免滑动结束后误点。

`a6cb51e0`：HDR 状态以显示驱动接受的输出为准，切换后恢复 gamma。用户态支持不等于特定内屏已能显示 PQ。

`5dd214da`：屏幕已亮时，重复的亮屏请求不再取消手指正在进行的操作。嵌套运行时，winit 也会在每次触点变化后发送触摸帧。后者不改变真机 DRM 的输入通路。

`4e8da863`：高分屏可选用[半分辨率实时模糊](BUILD-ARM64.md#实时模糊)。只降低模糊中间图的分辨率，不降低应用分辨率，也不把窗口下的内容替换成壁纸。Smithay `07f9b19d` 防止截图后读取旧帧，`4d8e9d9a` 避免线性放大时从另一侧取色。

`545cd9ec`：方向改变时，窗口、顶栏和软键盘沿同一个矩形旋转，默认 380 ms。回转从当前画面接续，不再缩进第二层画框。鼠标按下、触摸或落笔会立即结束所在屏的过渡。其余屏不跟着转。

`main`（2026-12-28）：`28a0d5a7` 在 `WaylandDndGrabHandler::dnd_requested` 对非 Dux Shell 的拖拽源异步调用 `dms ipc call transferShelf dragBegin`，在 `DndGrabHandler::dropped`/`cancelled` 调用 `dragEnd`，覆盖 Chromium/Thorium、Electron、Flutter/GTK 及 `xwayland-satellite` 转发的 X11 拖拽；Dux Shell 自身拖拽不重复通知。

`main`（2026-12-26）：`9076f9b5` 实时模糊中间层 ROI 收窄；`65c7ab88` xdg/输入法弹窗几何补间（`animations { popup }`，只变换 surface tree，不触发客户端 resize）与焦点边框/焦点环颜色过渡；`ca5551d8` 修复 `NIRI_HALF_RES_LIVE_BLUR=1` 时 `capture_roi` 因纹理尺寸减半恒返回 `None` 导致局部模糊失效的问题（接受全尺寸/精确半尺寸纹理并按实际纹理尺寸映射 ROI，补单测）；`e8b64357` 进一步把 `capture_framebuffer` 的整屏 `glBlitFramebuffer` 收窄到首级模糊 down pass 所需的 source ROI（补单测），用于消除全屏透明层（如原生键盘）残余的 ~6 ms/帧捕获开销；`1edef727` 在客户端 blur region 且不裁剪几何时把 effect geometry 收缩到 subregion 物理向上对齐 bbox（补 `layer_blur_region_shrinks_effect_geometry` 单测），避免下方 damage 把 effect 扩成全屏 3840×2559。主机 `cargo test -p niri --lib` 611 passed / 5 ignored、`cargo test -p niri-config` 55 passed、`niri validate` 通过；已上板确认前序修复未改善键盘抽屉帧率，`1edef727` 待双架构打包与 Y900 复测。

`niri-local`（`fc306534`，2026-11-06）：

- 原生窗口最小化：`b61ac603`，测试与文档 `164707c2`、`f8a0413c`。
- 可配置 Genie 最小化效果：`30f3d947`、`5c222b99`、`47212ed5`，以及针对上游 API 的适配 `99bf0d8f`、`67660c1b`、`fc306534`。
- 分支包含上游同步（相对旧 `main` 共 193 个提交），本地改动集中在最小化/Genie 系列。

`touch-rebase`（`33077419`，31 个提交，基于 `niri-local`）：

- 触摸手势补丁集（GGEZUS 原作，本机 rebase/适配）：
  - 单指边缘/角落滑动、点击、底部边缘滑动：`5883d027`、`216dca03`、`c2200a67`、`dda701ca`。
  - 3/4 指离散滑动与指数量分档：`68280f42`、`5a6ecce8`、`45bc9a11`、`31130d83`。
  - 按住滑动移动窗口（hold-swipe）、横向列宽调整：`bce212f2`、`710e0ad7`。
  - 触摸流归属/闩锁，避免手势泄漏给应用：`5a939021`、`29d10faa`、`0222dda0`、`03034e00`。
  - 触摸点可视化、配置项、文档与测试：`a196a519`、`6aaf0749`、`1b7792dc`、`10539b28`。
- 开窗/关窗动画（本机系列，9 个提交）：
  - 从最近一次指针按下的位置长出窗口：`b71ce6de`。
  - Genie（外部原点）与容器变形（内部原点）两条路径：`dfd4499f`。
  - 关闭时按同一路径反向折回：`4340f6dc`。
  - Dux 管理的占位窗口 + niri 在 initial configure 预测目标：`5b071fd3`、`db1d4f4b`。
  - 外边缘选择、launch hint 收紧：`60985020`、`90c23b06`。
  - 对称的二维 AOSP OpenMorph：`ecd6ca23`、`33077419`。

### 验证

- 在 x86_64 隔离 Wayland 会话中用真实 Dux、GTK 4 窗口和虚拟键盘采集横竖往返 74 帧。EGL 测试另覆盖 180°、中途反转、分数缩放、锁屏、捕获隔离及关闭动效。没有用 Y900 的传感器或面板做这次验证。
- 旧版验证：曾安装运行 `niri-edge-touch-git 26.04.r389.g33077419-1`；该版本不包含新 IPC。
- 仓库内 `egl_export_open_origin_sequence` headless 测试覆盖开窗起点、关窗回到原点、Genie bbox 与 morph 矩形（该系列在 r383 验证过；r389 未重跑 headless 套件）。
- 真实多点触控和 Dux 占位的目视验证仍不完整，见 TODO。

### TODO

- 多 output 下用真实点击验证 Dux 的启动占位；合成指针定位不可靠，目前只做了单 output/手动验证。
- 在更多应用上验证延迟提供应用标识时的开启动画，尤其是多输出和并发启动。
- 把手势补丁集与动画系列拆成上游可评审的 PR；`touch-rebase` 目前是本地 rebase 分支，没有上游 PR。
- 在更多二合一硬件上测试手势与应用内触摸的冲突。
- `niri-local` 的基线是 2026-11-06，后续修改前需要先 rebase 到当前上游。

## Dux Shell

分支：<https://github.com/KIDult2226/DankMaterialShell/tree/dux-local>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/DankMaterialShell/blob/master/LOCAL_CHANGES.md)

分支位于 `KIDult2226/DankMaterialShell`（`dux-shell` 的 fork，见上方 fork 说明）。

### 目标

补齐 Dux Shell 在触摸屏上的交互，并让应用启动/关闭与 niri 的 OpenMorph 连续；同时修复 Dock 放大、托盘滑动和网络/锁屏等桌面部件。

### 已实现

`main` 当前 `4ebf886e68`（含 Wi-Fi 网络信息 IPv4/IPv6 地址/网关/DNS，此前 `1bd3f236`、`020444034`、`cae001ca7`；含连续 Dock peek、SSD 样式、IPC 转发、重复处理器检测；默认不为 kitty 强制 SSD；恢复控制中心触摸选块/调尺寸、锁屏空白门控、桌面/锁屏双击熄屏与竖屏时钟）：

- `4ebf886e6`（2026-12-27）：Wi-Fi“网络信息”弹窗显示已连接网络的 IPv4/IPv6 地址、网关和 DNS；后端 NetworkManager 复用有线 IP 配置读取，iwd/wpa_supplicant 以接口地址兜底，未连接网络不显示空段。新增 Go 与 QML 回归测试，`core/internal/server/network`、Node 测试和 `run-qml.py lock qt logic` 通过。
- `1bd3f236`（2026-12-26）：多显示器下在打开应用抽屉/共享 Island/`DPopoutHost` 前先让触发显示器成为 niri active output，修复在副屏点击抽屉时键盘焦点仍留在主屏、无法直接键入的问题；新增 `keyboard-focus-screen.test.mjs`，完整 Node 套件 727/727 通过、`make lint-qml` 通过。此前 `43c6f6051` 已让抽屉落在触发显示器，`6db03f5a9` 修正 Dock 启动原点为屏幕局部坐标。
- `020444034`（2026-12-26）：系统监视器四页延迟建页、进程行按需加载按钮/提示、`ProcessListMetrics` 事件驱动索引、首次打开预热滚动边缘 shader；`CompositorAnimations` 增加 `window-minimize` 与 `popup` 并同步内嵌 `niri-animations.kdl`；内嵌 QML 解压迁移到 XDG cache。配套 `dux-qt-runtime` `8c96c38` 把 QML cache 恢复改为单次 open/write/futimens/close，并跳过空闲帧定时；`make lint-qml`、`make test-qml`（qt 36、lock 46、logic 全部）通过，待打包上板复验。

- `8a15b083` 提供 `niri-gesture`、内屏自动旋转脚本与可选用户服务；`e12843f9` 从 niri 转发编辑状态，锁屏或连接中断时清除。公共 QML 子模块改为公开 URL。
- `881ee46b` 合并 100 ms 内的连续方向变化，忽略未变化的方向。开启“减少动态效果”时，支持 `screen-rotation` 的 niri 直接切换方向，旧版不写未知配置。启用条件见 [构建与安装](BUILD-ARM64.md#产物)。
- `11842923` 避免切换主题时短暂改变桌面的“减少动态效果”设置。
- `e627ad6b`、`761aa97e`：Dock 短点激活，划开取消，长按松手打开菜单，按住后拖动可排序。应用和回收站菜单均可用 Esc 关闭。
- `bf7f0f6d`：软键盘打开时，候选栏显示 Fcitx5 当前输入状态，支持点选和翻页；关闭后由输入法恢复原候选窗。
- `018a8edb`：按住 Dock 图标拖动时，每帧只更新一次预览，松手时按最终位置排序。触屏可选择[预热控制中心](BUILD-ARM64.md#控制中心首次打开)。
- Dock 空白处轻触或长按不会进入编辑。按住图标至少一秒后松手，从菜单选择“编辑部件”；鼠标可启用右键编辑。手指滑走取消启动。
- `c6bc8641`、`8d8ce4b5`、`19f9b9dd`：短点先在图标上反馈，冷启动时转动等待环，最多显示 10 秒。“减少动态效果”下保留静态提示。启动位置单独保留 30 秒，应用稍晚出现也能从原图标展开。Dock 不再用大卡片占住工作区，抽屉仍有自己的启动过渡。

- 早期启动占位与抽屉交接：
  - 壳层启动卡片、Dock/抽屉图标起点、多输出目标矩形、Genie QSB：`1b6d6de55`、`879587b06`、`52d5ede75`、`0122130b`、`7400dd30`、`cc892db1`。
  - 写入 niri launch hint、占位遮罩、内容就绪后拆除：`ad1abee3`、`80dccd49`、`636e3deb`、`c80afca2`、`5ab6554c`。
  - 绑定环、先记录 Dock 原点再启动、motion-off/reduceMotion：`458f4c1f`、`21d2df10`、`1e796175`。
  - 输出本地目标矩形与保留指针原点：`be020d0d`、`208c00425`。
- Dock：
  - 放大时按基础长度分配、冻结静止分配、图标中心作为启动原点：`7a90c2e0`、`18442ba8`、`208c00425`。
- 触摸与手势：
  - `59d499ab` 引入 Dock/托盘长按菜单；现在 Dock 单独判断手指实际按压时间，不再沿用托盘的 500 ms。
  - 托盘下滑展开、阈值提前、逐图标检测：`c1f0e61e`、`f70f6269`、`ccf19f6e`、`c4f9d54e`、`cee63ce9`、`c392ff4e`。
  - 手势 OSD 与设置页、niri 包装配置、i18n、指数量选择：`fa28b738`、`93d2a0b7`、`0cc7a1c3`、`50caf029`、`247906d7`、`b0e57579`、`511131c9`。
  - 返回按钮覆盖层不吞触摸：`4f49e428`。
- 启动器按字母分组并显示常用应用：`ce4b0d12`。
- 托盘菜单按实时屏幕几何定位：`3150c396`。
- 网络弹层逐进程网速与合计：`8cfabbe7`、`10147e7b`；恢复 `DBar.Popouts` 导入：`a24f64e6`。
- 锁屏 Gaze 人脸认证通道：`5a704829`。

### 验证

- `quickshell/tests` 的编辑状态、工作区、SSD、Dock、Fcitx5 转发和重复处理器检查通过；新功能需要同步更新 niri、Dux 与插件。
- 启动动画的 QML 曲线有独立测试（`quickshell/tests/aosp-curves.test.mjs`、`compositor-animations.test.mjs`）。
- 真实多 output 点击启动仍未目视验证，见 TODO。

### TODO

- 多 output 下用真实点击验证启动占位与 niri 交接；合成指针在 niri 多 output 下不可靠。
- 启动动画仍需和 niri 侧 patch 成对拆分提交上游。
- 手势设置页与托盘滑动的边界情况（快速连续滑动、弹出层销毁时的手势）继续补测试。
- 上游合并后再将 `dux-qml-common` gitlink 切回上游版本。

## 软键盘与分区

- [virtualKeyboard](https://github.com/KIDult2226/dux-virtualkeyboard/tree/main)：分离模式左右各有五个数字键。停靠时在常显 Dock 上方预留空间，向上拖手柄可脱离停靠，悬浮时能移动和调整大小。手动收起后，重复的输入法请求不会弹回；重新点同一编辑框可以再次唤起。连接实体键盘只抑制自动弹出，不禁用手动呼出。按住空格滑动可按 20 px 步进发送方向键移动光标，松手不提交空格（`6284c072`）。`fc0356f3` 恢复语音输入按钮与 WowType 状态条，手写区扩展为跨左右分离键盘与中间间距的完整键区，并保持键盘自身帧/间距不变，只在输入框真实交叠时上下抬升窗口。
- 自动弹出需要应用支持 text-input-v3、输入法就绪和设备探测完成。接入实体键盘会收起自动弹出的面板；拔出不会立即弹出。悬浮时键盘外的点击仍交给应用。
- Y900 的磁吸键盘拔掉后仍有输入节点。[配置 niri 开关事件](https://github.com/KIDult2226/dux-virtualkeyboard/tree/main#notes)后，支持 `keyboard_online` 的驱动能区分仅接入保护套和已通信的键盘。旧驱动只报告供电状态，不能可靠区分。USB 和蓝牙键盘仍独立计数。
- 想保留手动悬浮，又不让自动弹出的键盘挡住输入框，可同时开启“默认悬浮”和“自动弹出时停靠底部”。WeTypeX 用户还可开启“用 Shift 切换中英文”，点候选栏的 `a` / `中` 切换；普通 Shift 仍用于大写。
- [duxZones](https://github.com/KIDult2226/dux-zones/tree/main)：拖动时布局条保持可见，但只有指针进入布局条（或启用的全屏网格格子）才暂停 niri 原生排列并接管吸附；指针离开布局条立即恢复 niri 原生窗口拖拽。仅正常松手提交吸附，取消或窗口消失时清理。旧拖动的结束事件不会清掉新拖动。
- 两个包只安装插件，不修改用户的启用列表。Y900 日常桌面上，触摸和鼠标向上拖离停靠时，手柄都停在松开的位置。立即收起不会弹回。打开“减弱动效”后，弹收、分离和数字页切换直接到位。候选栏、翻页和中英文混输另在隔离桌面验证；实物插拔、触笔、振动和物理转屏仍需单独验收。

## dux-files

Fork：<https://github.com/KIDult2226/dux-files/tree/pr/touch-scroll>  
PR：<https://github.com/duxlabs-dev/dux-files/pull/150>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/dux-files/blob/master/LOCAL_CHANGES.md)

### 目标

让文件浏览器在触摸屏上正确选中/打开/多选/滚动，并让 QML 测试在 CI 里真正跑起来。

### 已实现

整合分支上的 `fce222a`、`dfbdb002` 增加列表、网格、分栏中触摸和键鼠交替、长按、Flickable 接管的回归测试。它们不在上游 PR 头里。

`9c5087d3` 与 Dux Shell 共用 `15bd0f47`。手指按住文件时，鼠标层不再重复显示按压反馈。手指滑动时，分栏内的纵向列表与外层横向区域仍可接管手势。

PR #150（9 个提交，head `deb063a`）：

- 升级 `dux-qml-common` 到本轮触控修复。
- `ListingView` 的悬浮/选择覆盖层只响应鼠标，触摸不误触：`0e92f01`。
- `DListView`/`DGridView` 移除 `pressDelay`，触摸点击命中手指所在行：`64bbde6`、`99c7a9c`。
- 背景 band-select MouseArea 保持在 delegate 之上，但行内容按压透传，触摸合成事件拒绝：`4d3d628`。
- QML CI：`run-qml.py` 需要 `dfiles qs`（dux-qt-runtime），workflow 现在安装预构建运行时并构建 dfiles：`04872c4`、`a38db27`、`a342aef`。
- submodule 升到 `2d14b9c`，修复 review 指出的 grid 多选和双重 toggle：`deb063a`。

已合并的相关 PR：

- #144 `fix(topbar): keep back and forward buttons in compact windows`
- #108 `tabs: keep labels on one line`
- #107 `ipc: accept drags from Ark`

### 验证

- 本机运行 `python3 quickshell/tests/run-qml.py`：logic + 18 个 shell fixture 全 PASS，包括 `interactions`；鼠标/触摸选中、拖拽滚动均有 fixture。
- PR 描述记录同一套 `run-qml.py` 全量通过。
- 五个输入相关 QML fixture 共 188 个断言通过。Flickable 抢占测试不等价于真机合成器发出的 `TouchCancel`。

### TODO

- 先合并 dux-qml-common#81，再让 #150 的 submodule 指向上游提交（当前指向 fork 内提交）。
- 用真实触摸屏复核合成器取消、笔和鼠标交替操作。
- 合并后清理 fork 内的 `port/*` 临时分支。

## dux-qml-common

Fork：<https://github.com/KIDult2226/dux-qml-common/tree/pr/touch-scroll>  
PR：<https://github.com/duxlabs-dev/dux-qml-common/pull/81>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/dux-qml-common/blob/master/LOCAL_CHANGES.md)

### 目标

给共享 FileBrowser 一套触摸与鼠标/键盘一致的选择模型。

### 已实现

PR #81（6 个提交，head `2d14b9c`）：

- 触摸单击选中、双击打开、长按菜单并进入多选；再点按 Ctrl 语义 toggle。
- 空白背景长按打开背景菜单，点按清空选择；拖拽只滚动不选中。
- 行点击重新走 `StateLayer` 的 `mouse.modifiers`；`Qt.keyboardModifiers()` 在 QML 中不存在，之前每次点击都会抛错。
- 背景 band-select MouseArea 保持在 delegate 之上，但行内容按压透传；触摸合成按压被拒绝。
- `DListView`/`DGridView` 移除 `pressDelay`，修复“点第 N 行选中第 N-1 行”。
- review 修复（`2d14b9c`）：
  - grid 视图补上 `touchSelection`，长按多选在网格模式生效。
  - `StateLayer` 忽略触摸合成的鼠标点击，触摸只由 `TapHandler` 处理，消除一次点击 toggle 两次。
  - 长按后的释放用 `longPressConsumed` 吞掉；`onLongPressed` 改用 handler 的 `point`（该信号没有参数，旧写法拿到 undefined）。

### 验证

- `node tests/run.mjs`：4/4。
- `node --test tests/*.test.mjs`：60/60。
- `qmllint` 6.12.1 检查两个改动文件：无新增诊断；`qs.DCommon.*` 在 shell dist 外无法解析属既有告警。
- dux-files QML fixture 套件在本机运行：`python3 quickshell/tests/run-qml.py`，logic + 18 个 shell fixture 全 PASS（含 `interactions`）。
- PR `gate` 通过；完整的 `run-qml.py` fixture 会在 dux-files #150 的 CI 中跑。

### TODO

- 合并后把 dux-files/dux-shell 的 submodule 升到上游提交。
- 将整合分支的背景长按与分栏修复回送 #81，再更新 #150 的 gitlink。
- 检查触摸双指/三指手势与 Flickable 的交互是否有回归。

## Quickshell

### 当前 stack

- 使用 `quickshell-mirror/quickshell:master` `9b0f339b19057f4731bf3b48293307d7ef241671`。
- 本机安装 `quickshell-git 0.3.2.r11.g9b0f339-1`，与 stack 一致。
- Dux Shell 2.0 使用原生 Quickshell；`packages/quickshell/PKGBUILD.in` 只应对这个上游源码构建。

### Legacy ClavisShell 1.x

- `KIDult2226/quickshell:dms-preview-local` `d74f6a5` 是旧版 **ClavisShell 1.x** fork（CMake `project(ClavisShell)`、`Clavis.WindowPreview`）。
- 它不是 Dux Shell 2.0 的 Quickshell runtime，**不参与 stack，也不得再用 `packages/quickshell/PKGBUILD.in` 编译**。
- 仅保留为历史记录；若窗口预览补丁仍有价值，应在 upstream Quickshell 上重做并走独立 topic branch/PR。

### TODO

- 在 DMS 中实测 upstream Quickshell 的窗口预览/多显示器行为。
- 清理 `KIDult2226/quickshell` 的 legacy Clavis 分支，避免误用。

## Dux Shell / ICC 与色温（DankMaterialShell fork）

Fork：<https://github.com/KIDult2226/DankMaterialShell/tree/icc-per-output>  
PR：<https://github.com/duxlabs-dev/dux-shell/pull/3388>（已合并，2026-09-15；squash `e809733`，head `a1919760`）

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/DankMaterialShell/blob/master/LOCAL_CHANGES.md)（同时覆盖 `dux-local`）

### 目标

每个输出独立选择 ICC 色彩配置和色温，不依赖全局 gamma，也不破坏已有的 night-light/显示器恢复逻辑。

### 已实现

`icc-per-output`（`a1919760`，19 个 ICC 提交，squash 合并为 `e809733`）：

- 新增 `core/internal/icc`：ICC v2/v4 解析（TRC 曲线、LUT8/LUT16、parametric、`vcgt`、描述/版本/色彩空间元数据）与单元测试。
- wayland manager 按当前合成器读取 `iccProfiles`/`outputTemps`，为每个输出构建 gamma ramp，失败时回退到色温路径。
- 每输出色温范围扩展到 10000K；默认高温与 `DefaultConfig` 的 6500K 同步。
- CLI：`dms icc set-temp <output> <kelvin>`（别名 `setTemp`）、`dms icc status`，不依赖设置 UI 也能设置/检查。
- 三轮 review 中修复：ICC tag 表 `uint32` 溢出与越界、gamma control 失败后的恢复、`lastTemp` 重置、monitor identify overlay 被误删、设置页 label 绑定被命令式赋值破坏、night-light 调度与 compositor 目录硬编码等。
- 后续补丁（同分支）：配置目录同名 profile 不覆盖、按有效目标去重 ramp、释放空闲 gamma control、单通道 `vcgt` 复制、失败 control 重建、CLI/IPC 参数校验、只在 ICC 变化时推送状态、Display Config 展示 profile 详情。

### 验证

- `core/internal/icc` 有解析器单测；PR 中记录了 `dms icc status` / `set-temp` 的手动验证。
- PR CI 与三轮 Claude review 通过后合并。

### TODO

- 本机 `icc` 分支上还有 Dock 放大实验（`baa73bc` 等）和一次设置 UI 语法错误回滚（`e712642`），不属于 ICC PR，不要混入上游。
- 若继续做 ICC 设置页，先修 `DockTab`/设置 UI 的语法错误，再补绑定测试。
- 检查合并后 DMS 上游是否还有 per-output ICC 的后续 issue。

## Network-Indicator（DMS 插件）

Fork：<https://github.com/KIDult2226/Network-Indicator>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/Network-Indicator/blob/main/LOCAL_CHANGES.md)

### 目标

在 DMS 顶栏网络弹层里显示逐进程网速，并补中文化和更宽的弹层。

### 已实现

`main`（`874f572f`）：

- `e262607`、`874f572`：宽度支持跟随文字、最宽值和自定义，上传和下载分别预留空间。

- 下载/上传卡片后新增“进程”卡，数据来自 `NetUsageService` 的 per-socket 统计，取前 8 行。
- 总计/下载/上传按钮切换 `NetUsageService.sortBy`，点击与方向键共用 `selectItem`。
- 打开 popout 才启动 1.2s 轮询，关闭即停止。
- popout 宽度 420；插件自带 `translations/zh_CN.json`（约 50 条）。
- 顶部大卡片仍是网卡总量（`/proc/net/dev`），进程行是 per-socket，数值本来不相等。

### 验证

- 本机 DMS：`dms ipc call widget toggle networkIndicator` 打开弹层；用键盘切换排序并截图确认行序（总计→下载→上传）。
- 汉化通过 `I18n.trFor("networkIndicator", …)`，PluginService 自动注册。

### TODO

- 向上游 `gemb0-0/Network-Indicator` 开 PR；目前只有 fork。
- 增加“进程统计口径”说明，避免用户把网卡总量与 per-socket 总量对比。
- DMS 插件 API 变更后重新验证 `popout` 生命周期。

## PR 状态与回复

| PR | 状态 | 处理 |
| --- | --- | --- |
| [dux-qml-common#81](https://github.com/duxlabs-dev/dux-qml-common/pull/81) | open | `2d14b9c` 修复网格多选与重复 toggle；后续背景长按和分栏问题已在整合分支修复，尚未更新 PR 头 |
| [dux-files#150](https://github.com/duxlabs-dev/dux-files/pull/150) | open | `deb063a` 仍引用 `2d14b9c`；待 #81，未向上游推送整合分支 |
| `duxlabs-dev/dux-files#144` | merged | 紧凑窗口保留前进/后退按钮 |
| `duxlabs-dev/dux-files#108` | merged | tab 标签单行 |
| `duxlabs-dev/dux-files#107` | merged | 接受从 Ark 拖入 |
| `duxlabs-dev/dux-shell#3388` | merged | per-output ICC + 色温；三轮 review（解析器越界/溢出、gamma 恢复、设置 UI 绑定等）后合并 |
| `duxlabs-dev/dux-docs#145` | merged | ICC/色温文档 |

非桌面范围（未列入）：`bnu-Shichuan/SociMata`、`bottlebrushes/antigravity-masking-sidecar`。

## 集成主线

各组件在自己的 `main` 分支集成，由 `desktop-env-forks:main` 的 `stacks/desktop.json` 锁定提交。`build-all` 默认同时编 x86_64 和 aarch64；也可指定一个组件和一个架构，单包构建不生成整栈归档。说明见 [INTEGRATION.md](INTEGRATION.md)。

## arm64 构建

`build-all.yml` 仅手动触发，按 [desktop stack](stacks/desktop.json) 构建 7 个包 × 两种架构。传入非空 `release_tag` 时会在 GitHub Actions 内生成 `y900.db` 并发布/更新 GitHub Release；`publish-pacman-repo.yml` 可为指定已有 release 重建 `y900.db`。编译只在 GitHub-hosted Actions（或维护者工作站测试构建）上执行，Y900 平板只安装预编译包。板端配置 `[y900]` 仓库后可 `pacman -Sy && yay -S <pkg>` 直接安装 aarch64 预编译包,不需要在板或主机构建。定制包 `niri-dux-touch`、`dux-shell-touch`、`dux-files-touch` 与发行版包分名。见[构建、验收、签名仓库与 AUR 分发](BUILD-ARM64.md)。

> `dux-shell-touch` (from `packages/dux-shell/PKGBUILD.in`) installs `/usr/libexec/dux-shell/dms-service` as the `dms.service` `ExecStart`. It ignores a stale `DMS_SHELL_DIR` inherited from old per-user `dms.service.d` drop-ins (logs a warning) unless `DMS_ALLOW_SHELL_OVERRIDE=1` is explicitly set. Normal package updates no longer need manual deletion of `~/.config/systemd/user/dms.service.d/` QML overrides.

## 复现

```bash
# integration stack
git clone -b main https://github.com/KIDult2226/smithay.git
git clone -b main https://github.com/KIDult2226/niri.git
git clone -b main https://github.com/KIDult2226/DankMaterialShell.git
git clone -b main https://github.com/KIDult2226/dux-files.git
git clone -b main https://github.com/KIDult2226/dux-qml-common.git
git clone -b main https://github.com/KIDult2226/dux-zones.git
git clone -b main https://github.com/KIDult2226/dux-virtualkeyboard.git
git clone -b main https://github.com/KIDult2226/dux-qt-runtime.git
git clone -b master              https://github.com/quickshell-mirror/quickshell.git
git clone https://github.com/KIDult2226/Network-Indicator.git

# legacy: ClavisShell 1.x, not used by Dux 2.0
git clone -b dms-preview-local https://github.com/KIDult2226/quickshell.git
```

## 说明

- 这些 fork 是本地开发/测试分支，不保证与上游当前 `master`/`main` 可直接合并；上游合并前请先 rebase。
- 请成套更新 niri、Dux 和软键盘：Dock 传递图标位置，niri 对真实窗口做开启动画；重新点按编辑框也需要三方配合。
- 本仓库存放改动索引与打包工具，不提交二进制。GitHub Release 用于分发已验收的包；AUR 只接收安装配方。
- **禁止未授权触发 GitHub Actions CI**：workflow 只有 `workflow_dispatch`；推送后必须用 `gh run list` 确认没有新增 run。
