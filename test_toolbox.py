import hashlib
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


if __name__ == '__main__':
    unittest.main()
