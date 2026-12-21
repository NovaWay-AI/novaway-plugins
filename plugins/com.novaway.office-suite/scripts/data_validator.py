"""Read-only CSV profiling, optional key uniqueness check."""
import csv,json,sys
from collections import Counter
with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f); fields=reader.fieldnames or []; rows=list(reader)
key=sys.argv[2] if len(sys.argv)>2 else None
if key and key not in fields: raise ValueError('Unknown key')
counts=Counter(r.get(key) for r in rows) if key else {}
print(json.dumps({'rows':len(rows),'fields':fields,'missing':{k:sum(not (r.get(k) or '').strip() for r in rows) for k in fields},'duplicate_key_groups':sum(v>1 for v in counts.values()),'malformed_rows':sum(None in r or any(v is None for v in r.values()) for r in rows)},ensure_ascii=False,indent=2))
