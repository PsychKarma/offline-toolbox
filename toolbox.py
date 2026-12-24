"""Small, offline file and text utilities. Python 3.10+, standard library only."""
import argparse
import base64
import binascii
import hashlib
import hmac
import json
import os
import re
import stat
import sys
from pathlib import Path

MAX_TEXT_CHARS = 1024 * 1024
MAX_INVENTORY_FILES = 10000


def is_link(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400)
    )


def regular_file(path):
    info = path.lstat()
    if is_link(info) or not stat.S_ISREG(info.st_mode):
        raise ValueError('Hashing requires a regular file, not a link or special file')
    return info


def fingerprint(path):
    path = Path(path)
    before = regular_file(path)
    digest = hashlib.sha256()
    size = 0
    flags = os.O_RDONLY | getattr(os, 'O_BINARY', 0) | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with os.fdopen(os.open(path, flags), 'rb') as f:
        opened = os.fstat(f.fileno())
        if not stat.S_ISREG(opened.st_mode) or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
            raise ValueError('Input changed before hashing')
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
            size += len(chunk)
        after = os.fstat(f.fileno())
        if (opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns) or size != after.st_size:
            raise ValueError('Input changed while hashing; retry')
    return {'sha256': digest.hexdigest(), 'bytes': size}


def verify(path, expected):
    if not isinstance(expected, str) or not re.fullmatch(r'[0-9a-fA-F]{64}', expected):
        raise ValueError('Expected a 64-character hexadecimal SHA-256 digest')
    result = fingerprint(path)
    return {**result, 'matches': hmac.compare_digest(result['sha256'], expected.lower())}


def inventory(path):
    root = Path(path)
    info = root.lstat()
    if is_link(info) or not stat.S_ISDIR(info.st_mode):
        raise ValueError('Inventory requires a directory, not a link')
    items = []
    def onerror(error):
        raise error
    for folder, dirs, files in os.walk(root, topdown=True, followlinks=False, onerror=onerror):
        parent = Path(folder)
        dirs[:] = sorted(name for name in dirs if not is_link((parent / name).lstat()))
        for name in sorted(files):
            file = parent / name
            info = file.lstat()
            if is_link(info) or not stat.S_ISREG(info.st_mode):
                continue
            if len(items) >= MAX_INVENTORY_FILES:
                raise ValueError('Inventory file limit exceeded (10000)')
            items.append({'path': file.relative_to(root).as_posix(), **fingerprint(file)})
    return sorted(items, key=lambda item: item['path'])


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def pretty_json(text):
    return json.dumps(json.loads(text, object_pairs_hook=unique_object), ensure_ascii=False, indent=2, allow_nan=False)


def encode(text):
    return base64.b64encode(text.encode('utf-8')).decode('ascii')


def decode(text):
    return base64.b64decode(text.strip(), validate=True).decode('utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name, help_text in [('hash', 'SHA-256 fingerprint of a file'), ('inventory', 'Hash files in a directory'), ('verify', 'Compare a file with an expected SHA-256 digest')]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument('path')
        if name == 'verify':
            p.add_argument('sha256')
    for name, help_text in [('json', 'Format JSON'), ('encode', 'UTF-8 to Base64'), ('decode', 'Base64 to UTF-8')]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument('text', nargs='?', help='Text; omit to read standard input')
    args = parser.parse_args(argv)
    try:
        if args.command in ('hash', 'inventory', 'verify'):
            if args.command == 'verify':
                value = verify(args.path, args.sha256)
            else:
                value = fingerprint(args.path) if args.command == 'hash' else inventory(args.path)
            print(json.dumps(value, indent=2, ensure_ascii=False))
            if args.command == 'verify' and not value['matches']:
                return 1
        else:
            text = args.text if args.text is not None else sys.stdin.read(MAX_TEXT_CHARS + 1)
            if len(text) > MAX_TEXT_CHARS:
                raise ValueError('Text input limit exceeded (1048576 characters)')
            print({'json': pretty_json, 'encode': encode, 'decode': decode}[args.command](text))
        return 0
    except (OSError, ValueError, binascii.Error, RecursionError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
