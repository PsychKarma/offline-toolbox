# OFFLINE TOOLBOX // SIGNAL KIT 001

Small, inspectable command-line utilities for everyday file and text work. Python 3.10+; no third-party packages, network access, or account required.

## Quick start

```sh
python toolbox.py hash README.md
python toolbox.py inventory .
python toolbox.py json '{"signal":"online"}'
python toolbox.py encode 'NODE 000'
python toolbox.py decode 'Tk9ERSAwMDA='
python -m unittest -v
```

On Windows, use PowerShell or Command Prompt and adjust shell quoting as needed. Text commands also accept standard input. Base64 is reversible encoding, not encryption. A file hash detects changes but does not establish who authored the file. Inventory output contains relative file paths; review before sharing. Only run directory inventory against a folder you have permission to read. No input files are modified.

## Status

Version 0.1.0 is a local launch build, not a security certification. See the tests for supported behavior. Licensed under MIT.
