"""Validate published file sizes and SHA-256 hashes; no Blender or rendering needed."""
from pathlib import Path
import hashlib
import json

root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
errors=[]
for relative,expected in manifest['files'].items():
    path=root/relative
    if not path.is_file():
        errors.append(relative+': missing');continue
    data=path.read_bytes()
    if len(data)!=expected['bytes'] or hashlib.sha256(data).hexdigest()!=expected['sha256']:
        errors.append(relative+': size or SHA-256 mismatch')
if errors:
    raise SystemExit('\n'.join(errors))
print(f"Verified {len(manifest['files'])} files against MANIFEST.json")
