#!/usr/bin/env python3
"""Validate an extracted build-all bundle and stage (never publish) desktop assets."""

import argparse
import hashlib
import json
import re
import shlex
import shutil
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHES = ('x86_64', 'aarch64')
NAMES = {
    'niri': 'niri-dux-touch',
    'dux-shell': 'dux-shell-touch',
    'dux-files': 'dux-files-touch',
    'dux-qt-runtime': 'dux-qt-runtime-git',
    'quickshell': 'quickshell-git',
}


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def metadata(path):
    raw = subprocess.check_output(['bsdtar', '-xOf', path, '.PKGINFO'], text=True)
    fields = defaultdict(list)
    for line in raw.splitlines():
        if ' = ' in line and not line.startswith('#'):
            key, value = line.split(' = ', 1)
            fields[key].append(value)
    return fields


def check_bundle(bundle, arches):
    sums = {}
    for line in (bundle / 'SHA256SUMS').read_text().splitlines():
        checksum, name = line.split('  ', 1)
        if name in sums or not re.fullmatch(r'[0-9a-f]{64}', checksum):
            raise SystemExit(f'Invalid checksum entry: {name}')
        sums[name] = checksum
    stack = bundle / 'stack.json'
    if digest(stack) != sums.get('stack.json') or stack.read_bytes() != (ROOT / 'stacks/desktop.json').read_bytes():
        raise SystemExit('Stack differs from the checked-out desktop pins')
    expected = {NAMES.get(k, k): c['commit'] for k, c in json.loads(stack.read_text())['components'].items()
                if c['package']}
    packages = {}
    versions = {}
    for arch in arches:
        paths = sorted((bundle / arch).glob('*.pkg.tar.zst'))
        if {f'{arch}/{p.name}' for p in paths} != {n for n in sums if n.startswith(arch + '/')}:
            raise SystemExit(f'{arch}: package list differs from SHA256SUMS')
        packages[arch] = {}
        for path in paths:
            if path.is_symlink() or digest(path) != sums[f'{arch}/{path.name}']:
                raise SystemExit(f'Checksum mismatch: {path.name}')
            info = metadata(path)
            name, = info['pkgname']
            version, = info['pkgver']
            if name not in expected or name in packages[arch]:
                raise SystemExit(f'Unexpected or duplicate package: {name}')
            if info['arch'] != [arch] or path.name != f'{name}-{version}-{arch}.pkg.tar.zst':
                raise SystemExit(f'Wrong filename or architecture: {path.name}')
            revision = re.fullmatch(r'[0-9A-Za-z._+]+\.g([0-9a-f]{8,40})-\d+', version)
            if not revision or not expected[name].startswith(revision[1]):
                raise SystemExit(f'Wrong source revision: {path.name}')
            if versions.setdefault(name, version) != version:
                raise SystemExit(f'Cross-architecture version mismatch: {name}')
            packages[arch][name] = path, info
        missing = expected.keys() - packages[arch].keys()
        if missing:
            raise SystemExit(f'{arch}: missing {sorted(missing)}')
        print(f'{arch}: {len(paths)} pinned packages verified')
    return packages, sums


