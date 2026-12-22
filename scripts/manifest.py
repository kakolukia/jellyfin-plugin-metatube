#!/usr/bin/env python3
import hashlib
import json
import sys
from datetime import datetime


def md5sum(filename):
    with open(filename, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def generate(filename, version):
    return {
        'checksum': md5sum(filename),
        'changelog': 'Fallback to name search when stored MetaTube id lookup fails',
        'targetAbi': '10.9.0.0',
        'sourceUrl': 'https://github.com/kakolukia/jellyfin-plugin-metatube/releases/download/'
                     f'v{version}/Jellyfin.MetaTube@v{version}.zip',
        'timestamp': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ'),
        'version': version
    }


def main():
    filename = sys.argv[1]
    version = filename.split('@', maxsplit=1)[1] \
        .removeprefix('v') \
        .removesuffix('.zip')

    manifest = [{
        'guid': '01cc53ec-c415-4108-bbd4-a684a9801a32',
        'name': 'MetaTube',
        'description': 'MetaTube Plugin for Jellyfin/Emby (Jellyfin 10.9 fork).',
        'overview': 'MetaTube Plugin for Jellyfin/Emby (Jellyfin 10.9 fork).',
        'owner': 'kakolukia',
        'category': 'Metadata',
        'imageUrl': 'https://raw.githubusercontent.com/kakolukia/jellyfin-plugin-metatube/jf10.9/Jellyfin.Plugin.MetaTube/thumb.png',
        'versions': [generate(filename, version)]
    }]

    with open('manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)


if __name__ == '__main__':
    main()
