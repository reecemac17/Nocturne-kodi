#!/usr/bin/env python3
"""Build the Kodi add-on repository that ships Nocturne updates.

Usage (from the repository root):

    python3 tools/release.py                                  # rebuild repo/ from the current versions
    python3 tools/release.py --bump minor --notes "New rows"  # new skin version with a changelog entry
    python3 tools/release.py --addon repository.nocturne --bump patch

Then commit and push. Every Kodi that has the Nocturne Repository installed picks up
the new version the next time it checks for add-on updates (at start-up and about once a day).
Kodi only updates when the version number goes up, so always bump for a real release.
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDONS = ['skin.nocturne', 'service.nocturne', 'repository.nocturne']
REPO_DIR = os.path.join(ROOT, 'repo')
ZIPS_DIR = os.path.join(REPO_DIR, 'zips')
SKIP_NAMES = {'.DS_Store', 'Thumbs.db', '__pycache__'}
FIXED_TIME = (2024, 1, 1, 0, 0, 0)  # fixed zip timestamps: unchanged add-ons give identical zips
VERSION_RE = re.compile(r'(<addon\b[^>]*?\bversion=")([^"]+)(")', re.S)


def addon_xml_path(addon_id):
    return os.path.join(ROOT, addon_id, 'addon.xml')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def get_version(addon_id):
    m = VERSION_RE.search(read(addon_xml_path(addon_id)))
    if not m:
        sys.exit(f'No version found in {addon_id}/addon.xml')
    return m.group(2)


def bump(version, part):
    nums = [int(x) for x in re.findall(r'\d+', version)[:3]]
    nums += [0] * (3 - len(nums))
    major, minor, patch = nums
    if part == 'major':
        return f'{major + 1}.0.0'
    if part == 'minor':
        return f'{major}.{minor + 1}.0'
    return f'{major}.{minor}.{patch + 1}'


def set_version(addon_id, new):
    path = addon_xml_path(addon_id)
    write(path, VERSION_RE.sub(lambda m: m.group(1) + new + m.group(3), read(path), count=1))


def add_notes(addon_id, version, notes):
    # changelog.txt (shown in the add-on's information page)
    log = os.path.join(ROOT, addon_id, 'changelog.txt')
    old = read(log) if os.path.exists(log) else ''
    lines = '\n'.join(f'- {n.strip()}' for n in notes if n.strip())
    write(log, f'[B]{version}[/B]\n{lines}\n\n{old}')
    # <news> in addon.xml (shown by Kodi when the update arrives)
    path = addon_xml_path(addon_id)
    xml = read(path)
    news = escape(f'v{version}: ' + ' '.join(n.strip() for n in notes if n.strip()))[:1400]
    if '<news>' in xml:
        xml = re.sub(r'<news>.*?</news>', lambda m: f'<news>{news}</news>', xml, count=1, flags=re.S)
    else:
        xml = xml.replace('<assets>', f'<news>{news}</news>\n\t\t<assets>', 1)
    write(path, xml)


def zip_addon(addon_id, version):
    src = os.path.join(ROOT, addon_id)
    out_dir = os.path.join(ZIPS_DIR, addon_id)
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)  # keep only the latest version
    os.makedirs(out_dir)
    out = os.path.join(out_dir, f'{addon_id}-{version}.zip')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d, dirs, files in os.walk(src):
            dirs[:] = sorted(x for x in dirs if x not in SKIP_NAMES and not x.startswith('.'))
            for name in sorted(files):
                if name in SKIP_NAMES or name.startswith('.') or name.endswith('.pyc'):
                    continue
                full = os.path.join(d, name)
                arc = os.path.join(addon_id, os.path.relpath(full, src)).replace(os.sep, '/')
                info = zipfile.ZipInfo(arc, FIXED_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                with open(full, 'rb') as f:
                    z.writestr(info, f.read())
    # icon and fanart next to the zip, for Kodi's repository browser
    for asset in ('icon.png', 'fanart.jpg'):
        a = os.path.join(src, 'resources', asset)
        if os.path.exists(a):
            os.makedirs(os.path.join(out_dir, 'resources'), exist_ok=True)
            shutil.copy2(a, os.path.join(out_dir, 'resources', asset))
    return out


def addons_xml():
    parts = []
    for addon_id in ADDONS:
        body = read(addon_xml_path(addon_id))
        body = re.sub(r'^\s*<\?xml[^>]*\?>\s*', '', body).strip()
        parts.append(body)
    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n' + '\n\n'.join(parts) + '\n</addons>\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--addon', default='skin.nocturne', choices=ADDONS, help='add-on to bump (default: the skin)')
    ap.add_argument('--bump', choices=['patch', 'minor', 'major'], help='raise the version number')
    ap.add_argument('--notes', action='append', default=[], help='changelog line (repeat for several)')
    args = ap.parse_args()

    if args.bump:
        new = bump(get_version(args.addon), args.bump)
        set_version(args.addon, new)
        print(f'{args.addon}: version {new}')
        if args.notes:
            add_notes(args.addon, new, args.notes)
    elif args.notes:
        sys.exit('--notes needs --bump (Kodi only installs updates with a higher version number)')

    # regenerate the skin's generated windows so the zip matches tools/build_xml.py
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'build_xml.py'),
                    os.path.join(ROOT, 'skin.nocturne')], check=True, stdout=subprocess.DEVNULL)

    os.makedirs(ZIPS_DIR, exist_ok=True)
    for addon_id in ADDONS:
        path = zip_addon(addon_id, get_version(addon_id))
        print(f'built {os.path.relpath(path, ROOT)}')

    xml = addons_xml()
    write(os.path.join(REPO_DIR, 'addons.xml'), xml)
    write(os.path.join(REPO_DIR, 'addons.xml.md5'), hashlib.md5(xml.encode('utf-8')).hexdigest())
    print('wrote repo/addons.xml and repo/addons.xml.md5')

    # stable download link for the repository add-on (README and the GitHub Pages index link here)
    repo_ver = get_version('repository.nocturne')
    shutil.copy2(os.path.join(ZIPS_DIR, 'repository.nocturne', f'repository.nocturne-{repo_ver}.zip'),
                 os.path.join(ROOT, 'repository.nocturne.zip'))
    print('updated repository.nocturne.zip')


if __name__ == '__main__':
    main()
