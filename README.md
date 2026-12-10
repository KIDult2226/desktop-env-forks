# 桌面环境 Fork 与本地改动总览

本仓库汇总本机对桌面环境相关项目的修改：每个项目的目标、已实现内容、验证方式和待办，以及对应 fork 分支和 PR 状态。

- 账号：`KIDult2226`
- 整理日期：2026-12-10
- 范围：niri、Dux Shell、dux-files、dux-qml-common、Quickshell、DankMaterialShell/ICC、Network-Indicator、Strata

## 索引

| 项目 | 上游 | Fork / 分支 | 主题 | 状态 |
| --- | --- | --- | --- | --- |
| niri（触摸 + 动画） | `niri-wm/niri`（原 `YaLTeR/niri`） | `KIDult2226/niri`：`niri-local`、`touch-rebase` | 原生最小化 + Genie、触摸手势、AOSP 开窗/关窗动画 | 已推送；本机安装并运行 |
| Dux Shell | `duxlabs-dev/dux-shell` | `KIDult2226/DankMaterialShell`：`dux-local` | AOSP 启动占位、Dock、触控、手势设置、托盘与网络弹层 | 已推送；本机安装并运行 |
| dux-files | `duxlabs-dev/dux-files` | `KIDult2226/dux-files`：`pr/touch-scroll` | 触控文件浏览器、QML CI | PR #150 open |
| dux-qml-common | `duxlabs-dev/dux-qml-common` | `KIDult2226/dux-qml-common`：`pr/touch-scroll` | 共享 FileBrowser 的触控/鼠标一致性与多选 | PR #81 open |
| Quickshell | `StatIndet/quickshell`（本机基线） | `KIDult2226/quickshell`：`dms-preview-local` | 窗口预览异步缩放与自有纹理 | 已推送；待运行验证 |
| Dux Shell / ICC（DankMaterialShell） | `duxlabs-dev/dux-shell` | `KIDult2226/DankMaterialShell`：`icc-per-output` | 每输出 ICC 色彩配置 + 色温 | PR #3388 已合并 |
| Network-Indicator | `gemb0-0/Network-Indicator` | `KIDult2226/Network-Indicator`：`main` | 进程网速卡片、排序、汉化 | 已推送；本机 DMS 验证 |
| Strata | `lgse/strata` | `KIDult2226/strata` | 主题文件监听、右键菜单释放 | PR #1620/#1621 已合并 |

> `KIDult2226/DankMaterialShell` 的 GitHub parent 现在是 `duxlabs-dev/dux-shell`（仓库名保留了历史名称）。账号下已有这个 fork，GitHub 不允许在同一 fork network 再建一个 `dux-shell` fork，因此 `dux-local` 和 `icc-per-output` 都放在这里。

## 远端分支校验

| 仓库 | 分支 | 远端 HEAD |
| --- | --- | --- |
| `KIDult2226/niri` | `niri-local` | `fc306534` |
| `KIDult2226/niri` | `touch-rebase` | `33077419` |
| `KIDult2226/DankMaterialShell` | `dux-local` | `208c00425` |
| `KIDult2226/dux-files` | `pr/touch-scroll` | `deb063a` |
| `KIDult2226/dux-qml-common` | `pr/touch-scroll` | `2d14b9c` |
| `KIDult2226/quickshell` | `dms-preview-local` | `d74f6a5` |
| `KIDult2226/DankMaterialShell` | `icc-per-output` | `a1919760` |
| `KIDult2226/Network-Indicator` | `main` | `bb15912b`（代码 `7885112` + 文档） |

## niri

Fork：<https://github.com/KIDult2226/niri>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/niri/blob/main/LOCAL_CHANGES.md)

### 目标

让 niri 在触摸屏/二合一设备上可用，并把开窗、关窗、最小化做成从触发点连续过渡的原生动画，而不是均匀缩放或纯淡入。

### 已实现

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

- 已构建并安装 `niri-edge-touch-git 26.04.r389.g33077419-1`；当前运行的 `niri --version` 即 `v26.04-389-g33077419`，与 `touch-rebase` 头一致。
- 仓库内 `egl_export_open_origin_sequence` headless 测试覆盖开窗起点、关窗回到原点、Genie bbox 与 morph 矩形（该系列在 r383 验证过；r389 未重跑 headless 套件）。
- 真实多点触控和 Dux 占位的目视验证仍不完整，见 TODO。

### TODO

- 多 output 下用真实点击验证 Dux 的启动占位；合成指针定位不可靠，目前只做了单 output/手动验证。
- niri 在 `xdg_toplevel` 初始 configure 时通过 IPC 暴露 pending geometry，Dux 才能把占位精确画到目标矩形；当前只能画在点击点/图标矩形。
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

`dux-local`（`208c00425`，相对 `upstream/master` 63 个提交）：

