"""Verify shipped immutable inputs with Python stdlib on any supported OS."""
from pathlib import Path
import hashlib
import sys

root = Path(__file__).resolve().parents[1]
manifest = root / 'docs' / 'IMMUTABLE_SHA256.txt'
failed = False
for line in manifest.read_text(encoding='utf-8').splitlines():
    expected, name = line.split('  ', 1)
    path = root / name
    actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else 'MISSING'
    ok = actual == expected
    print(f'{name}: {"OK" if ok else "FAIL"}')
    failed |= not ok
sys.exit(int(failed))
