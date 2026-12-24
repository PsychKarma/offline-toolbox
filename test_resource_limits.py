import io
import unittest
from unittest.mock import patch
import toolbox

class ResourceLimits(unittest.TestCase):
    def test_stdin_limit(self):
        with patch.object(toolbox, 'MAX_TEXT_CHARS', 4), patch('sys.stdin', io.StringIO('12345')), patch('sys.stderr', io.StringIO()):
            self.assertEqual(toolbox.main(['encode']), 1)
    def test_inventory_limit(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'a').write_text('a')
            Path(d, 'b').write_text('b')
            with patch.object(toolbox, 'MAX_INVENTORY_FILES', 1):
                with self.assertRaises(ValueError):
                    toolbox.inventory(d)
