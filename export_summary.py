"""
Builds dashboard/public/data/summary.json from cowrie.json, and copies
attackers.json next to it, so the React dashboard has everything it needs
as static JSON (no backend/server required).

Run from the honeypot/ folder:
    python export_summary.py
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

IPV4_RE = re.compile(r"\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.)\d{1,3}\b")

MY_IPS = {"58.84.60.71", "58.84.62.97"}   # your own IP(s) -- excluded so your tests don't count as attacks
TOP_N = 10
LONGEST_SESSIONS_N = 20
HARDENING_CUTOFF = "2026-12-21T15:30"   # Cowrie was restricted to 4 passwords and renamed web-prod-01 here (UTC)

SRC_DIR = Path(__file__).parent
OUT_DIR = SRC_DIR / "dashboard" / "public" / "data"

# Captured-malware metadata, curated by hand from `file *` output (hash.png)
# and VirusTotal lookups (virustotal/*.png). No binaries are stored or
# published -- metadata only, as requested.
MALWARE_SAMPLES = [
    {
        "hash": "6001719093f9674e18bf0aa89dc3d814847039ce4028a28fef9b3e430e44cb2f",
        "size": "8.06 MB",
        "type": "ELF 64-bit (x86-64, statically linked, stripped)",
        "detections": "18/64",
        "category": "Trojan / miner / downloader (trojan.mgil)",
    },
    {
        "hash": "94f2e4d8d4436874785cd14e6e6d403507b8750852f7f2040352069a75da4c00",
        "size": "28.90 MB",
        "type": "ELF 64-bit (x86-64, dynamically linked, stripped)",
        "detections": "49/64",
        "category": "Miner / trojan / PUA (miner.multiverze)",
    },
    {
        "hash": "aa85190274311673a61039d434c6b30a0f694ce645a0340f0c11424d0eff8f87",
        "size": "608 KB",
        "type": "ELF 64-bit (x86-64, dynamically linked)",
        "detections": "41/65",
        "category": "Flagged, no vendor consensus (static analysis found no malicious behavior)",
    },
    {
        "hash": "e374a7ad447d2cf791ecae122894a51ba723901ea132e7fa16cd47c44e4a1769",
        "size": "512 B",
        "type": "ELF 64-bit (x86-64, statically linked, stripped)",
        "detections": "0 detections",
        "category": "Undetected",
    },
    {
        "hash": "f74a8b06db4f8f48f4a19ea5c01bade2a0dfb9290c4ed04a3f1a3eaa298a843d",
        "size": "348 B",
        "type": "ELF 32-bit (Intel 80386, statically linked, stripped)",
        "detections": "0 detections",
        "category": "Undetected",
    },
]


def is_mine(event):
    """True for events that come from my own IP."""
    return event.get("src_ip") in MY_IPS


def mask_ip(ip):
    """77.239.124.220 -> 77.239.124.x -- published data never shows a full attacker IP."""
    if not ip or "." not in ip:
        return ip
    octets = ip.split(".")
    octets[-1] = "x"
    return ".".join(octets)


def mask_ips_in_text(text):
    """
    Attacker-typed commands sometimes embed IPv4 addresses (C2 hosts, scan
    targets, etc). Mask those too, the same way, so no third-party IP is
    published in full either.
    """
    if not text:
        return text
    return IPV4_RE.sub(lambda m: m.group(1) + "x", text)


def load_events():
    events = []
    with open(SRC_DIR / "cowrie.json", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if is_mine(e):
                continue
            events.append(e)
    return events


def top_list(counter, n=TOP_N):
    """[{"value": ..., "count": ...}, ...] -- plain JSON, easy for Recharts to consume."""
    return [{"value": value, "count": count} for value, count in counter.most_common(n)]


def build_overview(events, connects, logins, successes, commands, downloads):
    return {
        "totalEvents": len(events),
        "connections": len(connects),
        "uniqueAttackerIps": len({e["src_ip"] for e in events if "src_ip" in e}),
        "loginAttempts": len(logins),
        "successfulLogins": len(successes),
        "commandsTyped": len(commands),
        "downloadAttempts": len(downloads),
        "dataUpTo": max((e["timestamp"] for e in events if e.get("timestamp")), default=None),
    }


def build_daily_series(connects, commands):
    """One row per day so the dashboard can draw a single line chart with two lines."""
    conn_per_day = Counter(e["timestamp"][:10] for e in connects)
    cmd_per_day = Counter(e["timestamp"][:10] for e in commands)
    days = sorted(set(conn_per_day) | set(cmd_per_day))
    return [
        {"date": day, "connections": conn_per_day.get(day, 0), "commands": cmd_per_day.get(day, 0)}
        for day in days
    ]


def build_sessions(events):
    """Group every event by session id, in timestamp order, to replay later."""
    sessions = defaultdict(list)
    for e in events:
        session_id = e.get("session")
        if session_id:
            sessions[session_id].append(e)
    for session_id in sessions:
        sessions[session_id].sort(key=lambda e: e["timestamp"])
    return sessions


def write_masked_attackers():
    """Copy attackers.json into the dashboard data folder with each IP's last octet masked."""
    with open(SRC_DIR / "attackers.json", encoding="utf-8") as f:
        attackers = json.load(f)
    for a in attackers:
        a["ip"] = mask_ip(a.get("ip"))
    with open(OUT_DIR / "attackers.json", "w", encoding="utf-8") as f:
        json.dump(attackers, f, indent=2)


