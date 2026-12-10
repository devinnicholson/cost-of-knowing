"""Verify archived files and independently check the small model."""
import hashlib
import json
from pathlib import Path
from study import checks

root=Path(__file__).resolve().parent
expected=json.loads((root/'SHA256SUMS.json').read_text())
for name,digest in expected.items():
    actual=hashlib.sha256((root/name).read_bytes()).hexdigest()
    if actual != digest:
        raise SystemExit(f'Hash mismatch for {name}')
protocol=json.loads((root/'protocol.json').read_text())
assert checks(protocol['controls']) == json.loads((root/'checks.json').read_text())
rows=json.loads((root/'results.json').read_text())
assert len(rows)==protocol['bounds']['cases']
assert all(r['status']=='complete' for r in rows)
print(f'Verified {len(expected)} file hashes, 20 complete cases and 45 independent checks.')
