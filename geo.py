import json
import time
import urllib.request
from collections import Counter

MY_IPS = {"58.84.60.71"}

# ---------- 1. Count connections per attacker IP ----------
connections = Counter()
with open("cowrie.json", encoding="utf-8", errors="replace") as f:
    for line in f:
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("eventid") == "cowrie.session.connect" and e.get("src_ip") not in MY_IPS:
            connections[e["src_ip"]] += 1

ips = list(connections)
print(f"Looking up {len(ips)} IPs...")

# ---------- 2. Look them up in batches of 100 ----------
FIELDS = "status,query,country,countryCode,city,lat,lon,isp,as"
results = []
for i in range(0, len(ips), 100):
    batch = ips[i:i + 100]
    req = urllib.request.Request(
        f"http://ip-api.com/batch?fields={FIELDS}",
        data=json.dumps(batch).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        results.extend(json.loads(resp.read()))
    print(f"  done {min(i + 100, len(ips))}/{len(ips)}")
    time.sleep(5)  # stay well under the free rate limit

# ---------- 3. Combine and save for the dashboard ----------
attackers = []
for r in results:
    if r.get("status") != "success":
        continue
    attackers.append({
        "ip": r["query"],
        "country": r["country"],
        "countryCode": r["countryCode"],
        "city": r["city"],
        "lat": r["lat"],
        "lon": r["lon"],
        "isp": r["isp"],
        "asn": r["as"],
        "connections": connections[r["query"]],
    })

with open("attackers.json", "w", encoding="utf-8") as f:
    json.dump(attackers, f, indent=2)
print("Saved attackers.json")

# ---------- 4. Print summaries ----------
def show_top(title, counter, n=10):
    print(f"\n=== {title} ===")
    for item, count in counter.most_common(n):
        print(f"{count:>7}  {item}")

country_connections = Counter()
country_ips = Counter()
asn_connections = Counter()
for a in attackers:
    country_connections[a["country"]] += a["connections"]
    country_ips[a["country"]] += 1
    asn_connections[a["asn"]] += a["connections"]

show_top("Countries by connections", country_connections)
show_top("Countries by unique IPs", country_ips)
show_top("Networks (ASN) by connections", asn_connections)