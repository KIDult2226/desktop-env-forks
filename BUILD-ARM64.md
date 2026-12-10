# 用 GitHub Actions 构建 arm64 版本

## 结论

**当前这个汇总仓库不能编译任何东西。** 它只有 README 和外链，没有源码、submodule、PKGBUILD 或 workflow。fork 仓库本身可以作为源码来源，但每个项目需要自己的构建脚本和依赖。

要做“一次 workflow 编译全部”，建议单独建一个编排仓库（或把本仓库改造成）：

```
desktop-env-build/
├─ .github/workflows/build-arm64.yml
├─ packages/
│  ├─ niri/build.sh
│  ├─ dux-shell/build.sh
│  ├─ dux-files/build.sh
│  ├─ dux-qml-common/package.sh
│  ├─ quickshell/build.sh
│  ├─ dms-icc/build.sh
│  ├─ network-indicator/package.sh
│  └─ strata/package.sh
└─ sources/                  # submodule 或 workflow checkout 的固定 ref
```

## GitHub 侧能力

公开仓库可以直接使用 GitHub 托管的 arm64 runner：

- `ubuntu-24.04-arm` / `ubuntu-22.04-arm` / `ubuntu-26.04-arm`
- 4 vCPU、16 GB RAM、14 GB SSD
- 公开仓库免费，额度不限

一个 workflow 的 `strategy.matrix` 可以并行构建所有项目；每个矩阵项独立 checkout 对应 fork/ref，产出 artifact。所以“一次运行构建全部”在 GitHub 侧是可行的，**但需要先把构建脚本补齐**。

## 关键限制

1. **runner 是 Ubuntu，不是 Arch/CachyOS。**
   - 如果要产出 Arch 包（`.pkg.tar.zst`），需要在 arm64 runner 里跑 Arch Linux ARM rootfs/容器，再 `makepkg -s --noconfirm`。
   - 不能直接用 x86_64 的 `archlinux:base` 镜像。
   - 如果只要裸二进制/tar.gz，可以在 Ubuntu arm64 上装依赖后直接编译，但依赖版本会和 CachyOS 不一致。

2. **每个项目的工具链不同。**
   - niri：Rust + Wayland/EGL/libinput/libseat/pipewire 等系统库。
   - quickshell：C++/CMake/Ninja + Qt 6（Quick、Qml、Wayland 等）。
   - dux-shell / dux-files：Go + QML/Qt；dux-shell 还依赖 quickshell/dux-qt-base。
   - DMS/ICC：Go，入口 `core/cmd/dms`。
   - dux-qml-common、Network-Indicator、Strata：主要是 QML/配置，通常只需打包，不需要编译二进制。

3. **14 GB 磁盘偏紧。**
   Qt6 + Rust + Go 全量构建可能超盘；需要清理缓存、分 job，或使用更大的 runner。

4. **依赖关系要显式固定。**
   dux-shell 依赖 dux-qml-common 的 submodule；dux-files 依赖 dux-qml-common 和 dux-qt-base。编排仓库应把每个 fork 固定到 commit，而不是 `master` 浮动。

## 推荐的 workflow 形态

```yaml
name: build-arm64
on:
  workflow_dispatch:
  push:
    tags: ["v*"]

jobs:
  build:
    runs-on: ubuntu-24.04-arm
    strategy:
      fail-fast: false
      matrix:
        include:
          - { name: niri,         repo: KIDult2226/niri,                 ref: touch-rebase }
          - { name: dux-shell,    repo: KIDult2226/DankMaterialShell,    ref: dux-local }
          - { name: dux-files,    repo: KIDult2226/dux-files,            ref: pr/touch-scroll }
          - { name: quickshell,   repo: KIDult2226/quickshell,           ref: dms-preview-local }
          - { name: dms-icc,      repo: KIDult2226/DankMaterialShell,    ref: icc-per-output }
    steps:
      - uses: actions/checkout@v6
        with:
          repository: ${{ matrix.repo }}
          ref: ${{ matrix.ref }}
          path: src
          submodules: recursive
      - name: Build
        run: ./packages/${{ matrix.name }}/build.sh
      - uses: actions/upload-artifact@v4
        with:
          name: ${{ matrix.name }}-arm64
          path: packages/${{ matrix.name }}/out/*
```

QML-only 项目（dux-qml-common、Network-Indicator、Strata）可以放在单独的 `package` job 里打 tar.gz/zip，不需要进编译矩阵。

## 还需要补齐的东西

- 每个项目的 `build.sh` 或 PKGBUILD，以及依赖安装步骤。
- Arch Linux ARM rootfs 的获取/缓存方式（如果目标是 `.pkg.tar.zst`）。
- 每个 fork/ref 的 commit pin（避免构建时漂移）。
- artifact 命名、校验和、可选的 GitHub Release 上传。
- 首次全量构建的失败排查（Qt6/Rust 依赖最容易出问题）。

在这些脚本存在并跑通之前，汇总仓库只能提供源码入口和改动说明，不能“一键编译所有包”。
