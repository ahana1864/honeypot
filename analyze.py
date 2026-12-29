import json
from collections import Counter

MY_IPS = {"58.84.60.71"}   # your own IP(s), excluded so your tests don't count as attacks

# ---------- 1. Load the events ----------
events = []
with open("cowrie.json", encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue                      # skip any broken line
        if e.get("src_ip") in MY_IPS:
            continue
        events.append(e)

# ---------- 2. Split them by type ----------
def of_type(eventid):
    return [e for e in events if e.get("eventid") == eventid]

connects  = of_type("cowrie.session.connect")
fails     = of_type("cowrie.login.failed")
successes = of_type("cowrie.login.success")
commands  = of_type("cowrie.command.input")
downloads = of_type("cowrie.session.file_download")
logins    = fails + successes

# ---------- 3. Helper to print a "top 10" list ----------
def show_top(title, counter, n=10):
    print(f"\n=== {title} ===")
    for item, count in counter.most_common(n):
        print(f"{count:>7}  {item}")

# ---------- 4. Overview ----------
print("=== OVERVIEW ===")
print(f"Total events:        {len(events):,}")
print(f"Connections:         {len(connects):,}")
print(f"Unique attacker IPs: {len({e['src_ip'] for e in events}):,}")
print(f"Login attempts:      {len(logins):,}")
print(f"Successful logins:   {len(successes):,}")
print(f"Commands typed:      {len(commands):,}")
print(f"Download attempts:   {len(downloads):,}")

# ---------- 5. Top lists ----------
show_top("Connections per day (UTC)", Counter(e["timestamp"][:10] for e in connects), n=31)
show_top("Top attacker IPs", Counter(e["src_ip"] for e in connects))
show_top("Top usernames", Counter(e.get("username") for e in logins))
show_top("Top passwords", Counter(e.get("password") for e in logins))
show_top("Top username/password pairs", Counter(f"{e.get('username')} / {e.get('password')}" for e in logins))
show_top("Top commands", Counter(e.get("input", "")[:100] for e in commands))
show_top("Download URLs", Counter(e.get("url") for e in downloads))

# ---------- 6. Investigate ----------
print("\n=== Example 'download' event ===")
print(json.dumps(downloads[0], indent=2))

no_pw = [e for e in successes if e.get("password") is None]
if no_pw:
    print("\n=== Example login with no password ===")
    print(json.dumps(no_pw[0], indent=2))

show_top("Commands per day (UTC)", Counter(e["timestamp"][:10] for e in commands), n=31)