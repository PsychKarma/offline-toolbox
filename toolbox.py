"""Small, offline file and text utilities. Python 3.10+, standard library only."""
import argparse
import base64
import binascii
import hashlib
import json
import sys
from pathlib import Path


def fingerprint(path):
    digest = hashlib.sha256()
    size = 0
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
            size += len(chunk)
    return {'sha256': digest.hexdigest(), 'bytes': size}


def inventory(path):
    root = Path(path)
    if not root.is_dir():
        raise ValueError('Inventory requires a directory')
    items = []
    for file in sorted(root.rglob('*')):
        if file.is_symlink() or not file.is_file():
            continue
        items.append({'path': file.relative_to(root).as_posix(), **fingerprint(file)})
    return items


def pretty_json(text):
    return json.dumps(json.loads(text), ensure_ascii=False, indent=2, allow_nan=False)


def encode(text):
    return base64.b64encode(text.encode('utf-8')).decode('ascii')


def decode(text):
    return base64.b64decode(text, validate=True).decode('utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name, help_text in [('hash', 'SHA-256 fingerprint of a file'), ('inventory', 'Hash files in a directory')]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument('path')
    for name, help_text in [('json', 'Format JSON'), ('encode', 'UTF-8 to Base64'), ('decode', 'Base64 to UTF-8')]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument('text', nargs='?', help='Text; omit to read standard input')
    args = parser.parse_args(argv)
    try:
        if args.command in ('hash', 'inventory'):
            value = fingerprint(args.path) if args.command == 'hash' else inventory(args.path)
            print(json.dumps(value, indent=2, ensure_ascii=False))
        else:
            text = args.text if args.text is not None else sys.stdin.read()
            print({'json': pretty_json, 'encode': encode, 'decode': decode}[args.command](text))
        return 0
    except (OSError, ValueError, binascii.Error) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