def build_before_after(events, cutoff=HARDENING_CUTOFF):
    """
    Same comparison comparision.py prints to the terminal, but as JSON for the
    dashboard: one block of stats for before the hardening change and one for
    after it, split at `cutoff` (a Cowrie config change, not just a log window).
    """
    stats = {p: defaultdict(int) for p in ("before", "after")}
    days = {p: set() for p in ("before", "after")}
    session_cmds = {p: defaultdict(int) for p in ("before", "after")}

    for e in events:
        period = "before" if e["timestamp"] < cutoff else "after"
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
            s["realDownloads"] += 1
        elif eid == "cowrie.session.file_upload":
            s["fileUploads"] += 1

    result = {}
    for period in ("before", "after"):
        s = stats[period]
        n_days = max(len(days[period]), 1)
        logins = s["failed"] + s["success"]
        result[period] = {
            "days": n_days,
            "connections": s["connections"],
            "connectionsPerDay": round(s["connections"] / n_days),
            "loginSuccesses": s["success"],
            "loginFailures": s["failed"],
            "loginSuccessRatePct": round(100 * s["success"] / logins, 1) if logins else 0,
            "sessionsWithCommands": len(session_cmds[period]),
            "avgCommandsPerSession": (
                round(s["commands"] / len(session_cmds[period]), 1) if session_cmds[period] else 0
            ),
            "realDownloads": s["realDownloads"],
            "fileUploads": s["fileUploads"],
        }
    result["cutoff"] = cutoff
    return result


def build_longest_sessions(sessions, n=LONGEST_SESSIONS_N):
    """
    The longest attacker sessions, by duration (from cowrie.session.closed),
    with their command sequence for the replay panel.
    """
    closed_by_session = {}
    for session_id, session_events in sessions.items():
        for e in session_events:
            if e.get("eventid") == "cowrie.session.closed":
                closed_by_session[session_id] = e
                break

    ranked = sorted(
        closed_by_session.items(),
        key=lambda item: item[1].get("duration_ms", 0),
        reverse=True,
    )[:n]

    result = []
    for session_id, closed_event in ranked:
        session_events = sessions[session_id]
        first_event = session_events[0]
        commands = [
            {"timestamp": e["timestamp"], "input": mask_ips_in_text(e.get("input", ""))}
            for e in session_events
            if e.get("eventid") == "cowrie.command.input"
        ]
        login = next(
            (e for e in session_events if e.get("eventid") in ("cowrie.login.success", "cowrie.login.failed")),
            None,
        )
        result.append({
            "session": session_id,
            "srcIp": mask_ip(first_event.get("src_ip")),
            "startTime": first_event["timestamp"],
            "durationMs": closed_event.get("duration_ms", 0),
            "username": login.get("username") if login else None,
            "password": login.get("password") if login else None,
            "loginSuccess": login.get("eventid") == "cowrie.login.success" if login else None,
            "commands": commands,
        })
    return result


def main():
    events = load_events()

    connects = [e for e in events if e.get("eventid") == "cowrie.session.connect"]
    fails = [e for e in events if e.get("eventid") == "cowrie.login.failed"]
    successes = [e for e in events if e.get("eventid") == "cowrie.login.success"]
    commands = [e for e in events if e.get("eventid") == "cowrie.command.input"]
    downloads = [e for e in events if e.get("eventid") == "cowrie.session.file_download"]
    logins = fails + successes

    summary = {
        "overview": build_overview(events, connects, logins, successes, commands, downloads),
        "dailySeries": build_daily_series(connects, commands),
        "topUsernames": top_list(Counter(e.get("username") for e in logins if e.get("username"))),
        "topPasswords": top_list(Counter(e.get("password") for e in logins if e.get("password"))),
        "topCredentialPairs": top_list(
            Counter(f"{e.get('username')} / {e.get('password')}" for e in logins
                    if e.get("username") or e.get("password"))
        ),
        "topCommands": top_list(
            Counter(mask_ips_in_text(e.get("input", ""))[:200] for e in commands if e.get("input"))
        ),
        "longestSessions": build_longest_sessions(build_sessions(events)),
        "beforeAfter": build_before_after(events),
        "malwareSamples": MALWARE_SAMPLES,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    write_masked_attackers()

    print(f"Wrote {OUT_DIR / 'summary.json'}")
    print(f"Wrote masked attackers.json -> {OUT_DIR / 'attackers.json'}")
    print(f"Events kept: {len(events):,} (excluded your IPs)")


if __name__ == "__main__":
    main()
