# 集成主线：desktop stack

## 结论

niri、Dux、dux-files 是不同 Git 仓库，**不能真的共享一个 `main` 分支**。用本仓库 `desktop-env-forks:main` 作为唯一集成主线：

- `stacks/desktop.json` 固定每个组件的 repo + commit。
- 组件代码在各自 `integration/desktop` 分支。
- 集成 PR 只改 `stacks/desktop.json` 的 pin；不改组件源码。
- `build-all` 默认按 stack 同时编 x86_64 和 aarch64。指定 `project` 可只构建一个包，不产生整栈归档。

## 分工（2026-12-13）

| 工作流 | Session | 职责 | 不做什么 |
| --- | --- | --- | --- |
| INTEG | `01a25b84`（当前） | stack/`main`、build-all x86/arm64、pin、PR 统合、合并决策 | 不再让组件 session 改 stack |
| niri / Smithay | `01a25dd8` | HDR、合成器手势、拖动与编辑焦点 IPC | 不碰 stack/build-all/Dux |
| Dux | `01a25893` | Shell、Fcitx5、虚拟键盘、Zones、Dock 和动效 | 不改合成器或整合清单 |
| Files | `01a244af` | 公共控件与 Files 的输入混用、PR #81/#150 | 不碰 niri/Dux build |
| Network | `01a1801e` | networkIndicator 插件 | 不碰 stack |
| CSD | `01a2644e` | 主题与标题栏兼容性 | 不给 kitty 强开 SSD |
| Y900 | `01a265ba` | 设备、内核、面板、驱动和实机验收 | 不把设备镜像混入桌面构建 |
| ARCHIVE | `01a25a6a` / `01a25e38` / `01a25d8f` / `01a25e3a` / `01a25d84-fc08` | 已并入 LAUNCH/HDR/INTEG 或已完成 | 待命 |

“合并”是职责/分支层面的合并，不是 transcript 合并。组件 owner 只推自己的分支并报告 SHA；只有 INTEG 更新 stack/pin、实现 build-all、触发构建。

## 当前基线（2026-12-15）

| 组件 | 仓库 | 分支 | commit | 说明 |
| --- | --- | --- | --- | --- |
| Smithay HDR | `KIDult2226/smithay` | `integration/desktop` | `d57eae7483426a9876285b26b20365ffa2562f47` | 对齐 `18f064c3`；矩形 winit 输出的触摸按下和松开均按实际高度换算 |
| niri | `KIDult2226/niri` | `integration/desktop` | `6674ab0838ac640f640187bf39f8786be875724c` | 延迟开窗原点、手势取消、重触编辑框、按实际输出状态切换 HDR |
| Dux Shell | `KIDult2226/DankMaterialShell` | `integration/desktop` / `dux-local` | `19f9b9dd1772633755bdf06c702f1db3a62ff63f` | 基于 `upstream/master 283fad488`；Dock 等待环与真实窗口交接；qml `15bd0f47`、qtbase `5045e5a8` |
| dux-qml-common | `KIDult2226/dux-qml-common` | `integration/desktop` | `15bd0f474e1327b32df2990931d3b41f85f62e2f` | 基于 `duxlabs-dev/dux-qml-common:master 91d45a6`；文件行不再重复反馈；保留 `2d14b9c` 为祖先 |
| dux-files | `KIDult2226/dux-files` | `integration/desktop` | `9c5087d3c5161aff9332e53e7c9387e3c0f7234b` | 基于 `upstream/master 7668f1d`；与 Dux 共享文件行，`pr/touch-scroll` 仍为 `deb063a` |
| dux-qt-base | `duxlabs-dev/dux-qt-base` | `master` | `5045e5a8ee53384369b27058ae8e10f7836376bd` | Dux 与 Files 的 `libdux-qt-base.so` 提供者 |
| Quickshell | `quickshell-mirror/quickshell` | `master` | `9b0f339b19057f4731bf3b48293307d7ef241671` | Dux Shell 2.0 实际使用；本机已装 `0.3.2.r11.g9b0f339` |
| Network-Indicator | `KIDult2226/Network-Indicator` | `main` | `874f572f49ae7c81ecab9f3a18bfc995b39ba153` | 上下行独立宽度，另行安装，不是矩阵包 |
| dux-plugin-zones | `KIDult2226/dux-zones` | `integration/desktop` | `ef1a594ac52563af3337007ccca407123b03cfd2` | `duxZones`：跨屏预览跟随目标屏，取消不吸附 |
| dux-plugin-virtualkeyboard | `KIDult2226/dux-virtualkeyboard` | `integration/desktop` | `5674f038142a35bef9c81b497bdeda449afdbd92` | `virtualKeyboard`：拖离停靠时保持松手落点，收起可中断切换，区分保护套与在线键盘 |