def write_aur(dest, packages, sums, version):
    # Standalone Quickshell is unpatched and already in extra. The Dux runtime
    # is a different library and travels with the six integrated components.
    dest.mkdir()
    lines = [(ROOT / 'build/aur/PKGBUILD.in').read_text().replace('@VERSION@', version)]
    licenses = set()
    for arch, group in packages.items():
        bundled = [entry for name, entry in group.items() if name != 'quickshell-git']
        names = [path.name for path, _ in bundled]
        lines.append(f'source_{arch}=(' + '\n    '.join(f'"$_release/{n}"' for n in names) + ')')
        lines.append(f'sha256sums_{arch}=(' + '\n    '.join(sums[f'{arch}/{n}'] for n in names) + ')')
        combined = defaultdict(set)
        for _, info in bundled:
            licenses.update(info['license'])
            for key in ('depend', 'provides', 'conflict', 'pkgname', 'optdepend'):
                combined[key].update(info[key])
        provides = combined['provides'] | combined['pkgname']
        internal = {p.split('=')[0] for p in provides}
        depends = {d for d in combined['depend'] if re.split('[=<>]', d)[0] not in internal}
        depends.add('quickshell')
        required = internal | {re.split('[=<>]', d)[0] for d in depends}
        optional = {d for d in combined['optdepend'] if d.partition(':')[0] not in required}
        for field, items in [('depends', depends), ('provides', provides),
                             ('conflicts', combined['conflict'] | combined['pkgname']),
                             ('optdepends', optional)]:
            lines.append(f'{field}_{arch}=(' + shlex.join(sorted(items)) + ')')
    lines.append('arch=(' + ' '.join(packages) + ')')
    lines.append('license=(' + shlex.join(sorted(licenses)) + ')')
    lines.append('noextract=(' + ' '.join('"${source_' + a + '[@]##*/}"' for a in packages) + ')')
    (dest / 'PKGBUILD').write_text('\n'.join(lines) + '\n')
    shutil.copyfile(ROOT / 'build/aur/LICENSE', dest / 'LICENSE')
    with (dest / '.SRCINFO').open('w') as stream:
        subprocess.run(['makepkg', '--printsrcinfo'], cwd=dest, stdout=stream, check=True)


def sign_repository(assets, packages, key):
    if not re.fullmatch(r'[0-9A-Fa-f]{40}|[0-9A-Fa-f]{64}', key):
        raise SystemExit('Specify the full signing key fingerprint')
    gpg = ['gpg', '--batch']
    with (assets / 'desktop-signing-key.asc').open('wb') as stream:
        subprocess.run([*gpg, '--armor', '--export', key], stdout=stream, check=True)
    if not (assets / 'desktop-signing-key.asc').stat().st_size:
        raise SystemExit('No public key for the selected fingerprint')

    def sign(path):
        subprocess.run([*gpg, '--local-user', key, '--detach-sign', path], check=True)

    for arch, group in packages.items():
        files = [assets / path.name for path, _ in group.values()]
        for path in files:
            sign(path)
        repo = f'dux-desktop-{arch}'
        subprocess.run(['repo-add', '--quiet', assets / f'{repo}.db.tar.gz', *files], check=True)
        # GitHub Release assets must be real files, not repo-add's symlinks.
        for ext in ('db', 'files'):
            path = assets / f'{repo}.{ext}'
            (assets / f'{path.name}.tar.gz').replace(path)
            sign(path)
    sign(assets / 'stack.json')
    sign(assets / 'SHA256SUMS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path, help='directory containing stack.json and SHA256SUMS')
    parser.add_argument('output', type=Path, help='new directory, outside the bundle')
    parser.add_argument('--version', required=True, help='numeric release version, e.g. 2026.12.13.1')
    parser.add_argument('--arch', choices=(*ARCHES, 'both'), default='both')
    parser.add_argument('--key', help='local signing fingerprint; omit to stage unsigned files without a pacman database')
    args = parser.parse_args()
    if not re.fullmatch(r'\d+(?:\.\d+)+', args.version):
        parser.error('version must be numeric and dot-separated')
    output = args.output.resolve()
    if output.exists() or output.is_relative_to(args.bundle.resolve()):
        parser.error('choose a new output directory outside the input bundle')
    arches = ARCHES if args.arch == 'both' else [args.arch]
    packages, sums = check_bundle(args.bundle, arches)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / 'stage'
        assets = stage / 'assets'
        assets.mkdir(parents=True)
        shutil.copyfile(args.bundle / 'stack.json', assets / 'stack.json')
        with (assets / 'SHA256SUMS').open('w') as manifest:
            print(sums['stack.json'], 'stack.json', sep='  ', file=manifest)
            for arch, group in packages.items():
                for path, _ in group.values():
                    shutil.copyfile(path, assets / path.name)
                    print(sums[f'{arch}/{path.name}'], path.name, sep='  ', file=manifest)
        if 'x86_64' in packages:
            write_aur(stage / 'aur', packages, sums, args.version)
        if args.key:
            sign_repository(assets, packages, args.key)
        stage.rename(output)
    print(f'Staged desktop-{args.version} in {output}; nothing published')


if __name__ == '__main__':
    main()
