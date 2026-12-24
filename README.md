# OFFLINE TOOLBOX // SIGNAL KIT 001

Small, inspectable command-line utilities for everyday file and text work. Python 3.10+; no third-party packages, network access, or account required.

## Quick start

```sh
python toolbox.py hash README.md
# Verify a file against an expected 64-character SHA-256 digest:
# python toolbox.py verify README.md <expected-sha256>
python toolbox.py inventory .
python toolbox.py json '{"signal":"online"}'
python toolbox.py encode 'NODE 000'
python toolbox.py decode 'Tk9ERSAwMDA='
python -m unittest -v
```

On Windows, use PowerShell or Command Prompt and adjust shell quoting as needed. Text commands also accept standard input. Base64 is reversible encoding, not encryption. A file hash detects changes but does not establish who authored the file. Inventory output contains relative file paths; review before sharing. Only run directory inventory against a folder you have permission to read. No input files are modified.

## Input safeguards

`verify` returns exit code 0 for a match and 1 for a mismatch or invalid input. Hashing and directory inventory reject symlink roots, skip linked entries, and reject special files. Hashing checks for file changes during reading; these are best-effort safeguards, not a sandbox against an attacker changing directories concurrently. JSON formatting rejects duplicate keys; Base64 decoding accepts surrounding whitespace (including a standard-input newline), but not invalid internal characters.

## Status

Version 0.2.0 is a local launch build, not a security certification. See the tests for supported behavior. Licensed under MIT.

## Resource limits

The CLI accepts at most 1,048,576 text characters per invocation. Directory inventory accepts at most 10,000 regular files. Exceeding either limit returns an error rather than a partial result.
