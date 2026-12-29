import json
from collections import defaultdict

files = defaultdict(list)
with open("cowrie.json", encoding="utf-8", errors="replace") as f:
    for line in f:
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("shasum"):
            files[e["shasum"]].append(e)

for sha, evs in files.items():
    first = evs[0]
    print(f"{sha[:16]}  seen {len(evs):>4}x  {first['eventid']:<30}  "
          f"from {first['src_ip']:<16} {first['timestamp'][:16]}")
    print(f"      saved as: {first.get('destfile') or first.get('filename')}   url: {first.get('url')}")
    