### Quickshell 修正

`KIDult2226/quickshell` 的 `dms-preview-local d74f6a5` 是旧版 **ClavisShell 1.x** fork（CMake `project(ClavisShell)`、`Clavis.WindowPreview`），不是 Dux Shell 2.0 的运行时。stack 和 `build/manifest.json` 的可用构建源都已改为 `quickshell-mirror/quickshell:master 9b0f339`；Clavis fork 仅作为 legacy 记录，不得再用 `packages/quickshell/PKGBUILD.in` 编译。

### niri 上游对齐取舍

- 采用 `niri-wm/niri:main 7aa0d0ea` 的触屏手势实现。
- 保留 `OpenMorph` 开窗/关窗动画和 HDR 支持。
- 移除旧的 `TouchResizeGrab` 路径，避免与上游手势仲裁重复。
- 修复 `minimize_capture`、`hdr.frag`、`niri-ipc::Output`；Smithay 和 `smithay-drm-extras` 均使用公开 git rev `d57eae74`，不使用本地路径。
- `NIRI_HALF_RES_LIVE_BLUR=0` 和 `1` 分别通过 45 项渲染、转屏和动画测试，各 3 项忽略。新增用例在 2.5 倍缩放的奇数尺寸画面连续截图，检查移动色块、模糊边界及两侧颜色。

## 一套桌面，两类输入随时交替

- niri 保留 HDR Phase 3、OpenMorph 与触屏手势。窗口拖动先更新布局，再发 `InteractiveMove.end`。取消发 `cancel`，窗口被销毁以 `WindowClosed` 收尾。Zones 按窗口和目标屏清理，不把取消当成松手。
- 使用 Fcitx5 的 Wayland 输入法服务。应用通过 text-input-v3 激活编辑时，niri 的 `TextInputActiveChanged` 只带 `active`，没有文本、坐标或窗口 ID。Dux 断流或锁屏会清空编辑状态，不重放旧输入。无需先打开键盘接管 Fcitx5 的候选面板。
- 物理键盘只影响自动弹出，不切换桌面布局，不禁用触摸或手动呼出。普通窗口聚焦不算编辑。未使用该协议的应用不能保证自动唤起。
- 在隔离的 x86_64 Wayland 会话中，用 GTK 4 输入框、Fcitx5、niri 和 Dux 验证首次弹出与失焦收起。悬浮键盘由独立输入区域接收拖动，拖动后按键仍写入 GTK，区域外的按钮仍可点击；不是 Y900 实机验收。
- 在 Y900 的隔离 Wayland 会话中，用原生 niri、Dux、Fcitx5 和 GTK 输入框复验。磁吸键盘保持注册时，回放断开、接回与同名第二键盘，自动弹出、收起、手动保留和失焦通过。只回放连接状态，不代表实物插拔验收。`virtualKeyboard rescanKeyboards` 在启动完成后调用；开机探测不需要这个调用。
- Y900 上开启“自动弹出时停靠底部”后，GTK 对话框连同确认按钮位于键盘上方，手动打开仍可悬浮。在同一输入框内，用合成指针点击 WeTypeX 语言按钮、下一页、上一页、首选词再切回英文，GTK 实收 `你好ab`。验证使用平板原生图形和输入法进程，不是手指触控测试。
- 手动收起后，配套的 niri 会在同一编辑框重触时发送 `TextInputRetapped`。隔离 GTK 会话验证了分离数字行、Shift、触摸重开、三次指针重开和焦点保持。键盘表面的触摸不会被当成编辑框重触。
- Y900 日常桌面，DSI 2.5 倍缩放，磁吸键盘连接。通过 NVT 触点回放和 uinput 鼠标在 GTK 编辑器输入、拖离停靠、缩放、收起和反向重开。两种输入松开手柄后坐标均未偏移。常规弹出、收起、分离、合并和数字页都有可见过渡；减弱动效时均无中间帧。不是手指实测或满帧证明。
- Files 的触摸回归覆盖列表、网格、分栏、长按和混用。保留被动触摸处理，让分栏内的列表也能接管滑动。23 套 QML 测试通过；多屏拖放与触笔仍需实物验收。
- Y900 的 Adreno 830 在隔离 Wayland 会话中运行 Dux，模拟 65 ms 触摸按压。在省电档，控制中心未预热时，首帧在按下后约 248 ms 出现；预热后两次约 51 和 56 ms。测的是虚拟输出的呈现时间，不能当作面板响应时间；动画过程中仍观察到长帧间隔。
- Y900 原生包、隔离 Wayland 合成触点：Dock 间隙轻点 110 ms、长按 1.14 s 均不进入编辑；连续 16 次短点触发 16 次启动。图标长按菜单、显式编辑、拖动排序、滑出取消和鼠标右键分别验证。
- Dock 不画覆盖工作区的占位卡。等待提示最多 10 秒，匹配图标位置的时限单独为 30 秒。隔离会话中，6.5 秒和 12 秒延迟启动都能保留 Dock 空间；12 秒用例由无启动环境变量的驻留进程创建窗口，移除启动提示的反例未能从图标位置开窗。该验证不是物理屏幕帧率测试。

