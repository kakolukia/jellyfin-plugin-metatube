#!/usr/bin/env python3
import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

DIST_BRANCH = 'dist'

BASE_VERSION_RE = re.compile(r'\d+(?:\.\d+)*')


def md5sum(filename) -> str:
    with open(filename, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def get_jellyfin_version(csproj: str) -> str:
    tree = ET.parse(csproj)
    root = tree.getroot()

    for pkg in root.iter("PackageReference"):
        if pkg.attrib.get("Include") in ("Jellyfin.Controller", "Jellyfin.Model"):
            if m := BASE_VERSION_RE.match(pkg.attrib.get("Version", "")):
                return m.group()

    raise Exception("Jellyfin version not found")


def get_changelog(previous_version=None) -> str:
    try:
        if previous_version:
            out = subprocess.run(['git', 'log', '--cherry-pick', '--right-only',
                                  f'v{previous_version}...HEAD', '--pretty=format:- %s',
                                  '--', 'Jellyfin.Plugin.MetaTube'],
                                 capture_output=True, text=True, check=True).stdout.strip()
            return out or f'No plugin changes since v{previous_version}'
        out = subprocess.run(['git', 'log', '-20', '--pretty=format:- %s', '--', 'Jellyfin.Plugin.MetaTube'],
                             capture_output=True, text=True, check=True).stdout.strip()
        return out or 'Auto Released by Actions'
    except Exception:
        return 'Auto Released by Actions'


def generate(filename, version, csproj, previous_version=None) -> dict:
    return {
        'checksum': md5sum(filename),
        'changelog': get_changelog(previous_version),
        'targetAbi': f'{get_jellyfin_version(csproj)}.0',
        'sourceUrl': 'https://github.com/kakolukia/jellyfin-plugin-metatube/releases/download/'
                     f'v{version}/Jellyfin.MetaTube@v{version}.zip',
        'timestamp': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'version': version
    }


def load_manifest() -> list:
    # Read from the dist branch via git instead of raw.githubusercontent.com,
    # whose CDN cache can return a stale manifest and silently drop releases.
    subprocess.run(['git', 'fetch', '--quiet', 'origin', f'refs/heads/{DIST_BRANCH}'], check=True)
    content = subprocess.run(['git', 'show', 'FETCH_HEAD:manifest.json'],
                             check=True, capture_output=True, text=True).stdout
    return json.loads(content)


def main() -> None:
    filename = sys.argv[1]
    version = filename.split('@', maxsplit=1)[1] \
        .removeprefix('v') \
        .removesuffix('.zip')

    csproj = os.path.join(os.path.dirname(__file__),
                          "../Jellyfin.Plugin.MetaTube/Jellyfin.Plugin.MetaTube.csproj")

    manifest = load_manifest()
    manifest[0]['description'] = 'MetaTube Plugin for Jellyfin/Emby (Jellyfin 12 fork).'
    manifest[0]['overview'] = 'MetaTube Plugin for Jellyfin/Emby (Jellyfin 12 fork).'
    manifest[0]['imageUrl'] = ('https://raw.githubusercontent.com/kakolukia/jellyfin-plugin-metatube/'
                               'main/Jellyfin.Plugin.MetaTube/thumb.png')
    versions = manifest[0]['versions']

    if any(v['version'] == version for v in versions):
        sys.exit(f'Version {version} already exists in manifest')

    versions.insert(0, generate(filename, version, csproj, versions[0]['version'] if versions else None))

    with open('manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)


if __name__ == '__main__':
    main()
