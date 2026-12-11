import hashlib
import os
import tempfile
import unittest
from pathlib import Path
import toolbox


class ToolboxTests(unittest.TestCase):
    def test_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'sample.txt'
            p.write_bytes(b'hello')
            self.assertEqual(toolbox.fingerprint(p), {'sha256': hashlib.sha256(b'hello').hexdigest(), 'bytes': 5})

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'sub').mkdir()
            (root / 'sub' / 'b').write_bytes(b'b')
            (root / 'a').write_bytes(b'a')
            self.assertEqual([x['path'] for x in toolbox.inventory(root)], ['a', 'sub/b'])

    def test_empty_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(toolbox.inventory(folder), [])

    def test_json(self):
        self.assertEqual(toolbox.pretty_json('{"a":1}'), '{\n  "a": 1\n}')

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            toolbox.pretty_json('{')

    def test_base64_round_trip(self):
        self.assertEqual(toolbox.decode(toolbox.encode('Signal 000: \u2605')), 'Signal 000: \u2605')

    def test_invalid_base64(self):
        with self.assertRaises(ValueError):
            toolbox.decode('%%%')


    def test_verify_match_and_mismatch(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'sample'
            p.write_bytes(b'hello')
            digest = hashlib.sha256(b'hello').hexdigest()
            self.assertTrue(toolbox.verify(p, digest.upper())['matches'])
            self.assertFalse(toolbox.verify(p, '0' * 64)['matches'])

    def test_verify_invalid_digest(self):
        with self.assertRaises(ValueError):
            toolbox.verify('does-not-exist', 'bad')

    def test_inventory_skips_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'file').write_bytes(b'a')
            try:
                (root / 'linked').symlink_to(root / 'file')
                (root / 'loop').symlink_to(root, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest('Symlinks not supported')
            self.assertEqual([x['path'] for x in toolbox.inventory(root)], ['file'])
            with self.assertRaises(ValueError):
                toolbox.fingerprint(root / 'linked')
            with self.assertRaises(ValueError):
                toolbox.inventory(root / 'loop')

    @unittest.skipUnless(hasattr(os, 'mkfifo'), 'FIFO not available')
    def test_special_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fifo'
            os.mkfifo(path)
            with self.assertRaises(ValueError):
                toolbox.fingerprint(path)

    def test_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            toolbox.pretty_json('{"x":1,"x":2}')

    def test_base64_stdin_newline(self):
        self.assertEqual(toolbox.decode('Tk9ERSAwMDA=\n'), 'NODE 000')
        with self.assertRaises(ValueError):
            toolbox.decode('Tk9E RSAwMDA=')

if __name__ == '__main__':
    unittest.main()
