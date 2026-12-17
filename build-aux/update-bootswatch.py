#!/usr/bin/env python3
"""Vendor the Bootswatch themes used by hotdoc into hotdoc/sass/vendor.

Usage: build-aux/update-bootswatch.py [VERSION]
"""

import io
import re
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

THEMES = ('slate', 'lumen')
FILES = ('_variables.scss', '_bootswatch.scss')
DEFAULT_VERSION = '5.3.8'

DEST = Path(__file__).resolve().parent.parent / 'hotdoc' / 'sass' / 'vendor' / 'bootswatch'


def make_rules_mixin(theme, source):
    """Wrap the component rules in a mixin so they can be selected with @if.

    Sass forbids @import inside control directives, so the rules are
    @included from _hotdoc-frontend-overrides.scss instead.
    """
    head, marker, body = source.partition('// Navbar')
    if not marker:
        sys.exit(f'{theme}: could not find the start of the component rules')
    return (f'{head}@mixin hotdoc-bootswatch-{theme}-rules {{\n'
            f'{marker}{body}}}\n')


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_VERSION
    url = f'https://registry.npmjs.org/bootswatch/-/bootswatch-{version}.tgz'
    with urllib.request.urlopen(url) as response:
        data = response.read()

    if DEST.exists():
        shutil.rmtree(DEST)

    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
        members = {'LICENSE': 'package/LICENSE'}
        for theme in THEMES:
            for name in FILES:
                members[f'{theme}/{name}'] = f'package/dist/{theme}/{name}'
        for dest_rel, member in members.items():
            dest = DEST / dest_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(tar.extractfile(member).read())

    for theme in THEMES:
        source = (DEST / theme / '_bootswatch.scss').read_text()
        (DEST / theme / '_hotdoc-rules.scss').write_text(
            make_rules_mixin(theme, source))

    (DEST / 'VERSION').write_text(version + '\n')
    print(f'Vendored bootswatch {version} into {DEST}')


if __name__ == '__main__':
    main()