- AOSP 启动占位与 niri 交接：
  - 壳层启动卡片、Dock/抽屉图标起点、多输出目标矩形、Genie QSB：`1b6d6de55`、`879587b06`、`52d5ede75`、`0122130b`、`7400dd30`、`cc892db1`。
  - 写入 niri launch hint、占位遮罩、内容就绪后拆除：`ad1abee3`、`80dccd49`、`636e3deb`、`c80afca2`、`5ab6554c`。
  - 绑定环、先记录 Dock 原点再启动、motion-off/reduceMotion：`458f4c1f`、`21d2df10`、`1e796175`。
  - 输出本地目标矩形与保留指针原点：`be020d0d`、`208c00425`。
- Dock：
  - 放大时按基础长度分配、冻结静止分配、图标中心作为启动原点：`7a90c2e0`、`18442ba8`、`208c00425`。
- 触摸与手势：
  - Dock/托盘长按菜单、共享 500ms 按压时序：`59d499ab`。
  - 托盘下滑展开、阈值提前、逐图标检测：`c1f0e61e`、`f70f6269`、`ccf19f6e`、`c4f9d54e`、`cee63ce9`、`c392ff4e`。
  - 手势 OSD 与设置页、niri 包装配置、i18n、指数量选择：`fa28b738`、`93d2a0b7`、`0cc7a1c3`、`50caf029`、`247906d7`、`b0e57579`、`511131c9`。
  - 返回按钮覆盖层不吞触摸：`4f49e428`。
- 启动器按字母分组并显示常用应用：`ce4b0d12`。
- 托盘菜单按实时屏幕几何定位：`3150c396`。
- 网络弹层逐进程网速与合计：`8cfabbe7`、`10147e7b`；恢复 `DBar.Popouts` 导入：`a24f64e6`。
- 锁屏 Gaze 人脸认证通道：`5a704829`。

### 验证

- 已安装 `dux-shell-local 2.1.0.r448.g208c0042-1`，包内提交即 `208c00425`，DMS 已重启且无新的 QML 错误。
- 启动动画的 QML 曲线有独立测试（`quickshell/tests/aosp-curves.test.mjs`、`compositor-animations.test.mjs`）。
- 真实多 output 点击启动仍未目视验证，见 TODO。

### TODO

- 多 output 下用真实点击验证启动占位与 niri 交接；合成指针在 niri 多 output 下不可靠。
- 63 个提交目前集中在 `dux-local`，尚未拆成上游可评审的 PR；启动动画需要和 niri 侧 patch 成对提交。
- 手势设置页与托盘滑动的边界情况（快速连续滑动、弹出层销毁时的手势）继续补测试。
- `dux-local` 依赖本地 `dux-qml-common`/niri 分支；上游合并后需要改回上游 submodule。

## dux-files

Fork：<https://github.com/KIDult2226/dux-files/tree/pr/touch-scroll>  
PR：<https://github.com/duxlabs-dev/dux-files/pull/150>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/dux-files/blob/master/LOCAL_CHANGES.md)

### 目标

让文件浏览器在触摸屏上正确选中/打开/多选/滚动，并让 QML 测试在 CI 里真正跑起来。

### 已实现

PR #150（9 个提交，head `deb063a`）：

- 升级 `dux-qml-common` 到本轮触控修复。
- `ListingView` 的悬浮/选择覆盖层只响应鼠标，触摸不误触：`0e92f01`。
- `DListView`/`DGridView` 移除 `pressDelay`，触摸点击命中手指所在行：`64bbde6`、`99c7a9c`。
- 背景 band-select MouseArea 保持在 delegate 之上，但行内容按压透传，触摸合成事件拒绝：`4d3d628`。
- QML CI：`run-qml.py` 需要 `dfiles qs`（dux-qt-base），workflow 现在安装预构建运行时并构建 dfiles：`04872c4`、`a38db27`、`a342aef`。
- submodule 升到 `2d14b9c`，修复 review 指出的 grid 多选和双重 toggle：`deb063a`。

已合并的相关 PR：

- #144 `fix(topbar): keep back and forward buttons in compact windows`
- #108 `tabs: keep labels on one line`
- #107 `ipc: accept drags from Ark`

### 验证

- 本机运行 `python3 quickshell/tests/run-qml.py`：logic + 18 个 shell fixture 全 PASS，包括 `interactions`；鼠标/触摸选中、拖拽滚动均有 fixture。
- PR 描述记录同一套 `run-qml.py` 全量通过。
- 本机安装的是 `dux-files-git 2.1.0.r109.gf8998ba-1`（PR 早期提交）；最终 head `deb063a` 尚未重装，以 PR CI 为准。
- PR 的 gate/label 检查通过；`test-qml` 工作流在 fork PR 上等待维护者批准/触发（此前的 QML 全量运行通过）。

### TODO

- 先合并 dux-qml-common#81，再让 #150 的 submodule 指向上游提交（当前指向 fork 内提交）。
- 为 grid 触控多选、长按释放补自动化 fixture。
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
- 为 grid 长按多选和长按释放补 fixture，避免只靠逻辑检查。
- 检查触摸双指/三指手势与 Flickable 的交互是否有回归。

