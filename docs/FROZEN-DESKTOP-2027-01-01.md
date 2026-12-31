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
`4da7be8b7114c0a606cfb041cfe8d10c6d924e9f3a498f0e82fc4fca4b427a40`). The
initial read-only search found no exact `g3f91eb83` archive in the inspected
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

## Frozen niri device baseline and build validation

Read-only `~/.local/bin/y900-run` checks confirmed the installed package is
`niri-dux-touch 26.12.r58.g3f91eb83-1` / `aarch64`; `pacman -Qkk` reports all
17 package files intact. The installed pacman database's compressed `.MTREE`
SHA-256 is `67060b54bb6ce0f00fa35293c73d3ca8813922c5e73fb13b0a53db1d2589d7a2`
and its decompressed content SHA-256 is
`1b74dd82bc8f0071007d85616ad2dedbf160ab5ef15d5738348c7d1fc263a19d`.

| Installed payload path | SHA-256 |
| --- | --- |
| `/usr/bin/niri` | `f2387d3b2c8cc5d6e5a98f37c8892a96cb1a1d282772929115b5793b008adcd7` |
| `/usr/bin/niri-session` | `49d4b0310fe79b201cdd43921beec390e8bf721c601b8913db5e4a756ecf318f` |
| `/usr/share/doc/niri/default-config.kdl` | `d6b54a155007d1ef3108ba911666a6bcb4a2596c7a59b1f3a975fb07b9d16d37` |
| `/usr/share/wayland-sessions/niri.desktop` | `d659bb8a73fb27111992c7fed8983eb65030e2d90ef0f852db03f70b7ee1a28c` |
| `/usr/share/xdg-desktop-portal/niri-portals.conf` | `c5c7020c9b4f3066aa0cbab7221bc733650ab2e1286d6262363d611b6b76b753` |
| `/usr/lib/systemd/user/niri.service` | `66484963e423e42395f456ea78204e35715bcf27ac2c2db7c8b7f4654b3b24c2` |
| `/usr/lib/systemd/user/niri-shutdown.target` | `05d83c0d470278cc43897b453cf01bb8c7861b4f2bbbe6eb3a31863353522c44` |

The installed metadata says `validation=none`, `Packager=Unknown Packager`,
and contains no signature validation record. The desktop workflow's ordinary
Arch Linux ARM `makepkg` build likewise does not sign package files; this is
not a signing-key or historical-package reproduction claim. Run
[`53015765423`](https://github.com/KIDult2226/desktop-env-forks/actions/runs/53015765423)
completed successfully on `ubuntu-24.04-arm` and built from
`3f91eb83859401bf145509e4304e0f4ff8183b05`; `pkgver()` reported exactly
`26.12.r58.g3f91eb83-1`. Its 36.10 MiB package is
`niri-dux-touch-26.12.r58.g3f91eb83-1-aarch64.pkg.tar.zst`, SHA-256
`1686fc96b219d8ba713489d42519ac1d8de8f7f47c3aa936940b45d84a4e36c4`;
`zstd -t` and `pacman -Qip` pass, with the exact package name, version, and
architecture; `Validator=None` and `Digital Signature=None`. The build `.MTREE` content SHA-256 is
`71ea26d897db0b211969fd18b6d641b756fb6cde58e05a1404b0504ae587b103`. All 16
`/usr` entries match the device `.MTREE` by path, size, and SHA-256, including
the niri executable. The generated package metadata/build timestamp and archive
bytes differ from the unavailable historical archive, so this is payload
parity, not byte identity. The single-package run skipped both `bundle` and
`publish`. Container-only nonfatal notices were
the systemd hook's inability to restart `sshd` without systemd PID 1, and
makepkg's `$srcdir` reference warning for the niri binary; the build and upload
steps both succeeded. Full run logs remain in the local ignored evidence
directory at `release-prep/desktop-20270101-aarch64/niri-build-53015765423/actions.log`.

## Static/device-specific payload check

The seven desktop package payloads were checked for firmware, calibration, ICC,
and device-private blob paths. None is a required payload of these desktop
packages. The virtual keyboard package includes its ordinary public layout and
board-geometry source files; they are present in the verified package, not
omitted. Exact Y900 hardware companions remain candidates in the package/rootfs
integration lane rather than being dropped or folded into the desktop release:
`braun 2026.12.25.r26-1`, `tb522fu-camera-isp 0.7.2-8`,
`y900-audio-firmware 1.0.0-10`, `y900-dolby-dap 1.0.0-7`,
`y900-fd-3a 0.1.11-1`, `y900-ipe-3a 0.3.8-1`, and
`y900-porting-services 1.0.0-26`. Their package recipes already exist in the
rootfs integration worktree; the exact installed versions and any captured
asset digests remain recorded in the private Y900 package inventory. None of
these hardware payloads is being omitted on the basis of a generic
authorization assumption.

## Release and rootfs boundary

Six matching package assets are public files from the stated desktop release;
the seventh desktop package was rebuilt from the public niri source and
validated against the tablet's installed payload digests. The evidence bundle
contains no tablet filesystem copy, personal configuration, credential, device
address, calibration dump, or private firmware/blob. Package licenses remain
in package metadata.

The local evidence candidate archive is
`release-prep/desktop-20270101-aarch64-evidence-candidate.tar.zst`, SHA-256
`9e3da264833611953dbec66d90a5b828ec0b48cfeb1f11b50126960586e94a07`. It
contains all seven exact-version desktop
packages (including the payload-verified ARM64 niri rebuild) plus the separate
`y900-porting-services` companion. It is **not a release or device-install
instruction** and has no pacman repository database. The earlier
`desktop-20270101-aarch64-evidence-partial.tar.zst` is superseded. Disposable
rootfs integration and separate hardware companion integration remain pending.
No tag, release, or tablet state was changed; the authorized single-package
Action did not invoke either bundle or publish.
