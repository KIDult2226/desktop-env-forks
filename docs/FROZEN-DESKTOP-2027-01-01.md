# Frozen Y900 desktop package reconciliation — 2027-01-01

This is a read-only reconciliation of the tablet's frozen package versions
against public release `desktop-2026.12.31.4`. It does not authorize or perform
an install, upgrade, rebuild, or release.

## Result

Six of the seven installed ARM64 desktop packages exactly match assets in the
public release. The package hashes below were checked against GitHub asset
digests; each archive passed `zstd -t` and its `.PKGINFO` name, version, and
architecture matched the tablet inventory.

| Package | Frozen version | SHA-256 |
| --- | --- | --- |
| `dux-files-touch` | `2.2.2.r313.g305119aa-1` | `61226d56a9469824b751c2f4a644156ded16ac1cf753946e0a6672880eb5f5e6` |
| `dux-plugin-virtualkeyboard` | `y900.20261218.r24.g029ce761-1` | `56e5325d2f5b4ed53ff7a73817c1ffbb8b65b7c34c7c1201aa030c62d1d281e5` |
| `dux-plugin-zones` | `y900.20261218.r7.g8c16a423-1` | `c46c16e4db7aa616fb5d7dc6b803c139d81065527720013fc837c3b8c4aae018` |
| `dux-qt-runtime-git` | `0.4.88.r63.g2075c2b1-1` | `8dbd33f25d3811820c650661b58fb4a6c9fee9e0dd822a613caa3585a34ff37b` |
| `dux-shell-touch` | `1:2.3.beta.r222.g5ec468ef-1` | `7463d030bd2649c0f2074d5cf7e4b684200dacc0994b30941e5ef635c062f506` |
| `quickshell-git` | `0.3.2.r11.g9b0f339b-1` | `a92112f36d579639bb512cfd1f0f86aaefba8aff1b2c3820204c14086df1b415` |

**Exact build requested:** installed `niri-dux-touch` is
`26.12.r58.g3f91eb83-1`; the public stable asset is
`26.12.r58.g92b29e3e-1` (SHA-256
`4da7be8b7114c0a606cfb041cfe8d10c6d924e9f3a498f0e82fc4fca4b427a40`). There
The initial read-only search found no exact `g3f91eb83` archive in the inspected
tablet cache, workstation caches, or public release assets. Do not substitute
the public `g92b29e3e` archive, even though the two source commits have the same
parent and identical Git tree `75c004776e196b940bc4b3ea1608732b0ae9331e`:
package version/build metadata and artifact hash still differ. The exact source
commit is
`3f91eb83859401bf145509e4304e0f4ff8183b05` on
`candidate/ux13-1230-niri-8`; the public package is built from
`92b29e3e0e1d817f19ce9c6a43adb6a097659eef` on `main`. The isolated branch's
stack manifest and package recipe now pin the frozen source and `pkgrel=1`.
The existing single-component `build-all.yml` ARM64 path uses the repository's
normal `makepkg --nodeps --noconfirm --cleanbuild --nocheck` method inside an
Arch Linux ARM rootfs. The package metadata reports `validation=none`; no
package signature is created by this workflow.

Smithay `54dd5a2903beda379909663c7bed5db22e11ba13` is a Cargo dependency baked
into niri, not a separate package. The rest of the source pins are recorded in
the public release notes and the private evidence bundle. The `aur/niri-dux-touch`
source recipe and `.SRCINFO`, as well as the
desktop build manifest and package recipe, pin the exact frozen source and
version. The native ARM64 artifact is compared with the tablet's installed
`.MTREE` digests and file hashes; it is not represented as bit-for-bit identical
to the unavailable historical archive.

The active Y900 `y900-lpm-bias.service` companion is supplied by
`y900-porting-services 1.0.0-26`, public asset SHA-256
`9cb8bb4e3b85d8f4c532801dbddf5ec6b45de9a6e798eae1f9dbd777a4bf6cbd` from
`y900-device-support-20261230` (source commit
`b36909f23bf78ac9bc3a86096f187d38562e21ce`). The exact package is staged
separately in the local evidence bundle, preserving its Y900 device-support
ownership. Read-only checks found no niri output `color-lut`, explicit input
`calibration-matrix`, or `LIBINPUT_CALIBRATION_MATRIX` udev rule, so no
per-panel calibration file is required or copied.

## Static/device-specific payload check

The seven desktop package payloads were checked for firmware, calibration, ICC,
and device-private blob paths. None is a required payload of these desktop
packages. The virtual keyboard package includes its ordinary public layout and
board-geometry source files; they are present in the verified package, not
omitted. Y900 camera/ISP, audio-firmware, and 3A packages are separate hardware
companions outside `desktop-env-forks`; they must retain their own package
owner, exact installed version, local artifact/hash, and distribution boundary
in the Y900 package inventory. They were not copied into this public desktop
archive.

## Release and rootfs boundary

The six matching package assets are public files from the stated desktop
release. They contain package payloads/metadata only; no tablet filesystem
copy, personal configuration, credential, device address, or private build
output was included in the evidence bundle. The package licenses remain in
their package metadata.

An independent partial archive and its checksum are staged locally under
`release-prep/desktop-20270101-aarch64-evidence-partial.tar.zst`. It is
intentionally marked **not releaseable and not installable**. Do not add it as
a pacman repository or pass its six-package directory to `pacman -U`. A
disposable rootfs integration check and any formal release remain blocked on
obtaining and validating the exact frozen niri artifact. No workflow, tag,
release, or tablet state was changed for this reconciliation.
