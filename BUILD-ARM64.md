# x86_64 / aarch64 构建（GitHub Actions）

## 状态

仅允许 `workflow_dispatch`，推送不启动构建。[首次五包运行 48535128190](https://github.com/KIDult2226/desktop-env-forks/actions/runs/48535128190) 中，x86_64 的 niri、Dux、Files 成功；两个 Qt 项目缺 `cpptrace`，ARM 镜像下载在 TLS 阶段失败。已补依赖并改用签名校验的 HTTPS 镜像。修复后的七包矩阵未在 GitHub 重跑。

## 集成 stack 一次构建

以 [`stacks/desktop.json`](stacks/desktop.json) 为准。Smithay 是 niri 的 Cargo 依赖，公共 QML 随 Dux 与 Files 打包，不单独产包。先验证本地 x86_64，只有得到明确许可后才手动执行：

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both
```

`arch=both` 会为 7 个包各编 `x86_64` + `aarch64`，独立 artifact，另有 `desktop-stack-bundle`。x86 使用 `archlinux:base`，arm64 使用 Arch Linux ARM rootfs；仍然只在你明确说 run 时触发。

## 产物

每个 matrix 项产出 Arch 包（`*.pkg.tar.zst`），作为独立 artifact 上传：

| 项目 | 包名 | 运行时依赖 |
| --- | --- | --- |
| niri | `niri-dux-touch` | 提供 `niri`，含触摸、HDR、旋转动画 |
| dux-qt-base | `dux-qt-base-git` | Qt6、Wayland |
| dux-shell | `dux-shell-touch` | `libdux-qt-base.so`、`qt6-declarative`、`accountsservice`、`dgop`，提供 `dux-shell` 和 `dms-shell` |
| dux-files | `dux-files-touch` | `libdux-qt-base.so`、`qt6-declarative`，提供 `dux-files` 和 `dfiles` |
| quickshell | `quickshell-git` | Qt6、Wayland |
| dux-plugin-zones | `dux-plugin-zones` | `dms-shell`、`niri`、`bash` |
| dux-plugin-virtualkeyboard | `dux-plugin-virtualkeyboard` | `dms-shell`、`systemd`、`fcitx5`；`ydotool` 仅作旧版后备 |

每个包单独上传；`desktop-stack-bundle` 还提供 `desktop-stack-<arch>.tar.gz`，包含 `stack.json`、各架构包目录和 `SHA256SUMS`。解压后先在根目录执行 `sha256sum -c SHA256SUMS`。按架构选取包，不要跨架构混装。校验和用于检测损坏，不是发布签名。

集成包使用不同于发行版的名称，避免 `pacman -Syu` 把定制版替换成上游版。程序命令仍是 `niri`、`dms`、`dfiles`。联网并核对校验文件后，一次性把同一目录的七个包交给 `pacman -U`，让它在同一事务内处理依赖和冲突。遇到移除其他软件或阻断依赖的提示先停下核对，不要强制覆盖。Dux、Files 使用 `dux-qt-base-git` 提供的 LGPL 共享库，独立 `quickshell-git` 不替代它。插件安装到 `/etc/xdg/quickshell/dms-plugins/{duxZones,virtualKeyboard}/`，从 Dux 启用；已有同 ID 用户副本时先检查加载路径。

在 Dux 触摸手势设置中按需启用转屏。需要 `iio-sensor-proxy`、`jq` 与 niri 会话中的 `niri-rotate.service`。只有唯一活动内屏才会旋转；有多块内屏时用服务环境变量 `NIRI_ROTATE_OUTPUT` 指定，`NIRI_ROTATE_OFFSET` 只接受 0/90/180/270。安装不会替用户启动服务。

转屏动画由配套的 niri 绘制，默认 380 ms。Dux 的“减少动态效果”只取消过渡，不锁定方向；单独配置 niri 时可用 `animations { screen-rotation { off; }; }`。使用旧版 niri 时不要手工添加该节点。Y900 需先确认 `monitor-sensor --accel` 能在四个方向稳定输出正确读数，不能直接套用其他设备的偏移量。

## 工作方式

- runner：x86_64 用 `ubuntu-24.04` + `archlinux:base`；aarch64 用 `ubuntu-24.04-arm` + Arch Linux ARM rootfs。
- 两者都在 Arch 容器内用 `makepkg` 构建，产物链接 Arch 的库，而不是 Ubuntu 的库。
- ARM 构建先获取官方分离签名，按签名哈希缓存 rootfs，每次都用固定版本、校验 SHA-256 的 Arch Linux ARM 密钥验签。验签成功后才导入 Docker。两个架构统一输出 `.pkg.tar.zst`。
- `makepkg --nodeps --cleanbuild --nocheck` 不在构建容器安装其他矩阵包；构建依赖由 `packages/<name>/deps` 显式安装，运行时依赖写到包元数据。

## 目录

```
.github/workflows/build-all.yml     手动触发的 stack matrix workflow
.github/workflows/build-arm64.yml   旧版单架构 workflow
.github/actions/archlinuxarm/       两个工作流共用的镜像验签与导入步骤
stacks/desktop.json                 集成基线 commit pins
build/manifest.json                 upstream/local 的 repo+ref 映射
build/matrix.py                     生成 matrix JSON
build/makepkg-in-arch.sh            Arch ARM 容器内构建入口
packages/niri/PKGBUILD.in
packages/dux-qt-base/PKGBUILD.in
packages/dux-shell/PKGBUILD.in
packages/dux-files/PKGBUILD.in
packages/quickshell/PKGBUILD.in
packages/dux-plugin-zones/PKGBUILD.in
packages/dux-plugin-virtualkeyboard/PKGBUILD.in
packages/*/deps                     每个项目的构建依赖
```

PKGBUILD 里的 `@SRC_URL@`、`@SRC_REF@`、`@SRC_KIND@`、`@QML_URL@`、`@QML_COMMIT@` 由 workflow 根据 matrix 替换。`dux-shell`/`dux-files` 的 `prepare()` 会把 fork 分支里可能存在的 `file://` submodule URL 改回公开 URL。

## 切换到本地改动

旧 `build-arm64.yml` 使用 `build/manifest.json` 的两套来源，仅覆盖五个基础包。要包含插件和固定提交，使用 `build-all.yml`。

- `upstream`：`niri-wm/niri` main、`duxlabs-dev/dux-shell` master 等。
- `local`：`KIDult2226/niri`/`dux-files`/`dux-qml-common` 的 `integration/desktop`、`KIDult2226/DankMaterialShell` `integration/desktop`；Quickshell 的 `local` 也指 `quickshell-mirror/quickshell:master`。

改 `manifest.json` 里的 repo/ref 即可，不需要改 workflow 或 PKGBUILD。local 模式下 `dux-qml-common` 的 submodule URL 会指向 `KIDult2226/dux-qml-common`。`KIDult2226/quickshell` 的 `dms-preview-local` 是 legacy ClavisShell 1.x，不能用于 Dux Shell 2.0。

## 已知限制

- ARM 的 Docker 导入、镜像内完整编译、打包上传及目标板运行仍需验证。桌面包不提供 Y900 内核、固件、设备树或 Android 容器。
- Quickshell 和 dux-qt-base 必须针对目标架构的 Qt 版本构建；Dux、Files 与插件也需在该运行时实测。
- 14 GB 磁盘对 Qt6 + Rust 全量构建偏紧；workflow 已清理 pacman 缓存，仍需观察。
- 没有自动发布 Release；需要时在 workflow 里加 `gh release upload`，或手动下载 artifact。