### 转屏验收

- Dux 只在用户开启自动旋转后监听方向。niri 在输出变换时绘制过渡，不依赖平板模式；手动改变方向也走同一路径。打开“减少动态效果”不关闭方向检测。
- 隔离会话验证了 `reduceMotion` 开关、生成的 KDL 和横竖屏实际画面。EGL 回读覆盖 90°、180°、270°、反转、分数缩放、锁屏与录屏遮挡。
- Y900 实机内屏为 3840×2560、120 Hz，VRR 关闭。冷启动后能读到 ICM4X6XA 加速度；注入方向事件和测试触点时，Qt 在四个方向都收到正确位置。仍需实测物理转动中的触笔、软键盘、HDR 和外接屏。面板刷新率不代表每帧内容都更新。

### 参考实现与取舍

- [Denial 触摸抓取](https://github.com/denialwm/denial/blob/b71fe87a53f8fdc8cec63164e7ea28a9a3faf182/compositor/core/src/touch_grab.rs) 和 [按键手势](https://github.com/denialwm/denial/blob/b71fe87a53f8fdc8cec63164e7ea28a9a3faf182/packages/denial_sdk/lib/src/input/touch_key_gesture.dart)：抓取、取消与释放成对处理，不在取消后补点击。
- [Denial Mobile 多屏](https://github.com/denialwm/denial/blob/b71fe87a53f8fdc8cec63164e7ea28a9a3faf182/docs/PHONE_AND_MONITOR.md)：采纳按输出计算几何和工作区，不采用两套壳层。自动旋转只选活动的 DSI/eDP/LVDS 面板，不回落到外接屏。
- [Droidloom](https://github.com/denialwm/droidloom/tree/fbf986d5a8da99b25e351c448502ca6926e9b5a8)：使用宿主的 Wayland 窗口和编辑协议，不给 Android 应用另加包名规则，也不引入预览仓库。
- [linux-perpetua 设备清单](https://github.com/denialwm/linux-perpetua/blob/0c4e7e76fc3d54fdea38b6994f89443a24aa73b8/devices/README)：通用用户态和设备启动链分开。TB373FU 不是 Y900，不能借用其内核、设备树或启动镜像。

## SSD 融合修复与自动规则

- niri:`9c75aef3` 修复 SSD 标题栏纹理缓存复用旧 location 的问题;滚动/移动窗口时标题栏现在跟随 tile,不再与窗口各滚各的。标题栏按 effective border 内缩并与 client 同宽;client 顶部圆角置零,bar 顶部圆角保留,底部圆角由 client 负责。背景效果区域扩到 bar,resize 期间也持续绘制 bar;按钮增加 hover/press 外框和 pointer cursor。
- Dux:`c71b3094` 保留 SSD rule 生成器但清空 CSD-free allowlist;kitty 不再自动获得 SSD。
- 默认使用应用自己的标题栏。SSD 的圆角、透明度和过渡仍需真机验收，不作为输入混用或分区的前提。

## 一次编译

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both -f project=all
```

[双架构构建 49079612934](https://github.com/KIDult2226/desktop-env-forks/actions/runs/49079612934)（`8c0686b997`）已完成 7 个包 × `x86_64`/`aarch64`。独立 artifact 与 `desktop-stack-bundle`（分架构目录、`stack.json`、`SHA256SUMS`）不等同于发布，见[版本核对和分发流程](BUILD-ARM64.md)。**构建、重跑和对外发布均需各自授权。**

## PR / CI 规则

- 组件源码 PR：各自上游仓库；`dux-files#150`/`dux-qml-common#81` 保持现状。
- 集成 PR：只改本仓库 `stacks/desktop.json`，从 `stack/desktop-YYYY-MM-DD` PR 到 `desktop-env-forks:main`。
- 绝对禁止未授权触发 GitHub Actions CI；workflow 只有 `workflow_dispatch`，推送文档/配置不应产生 run。
