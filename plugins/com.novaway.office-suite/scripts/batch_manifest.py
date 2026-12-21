"""Create a read-only inventory of files with SHA-256 hashes."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
rows=[]
for p in sorted(root.rglob('*')):
    if p.is_file() and not p.is_symlink():
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
        rows.append({'path':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
print(json.dumps(rows,ensure_ascii=False,indent=2))
