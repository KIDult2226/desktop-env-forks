# x86_64 / aarch64 构建（GitHub Actions）

## 状态

仅允许 `workflow_dispatch`，推送不启动构建。[双架构运行 49079612934](https://github.com/KIDult2226/desktop-env-forks/actions/runs/49079612934)（`8c0686b997`）已完成 14/14 项原生构建和打包。[对应的总包](https://github.com/KIDult2226/desktop-env-forks/actions/runs/49079612934/artifacts/16662001888) 是临时 Actions artifact，不是 Release。校验下载的原始 artifact ZIP 时，SHA-256 为 `f0beba62bd3522cef72bd3693f9f1a5f135db3ddc1f5e61c94255e0aaf4d154f`，不是解压后 `.tar.gz` 的摘要。

该次运行的 `dux-shell-touch` 包版本是 `2.1.0.r6145.g881ee46b-1`。由于 fork 缺少上游 2.x tag，两个架构的 `dms version` 均误报 `v1.5.0-2049-g881ee46bf`；`go version -m /usr/bin/dms` 中的 `vcs.revision` 均为 `881ee46bf8c496d466ea31514e2ac26ac4b3efd3`，`vcs.modified=false`。后续集成包从包版本生成 Dux 的 Git 版本号，不再依赖 fork 的 tag。

当前栈的 Dock 在图标上反馈按压和冷启动，应用就绪后由 niri 展开真实窗口。软键盘支持分离数字行、拖动和同一编辑框重触唤起。请同时更新 niri、Dux 和插件并重新登录；历史产物不包含这些改动。

软键盘的 Fcitx5 选词和翻页从 Dux `bf7f0f6d` 与 virtualKeyboard `0b59d43e` 起可用。安装后在插件设置里按需开启“自动弹出时停靠底部”和“用 Shift 切换中英文”；两项默认关闭，不改变已有悬浮偏好。

历史故障：[48535128190](https://github.com/KIDult2226/desktop-env-forks/actions/runs/48535128190) 缺 `cpptrace`、ARM rootfs 下载 TLS 失败；[49077636604](https://github.com/KIDult2226/desktop-env-forks/actions/runs/49077636604) 缺 `jemalloc`、ARM pacman 下载沙箱无法启用 Landlock。这两次都没有完整的双架构总包。

## 集成 stack 一次构建

以 [`stacks/desktop.json`](stacks/desktop.json) 为准。Smithay 是 niri 的 Cargo 依赖，公共 QML 随 Dux 与 Files 打包，不单独产包。先验证本地 x86_64，只有得到明确许可后才手动执行：

```bash
gh workflow run build-all.yml -f stack=desktop -f arch=both -f project=all
```

`project=all`（默认）和 `arch=both` 为 7 个包各编 `x86_64` + `aarch64`，同时生成 `desktop-stack-bundle`。x86 使用 `archlinux:base`，arm64 使用 Arch Linux ARM rootfs。

只更新一个包时可选择组件名，如 `project=niri` 和 `arch=arm64`。先用 `python3 build/matrix.py --stack desktop --project niri --arch arm64` 在本地查看锁定提交和架构，不启动构建。单包只生成对应的 `package-niri-aarch64` 等产物，不提供可发布的整栈归档。Smithay 和公共 QML 不单独打包。改动涉及跨组件协议时应一起更新相关包。单包也须单独授权才可运行。

## 产物

每个 matrix 项产出 Arch 包（`*.pkg.tar.zst`），作为独立 artifact 上传：

| 项目 | 包名 | 运行时依赖 |
| --- | --- | --- |
| niri | `niri-dux-touch` | 提供 `niri`，含触摸、HDR、旋转动画 |
| dux-qt-runtime | `dux-qt-runtime-git` | Qt6、Wayland；提供 `libdux-qt-runtime.so` |
| dux-shell | `dux-shell-touch` | `libdux-qt-runtime.so`、`qt6-declarative`、`accountsservice`、`dgop`，提供 `dux-shell` 和 `dms-shell` |
| dux-files | `dux-files-touch` | `libdux-qt-runtime.so`、`qt6-declarative`，提供 `dux-files` 和 `dfiles` |
| quickshell | `quickshell-git` | Qt6、Wayland、`jemalloc`、`cpptrace`、Mesa、libglvnd |
| dux-plugin-zones | `dux-plugin-zones` | `dms-shell`、`niri`、`bash` |
| dux-plugin-virtualkeyboard | `dux-plugin-virtualkeyboard` | `dms-shell`、`systemd`、`fcitx5`；`ydotool` 仅作旧版后备 |

每个包单独上传；`desktop-stack-bundle` 还提供 `desktop-stack-<arch>.tar.gz`，包含 `stack.json`、各架构包目录和 `SHA256SUMS`。解压后先在根目录执行 `sha256sum -c SHA256SUMS`。按架构选取包，不要跨架构混装。校验和用于检测损坏，不是发布签名。

集成包使用不同于发行版的名称，避免 `pacman -Syu` 把定制版替换成上游版。程序命令仍是 `niri`、`dms`、`dfiles`。联网并核对校验文件后，一次性把同一目录的七个包交给 `pacman -U`，让它在同一事务内处理依赖和冲突。遇到移除其他软件或阻断依赖的提示先停下核对，不要强制覆盖。Dux、Files 使用 `dux-qt-runtime-git` 提供的 LGPL 共享库，独立 `quickshell-git` 不替代它。插件安装到 `/etc/xdg/quickshell/dms-plugins/{duxZones,virtualKeyboard}/`，从 Dux 启用；已有同 ID 用户副本时先检查加载路径。

在 Dux 触摸手势设置中按需启用转屏。需要 `iio-sensor-proxy`、`jq` 与 niri 会话中的 `niri-rotate.service`。只有唯一活动内屏才会旋转；有多块内屏时用服务环境变量 `NIRI_ROTATE_OUTPUT` 指定，`NIRI_ROTATE_OFFSET` 只接受 0/90/180/270。安装不会替用户启动服务。

转屏动画由配套的 niri 绘制，默认 380 ms。Dux 的“减少动态效果”只取消过渡，不锁定方向；单独配置 niri 时可用 `animations { screen-rotation { off; }; }`。使用旧版 niri 时不要手工添加该节点。Y900 需先确认 `monitor-sensor --accel` 能在四个方向稳定输出正确读数，不能直接套用其他设备的偏移量。

### 控制中心首次打开

从 Dux `018a8edb` 起，触屏用户可在 `dms.service` 的 `[Service]` 段添加 `Environment=DMS_WARM_CONTROL_CENTER=1`，下次启动 Shell 时生效。这样会在后台准备一个控制中心，首次轻触时不用现场加载。代价是关闭后仍占用一部分内存；删除这行即可恢复默认的按需加载。无需更改鼠标、实体键盘或桌面模式。

### 实时模糊

从 niri `4e8da863` 起，在合成器启动前设置 `NIRI_HALF_RES_LIVE_BLUR=1` 可减少高分屏的实时模糊开销。仅作用于 `xray false`、至少 3 次采样、`offset` 不低于 1、宽高均不少于 8 物理像素的模糊区域。窗口和文字保持原分辨率，背景细纹可能略有差异。取消这个环境变量，在下次启动时恢复原效果。上面的历史构建 `49079612934` 不含该功能。

## 工作方式

- runner：x86_64 用 `ubuntu-24.04` + `archlinux:base`；aarch64 用 `ubuntu-24.04-arm` + Arch Linux ARM rootfs。
- 两者都在 Arch 容器内用 `makepkg` 构建，产物链接 Arch 的库，而不是 Ubuntu 的库。
- ARM 构建先获取官方分离签名，按签名哈希缓存 rootfs，每次都用固定版本、校验 SHA-256 的 Arch Linux ARM 密钥验签。验签成功后才导入 Docker。两个架构统一输出 `.pkg.tar.zst`。
- 仅 ARM 构建容器的依赖安装使用 pacman `--disable-sandbox-filesystem`，保留 `alpm` 下载用户、系统调用过滤和软件包验签。不改宿主机或目标板的沙箱配置。
- `makepkg --nodeps --cleanbuild --nocheck` 不在构建容器安装其他矩阵包；构建依赖由 `packages/<name>/deps` 显式安装，运行时依赖写到包元数据。

## 目录

```
.github/workflows/build-all.yml     手动触发的 stack matrix workflow
.github/workflows/build-arm64.yml   旧版单架构 workflow
.github/actions/archlinuxarm/       两个工作流共用的镜像验签与导入步骤
stacks/desktop.json                 集成基线 commit pins
build/manifest.json                 upstream/local 的 repo+ref 映射
build/matrix.py                     生成 matrix JSON
build/makepkg-in-arch.sh            两个架构的容器内构建入口
build/stage-release.py              校验产物、准备离线包及可选签名仓库
build/aur/                          AUR 二进制配方模板及配方许可证
packages/niri/PKGBUILD.in
packages/dux-qt-runtime/PKGBUILD.in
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
- `local`：`KIDult2226/niri`/`dux-files`/`dux-qml-common` 的 `main`、`KIDult2226/DankMaterialShell` `main`；Quickshell 的 `local` 也指 `quickshell-mirror/quickshell:master`。

改 `manifest.json` 里的 repo/ref 即可，不需要改 workflow 或 PKGBUILD。local 模式下 `dux-qml-common` 的 submodule URL 会指向 `KIDult2226/dux-qml-common`。`KIDult2226/quickshell` 的 `dms-preview-local` 是 legacy ClavisShell 1.x，不能用于 Dux Shell 2.0。

## 已知限制

- 原生构建通过不等于目标板图形会话可用。桌面包不提供 Y900 内核、固件、设备树或 Android 容器。
- Quickshell 和 dux-qt-runtime 必须针对目标架构的 Qt 版本构建；Dux、Files 与插件也需在该运行时实测。
- 14 GB 磁盘对 Qt6 + Rust 全量构建偏紧；workflow 已清理 pacman 缓存，仍需观察。
- GitHub Actions `build-all.yml` 传入 `release_tag` 会在构建成功后创建/更新 Release 并生成 `y900.db`；`publish-pacman-repo.yml` 可为已有 Release 重建 `y900.db`。当前仓库数据库未签名，板端使用 `SigLevel = Optional TrustAll`；若要 `Required` 签名需另配签名密钥。

## GitHub Actions 直接编译发布与板端免构建更新

```bash
# 编译整个 stack 并自动发布到新 tag（在 Actions 内生成 y900.db）
gh workflow run build-all.yml -R KIDult2226/desktop-env-forks \
  -f stack=desktop -f arch=both -f project=all -f release_tag=desktop-2026.12.19.1

# 只针对已有 release 重建 y900.db（不编译）
gh workflow run publish-pacman-repo.yml -R KIDult2226/desktop-env-forks \
  -f tag=desktop-2026.12.18.1
```

板端 `/etc/pacman.conf`（在 `[core]` 前）：

```ini
[y900]
SigLevel = Optional TrustAll
Server = https://github.com/KIDult2226/desktop-env-forks/releases/latest/download
```

```bash
sudo pacman -Sy
yay -Sy
yay -S niri-dux-touch dux-shell-touch dux-files-touch quickshell-git \
  dux-qt-runtime-git dux-plugin-zones dux-plugin-virtualkeyboard
```

`yay -S` 只下载 release 里的预编译 `.pkg.tar.zst` 并用 pacman 安装，不在板端或主机构建源码（Y900 平板只安装预编译包和抓日志，绝不编译）。合并包 `niri-dux-desktop-bin` 的 PKGBUILD 只在每次发布时由 `build/stage-release.py` 生成到输出目录的 `aur/` 中。

## 验收、分发与更新

只使用已核对 `headSha`、`workflow_dispatch`、工作流和 `conclusion=success` 的运行。切到与该次运行相同的 stack。校验值随压缩包传输，只能检错，不能代替对运行来源的核对。主机使用 Arch 的 `pacman`、`makepkg`、`repo-add`、`bsdtar`、Python ≥ 3.11 及 GnuPG；不以 root 运行。

```bash
gh run download "$RUN_ID" -R KIDult2226/desktop-env-forks -n desktop-stack-bundle -D download
mkdir bundle
bsdtar -xf download/desktop-stack-both.tar.gz -C bundle
python3 build/stage-release.py bundle first-install --version "$VERSION" --arch aarch64
```

`VERSION` 使用递增的数字版本，例如 `2026.12.13.1`。脚本比对 `stack.json`、每个包的 SHA-256、文件名和内部包名、目标架构、版本里的源码提交；默认要求两个架构的版本一致。输出必须是新目录。单独指定 `aarch64` 只准备板端文件，不生成 ARM-only AUR 配方。

首次串口传 `first-install/assets/` 的全部文件到平板上的空目录；两端核对清单摘要，板端进入该目录执行 `sha256sum -c SHA256SUMS`，然后 `pacman -Up ./*-aarch64.pkg.tar.zst` 先预览事务。桌面包不含发行版依赖，不能用 `--nodeps` 安装；先解决网络、时钟、签名和依赖，避免混合新旧 ABI。确认内核、固件及其他软件不会被意外替换后才执行 `sudo pacman -U ./*-aarch64.pkg.tar.zst`。从本地非 root 图形用户会话使用 `niri-session` 和 `dms.service`，不要从串口 root shell 启动桌面。不要把其他电脑的输出名称、用户配置或硬件固件打进公开包。

Y900 的旧 rootfs 与滚动源可能跨越 OpenSSL、systemd 主版本。`-Up` 成功只说明元数据可解析，不能证明动态库兼容。例如 Qt 6.12.1 的 Core、Network 需要 `libcrypto.so.4`，Qt TLS 插件还需要 `libssl.so.4`；只有 OpenSSL 3 的旧镜像即使满足包名 `openssl` 也无法载入。不要跨主版本做软链接。先在可回滚的 rootfs 副本中验证完整升级方案，复核 `linux-aarch64`、`linux-firmware-*`、`mkinitcpio` 及板级文件的归属，不要在唯一可启动系统上混装新旧库或直接执行全量更新。

### 实机通过后，签名并准备发布

```bash
python3 build/stage-release.py bundle release --version "$VERSION" --key "$SIGNING_FINGERPRINT"
```

只在发布主机上使用受保护的包签名私钥。`--key` 传完整指纹，省略它不会生成 pacman 数据库。脚本只生成本地文件，不创建 tag、不推送、不发布。确认批准发布后才把 `release/assets/` 里的普通文件作为同一个稳定 GitHub Release 的附件，tag 必须为 `desktop-$VERSION`。保留旧版，禁止覆盖同版本；重编并替换同一提交的二进制时还应递增 Arch 包版本或 pkgrel。正式发布需保留对应源码及许可声明。

**pacman 渠道（推荐，迁移准备中）**：先从独立可信渠道核对签名公钥完整指纹，确认后用 `pacman-key --add` 和 `pacman-key --lsign-key` 本地信任。正式计划发布到 [`KIDult2226/dux-kidult226-pacman`](https://github.com/KIDult2226/dux-kidult226-pacman)（通用仓库，按架构为 `[dux-aarch64]` 或 `[dux-x86_64]`）；该仓库与迁移工具正式上线前继续使用现有 `[y900]` 源，不要手工切换。不要关闭验签。

```ini
[dux-aarch64]
SigLevel = Required TrustedOnly
Server = https://github.com/KIDult2226/dux-kidult226-pacman/releases/latest/download
```

`sudo pacman -Syu` 会按包版本更新已安装的同名定制包，不需要在平板上重新编译。首次从仓库安装时显式指定 `niri-dux-touch dux-shell-touch dux-files-touch dux-qt-runtime-git quickshell-git dux-plugin-zones dux-plugin-virtualkeyboard`。这只管理桌面，不提供平板内核、刷机或固件更新功能。

**AUR 渠道（二选一）**：`release/aur/` 含 `niri-dux-desktop-bin` 的 `PKGBUILD`、`.SRCINFO` 与配方许可证。它按架构下载固定版本的六个定制组件，校验后合并为一个包；独立 Quickshell 直接依赖发行版提供者，避免重复提交上游包。不要与七包仓库混装。先实测两个架构和所有公开下载链接，再按 [AUR 提交准则](https://wiki.archlinux.org/title/AUR_submission_guidelines) 用 AUR 账户提交这三个文本文件；不得上传二进制、密钥或私人配置。更新 AUR 需要随新 Release 一起更新配方版本和哈希，不能仅推送 GitHub 附件。

仓库内 `aur/<package>/` 另存各 Y900 组件的源码配方与 `.SRCINFO`（`niri-dux-touch`、`dux-shell-touch`、`dux-files-touch`、`dux-qml-common-touch`、`dux-qt-runtime-git`、`dux-plugin-zones`、`dux-plugin-virtualkeyboard`、`mark-shot-dux`）。它们跟踪对应 fork 的 `main` 分支并用 `pkgver()` 计算版本；源分支 rebase 或发布新包后，在各自目录重跑 `makepkg --printsrcinfo > .SRCINFO` 再提交 AUR；合并二进制 `niri-dux-desktop-bin` 不提交在 `aur/` 中，只在每次发布时由 `stage-release.py` 按该次 release 的实际包名与哈希生成到输出目录 `aur/`（避免旧 release 删除后配方失效）。`dux-qt-runtime-git` 的 AUR 名称已由上游维护者占用，本仓库配方用于本地/CI 复现；正式发布前需换用本仓库自有包名或仓库。`droidloom` 依赖其 Rust 包构建器与 Android 镜像，不适合直接作为 AUR 源码包。
