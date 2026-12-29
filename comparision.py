import json
from collections import defaultdict

MY_IPS = {"58.84.60.71"}
CUTOFF = "2026-12-21T15:30"   # when you made Cowrie more realistic (UTC)

stats = {p: defaultdict(int) for p in ("before", "after")}
days = {p: set() for p in ("before", "after")}
session_cmds = {p: defaultdict(int) for p in ("before", "after")}

with open("cowrie.json", encoding="utf-8", errors="replace") as f:
    for line in f:
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("src_ip") in MY_IPS:
            continue

        period = "before" if e["timestamp"] < CUTOFF else "after"
        s = stats[period]
        days[period].add(e["timestamp"][:10])
        eid = e.get("eventid")

        if eid == "cowrie.session.connect":
            s["connections"] += 1
        elif eid == "cowrie.login.failed":
            s["failed"] += 1
        elif eid == "cowrie.login.success":
            s["success"] += 1
        elif eid == "cowrie.command.input":
            s["commands"] += 1
            session_cmds[period][e["session"]] += 1
        elif eid == "cowrie.session.file_download" and e.get("url"):
            s["real_downloads"] += 1

print(f"{'':28}{'BEFORE':>12}{'AFTER':>12}")
for period in ("before", "after"):
    s = stats[period]
    n_days = max(len(days[period]), 1)
    logins = s["failed"] + s["success"]
    s["days"] = n_days
    s["connections_per_day"] = round(s["connections"] / n_days)
    s["login_success_rate_%"] = round(100 * s["success"] / logins, 1) if logins else 0
    s["sessions_with_commands"] = len(session_cmds[period])
    s["avg_commands_per_session"] = (
        round(s["commands"] / len(session_cmds[period]), 1) if session_cmds[period] else 0
    )

rows = ["days", "connections", "connections_per_day", "success", "failed",
        "login_success_rate_%", "sessions_with_commands", "avg_commands_per_session",
        "real_downloads"]
for r in rows:
    print(f"{r:28}{stats['before'][r]:>12}{stats['after'][r]:>12}")