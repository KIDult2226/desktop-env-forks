#!/usr/bin/env bash
# Run inside an Arch container with /work mounted.
# Builds one package with makepkg and leaves the package in /work/out.
set -euo pipefail

: "${PROJECT:?PROJECT is required}"
: "${SRC_REPO:?SRC_REPO is required (owner/repo)}"
: "${SRC_REF:?SRC_REF is required (branch/tag/commit)}"
SRC_KIND="${SRC_KIND:-branch}"
QML_URL="${QML_URL:-https://github.com/duxlabs-dev/dux-qml-common.git}"
QML_COMMIT="${QML_COMMIT:-}"
KEYRING="${KEYRING:-archlinuxarm}"
HOST_UID="${HOST_UID:-1000}"
HOST_GID="${HOST_GID:-1000}"

WORK=/work
BUILD_DIR="$WORK/.build/$PROJECT"
mkdir -p "$BUILD_DIR" "$WORK/out" "$WORK/cache/src" "$WORK/cache/build"

PKGBUILD_IN="$WORK/packages/$PROJECT/PKGBUILD.in"
DEPS_FILE="$WORK/packages/$PROJECT/deps"
test -f "$PKGBUILD_IN" || { echo "missing $PKGBUILD_IN" >&2; exit 1; }
test -f "$DEPS_FILE" || { echo "missing $DEPS_FILE" >&2; exit 1; }

sed \
  -e "s|@SRC_URL@|https://github.com/${SRC_REPO}.git|g" \
  -e "s|@SRC_REF@|${SRC_REF}|g" \
  -e "s|@SRC_KIND@|${SRC_KIND}|g" \
  -e "s|@QML_URL@|${QML_URL}|g" \
  -e "s|@QML_COMMIT@|${QML_COMMIT}|g" \
  "$PKGBUILD_IN" > "$BUILD_DIR/PKGBUILD"

# Keep the container and the host workspace writable by the build user.
if ! id builder >/dev/null 2>&1; then
  useradd -m -s /bin/bash builder
fi
chown -R builder:builder "$WORK"
trap 'chown -R "$HOST_UID:$HOST_GID" "$WORK" 2>/dev/null || true' EXIT

# The rootfs is fresh; initialize the keyring and install build deps.
pacman_args=()
if [[ $KEYRING == archlinuxarm ]]; then
  # The default redirector is plain HTTP. Keep package signature checks enabled.
  printf '%s\n' 'Server = https://mirrors.ustc.edu.cn/archlinuxarm/$arch/$repo' \
    'Server = https://mirrors.tuna.tsinghua.edu.cn/archlinuxarm/$arch/$repo' > /etc/pacman.d/mirrorlist
  # The ARM runner's Docker policy denies Landlock. Keep the alpm download
  # user, syscall filter and signature verification for this transaction.
  pacman_args+=(--disable-sandbox-filesystem)
fi
pacman-key --init
pacman-key --populate "$KEYRING"
mapfile -t deps < "$DEPS_FILE"
pacman -Syu --noconfirm --needed --disable-download-timeout "${pacman_args[@]}" base-devel git "${deps[@]}"

# makepkg refuses root; run as builder. --nodeps is intentional: runtime
# dependencies are recorded in the package, but this CI cannot install AUR
# packages such as dgop/quickshell. Build-only deps were installed above.
su builder -s /bin/bash -c "
  set -euo pipefail
  cd '$BUILD_DIR'
  export PKGDEST='$WORK/out'
  # Arch Linux ARM defaults to .pkg.tar.xz; both workflows collect zstd packages.
  export PKGEXT='.pkg.tar.zst'
  export SRCDEST='$WORK/cache/src'
  export BUILDDIR='$WORK/cache/build/$PROJECT'
  export CMAKE_BUILD_PARALLEL_LEVEL=3
  makepkg --nodeps --noconfirm --cleanbuild --nocheck
"

packages=$(find "$WORK/out" -maxdepth 1 -name '*.pkg.tar.zst' -print)
if [ -z "$packages" ]; then
  echo "no package produced" >&2
  exit 1
fi
ls -lh $packages

# Free space before the runner uploads the artifact.
pacman -Scc --noconfirm >/dev/null 2>&1 || true
rm -rf "$WORK/cache"
chown -R "$HOST_UID:$HOST_GID" "$WORK" 2>/dev/null || true