## Quickshell

Fork：<https://github.com/KIDult2226/quickshell/tree/dms-preview-local>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/quickshell/blob/main/LOCAL_CHANGES.md)

### 目标

降低 DMS 窗口预览的开销：缩放和纹理渲染不要阻塞主线程，也不要在每次预览时重新分配。

### 已实现

`dms-preview-local`（`d74f6a5`，1 个提交，7 个文件，+220/-57）：

- `windowpreview` 异步缩放并渲染自有纹理。
- `capture_image`、`window_capture_probe`、`window_preview_cache` 相应调整。
- 新增 `dms-build/CMakeLists.txt` 与 `dms-build/build.sh`，便于单独构建该分支。

基线是 `StatIndet/quickshell`（本机 `clavis-src` 的 origin），不是 `quickshell-mirror/quickshell`；两者提交历史不同。

### 验证

- 未在本机运行验证；当前安装的 `quickshell-git 0.3.2.r11.g9b0f339` 不是该分支。
- 需要 DMS/Quickshell 实际打开窗口预览、多显示器、频繁开关窗口来验证。

### TODO

- 在 DMS 中实测预览缩放、纹理释放和帧率。
- 判断哪些改动可上游到 `quickshell-mirror/quickshell`；`dms-build/` 是本机辅助，不应上游。
- 与上游 `main` 的 17 个提交差异需要 rebase。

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

`main`（代码 `7885112`，1 个功能提交；其后是 `LOCAL_CHANGES.md` 文档提交 `bb15912b`）：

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

## Strata

Fork：<https://github.com/KIDult2226/strata>

本 fork 说明：[LOCAL_CHANGES.md](https://github.com/KIDult2226/strata/blob/main/LOCAL_CHANGES.md)

### 目标

让 Strata 在主题文件变更时自动重新应用，并修复右键菜单的释放竞态。

### 已实现

- #1620 `feat(themes): re-apply a custom theme when its file changes on disk`（已合并）。
- #1621 `fix(context-menu): drop a button release that arrives before any press`（已合并）。

### TODO

- 无遗留本地分支；后续如继续改主题监听，直接在上游 `main` 开分支。

## PR 状态与回复

| PR | 状态 | 处理 |
| --- | --- | --- |
| `duxlabs-dev/dux-qml-common#81` | open | Claude review 指出 grid 缺 `touchSelection`、触摸一次点击 toggle 两次；已在 `2d14b9c` 修复并回帖 |
| `duxlabs-dev/dux-files#150` | open | 依赖 #81；已把 submodule 升到 `2d14b9c`（`deb063a`）并回帖，等待 CI/review |
| `duxlabs-dev/dux-files#144` | merged | 紧凑窗口保留前进/后退按钮 |
| `duxlabs-dev/dux-files#108` | merged | tab 标签单行 |
| `duxlabs-dev/dux-files#107` | merged | 接受从 Ark 拖入 |
| `duxlabs-dev/dux-shell#3388` | merged | per-output ICC + 色温；三轮 review（解析器越界/溢出、gamma 恢复、设置 UI 绑定等）后合并 |
| `duxlabs-dev/dux-docs#145` | merged | ICC/色温文档 |
| `lgse/strata#1620` | merged | 主题文件变化后重新应用 |
| `lgse/strata#1621` | merged | 右键菜单提前 release |

非桌面范围（未列入）：`bnu-Shichuan/SociMata`、`bottlebrushes/antigravity-masking-sidecar`。

## arm64 构建

当前仓库只有文档和外链，**不能编译任何包**。GitHub 公开仓库可以用 `ubuntu-24.04-arm`（4 vCPU/16 GB，公开仓库免费），但要做“一次 workflow 编译全部”，还需要源码 pin、每个项目的 build 脚本/PKGBUILD 和矩阵 workflow。设计与限制见 [BUILD-ARM64.md](BUILD-ARM64.md)。

## 复现

```bash
git clone -b niri-local     https://github.com/KIDult2226/niri.git
git clone -b touch-rebase   https://github.com/KIDult2226/niri.git
git clone -b dux-local      https://github.com/KIDult2226/DankMaterialShell.git
git clone -b pr/touch-scroll https://github.com/KIDult2226/dux-files.git
git clone -b pr/touch-scroll https://github.com/KIDult2226/dux-qml-common.git
git clone -b dms-preview-local https://github.com/KIDult2226/quickshell.git
git clone -b icc-per-output https://github.com/KIDult2226/DankMaterialShell.git
git clone https://github.com/KIDult2226/Network-Indicator.git
```

## 说明

- 这些 fork 是本地开发/测试分支，不保证与上游当前 `master`/`main` 可直接合并；上游合并前请先 rebase。
- niri/Dux 的启动动画是成对改动：Dux 负责画占位，niri 负责按 launch hint 跳过 open 动画并淡入真实窗口；只更新其中一侧会出现空白或跳变。
- 本仓库只记录改动，不包含构建产物；安装包和 AUR 目录仍在各项目本机目录中。
