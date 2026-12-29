# SSH Honeypot: Capturing and Analysing Real-World Attacks

A Cowrie SSH honeypot deployed on Azure for 12 days (17–28 Dec 2026), capturing
36,245 connections, 3 confirmed malware samples, and a before/after experiment
on honeypot realism.

![Dashboard screenshot](screenshots/dashboard.png)

**Dashboard:** not publicly deployed, local only. See [Running the dashboard locally](#running-the-dashboard-locally).

---

## Overview
- **What:** a fake SSH server that lets attackers "log in", records everything
  they do, and runs nothing real.
- **Why:** to study how automated attacks on internet-facing servers actually behave.
- **Stack:** Azure VM (Ubuntu 24.04) · Cowrie in Docker · Python (analysis) ·
  React + Vite (dashboard)

## Architecture

```
Internet bots ──► port 22     ──► Cowrie (Docker container) ──► JSON logs
Me (my IP only) ──► port 22222 ──► real SSH (key-only)

Logs ──► Python scripts ──► summary.json / attackers.json ──► React dashboard
```

## Setup and hardening
- Real SSH moved to port 22222, key-only login, firewall restricted to my IP
- Cowrie isolated in a Docker container, logs kept in Docker volumes
- Port 22 forwarded to Cowrie (`-p 22:2222`)
- Captured malware never executed; analysed by hash and file type only

## Key findings

| Metric | Value |
|---|---|
| Total connections | 36,245 |
| Unique attacker IPs | 1,393 |
| Top network (first 4 days) | AS198364 BANATSYNC SRL, 78.6% of connections |
| Most common password | `123456` |
| Most common command | `uname -s -v -n -r -m` (system fingerprinting) |

1. **One operator dominated early traffic.** 13 IPs in `77.239.124.x` on one
   network made 78.6% of connections in the first 4 days.
2. **Bots test whether the server is real.** They ran shell-fidelity checks
   (arithmetic expansion, `$$`, subshell scoping, creating and running a script)
   before deploying anything.
3. **Persistence attempts.** Attackers tried to plant 3 SSH public keys
   for password-less re-entry.
4. **Attack style shifted** from password spraying (~1 command per visit, 18 Dec)
   to post-login probing (~9 per visit, 20 Dec).

## Experiment: does honeypot realism change attacker behaviour?

On 21 Dec I replaced Cowrie's default accept-almost-anything login with 4 realistic
weak passwords and renamed the host from `svr04` to `web-prod-01`.

| | Before (5 days) | After (8 days) |
|---|---|---|
| Connections per day | 1,740 | 3,443 |
| Login success rate | 97.9% | 5.6% |
| Sessions with commands | 7,471 | 98 |
| Avg commands per session | 5.1 | 20.7 |
| Internet-fetched payloads | 0 | 1 |

**Result:** far fewer bots got in, but the ones that did stayed ~4× longer,
and the honeypot captured its first fetched payload.

## Malware captured

| SHA-256 (short) | Size | Type | VirusTotal detections | Category |
|---|---|---|---|---|
| `94f2e4d8…` | 28.90 MB | ELF 64-bit, dynamically linked | 49/64 | Miner / trojan / PUA (miner.multiverze) |
| `aa851902…` | 608 KB | ELF 64-bit, dynamically linked | 41/65 | Flagged, no vendor consensus (static analysis found no malicious behavior) |
| `6001719…` | 8.06 MB | ELF 64-bit, Go, statically linked | 18/64 | Trojan / miner / downloader (trojan.mgil) |
| `e374a7ad…` | 512 B | ELF 64-bit, statically linked | 0/64 | Undetected — likely stager or execution test |
| `f74a8b06…` | 348 B | ELF 32-bit (Intel 80386) | 0/65 | Undetected — likely stager or execution test |

Automated family labels were generic (e.g. `multiverze`, `elf64`), so samples
are classified by category rather than family. Vendor-pool size (64 vs. 65)
differs between scans, so detection counts aren't directly comparable across
rows without their denominators.

## Limitations
- One honeypot, one region, 12 days: results may not generalise
- Before/after periods differ in length and attack campaigns vary week to week
- IP geolocation shows where machines are, not where attackers are
- Cowrie emulates a shell, so sophisticated bots can still detect it

## Ethics and safety
- Attacker IPs in published data are masked (e.g. `77.239.124.x`); many belong
  to compromised machines whose owners are innocent
- No malware files are published, only hashes and metadata
- Raw logs are not included in this repository

## What I learned
- Real SSH normally listens on port 22. Moving it to a non-standard port
  (22222) and putting Cowrie on port 22 instead works as bait — automated
  scanners hit the honeypot by default, not the real server.
- SSH key authentication uses a public/private keypair instead of a password;
  I used this for the real SSH port instead of a login.
- My ISP changes my public IP occasionally, which silently broke the firewall
  rule restricting real SSH to "my IP" and caused connection-timed-out errors.
  Fixed by updating the allowed source IP on the VM whenever mine changed.
- Honeypot realism changes attacker behaviour: when Cowrie accepted almost
  any password, it was a dead giveaway that it was fake, and no one installed
  malware. Once I restricted it to 4 believable passwords and renamed the host
  to `web-prod-01`, attackers actually deployed malware.
- Learned to trace a captured file's SHA-256 hash on VirusTotal to see vendor
  detections and category, without ever running the file myself.

## Running the dashboard locally

The dashboard is a static site: a Python script turns `cowrie.json` into JSON
files, and a Vite/React app reads them. There's no backend and no live
connection to the honeypot VM, so running it locally is just:

**Prerequisites:** Python 3, Node.js 18+ (`node -v` to check), `cowrie.json`
and `attackers.json` present in the repo root (not committed — see
[Ethics and safety](#ethics-and-safety)).

```bash
# 1. From the repo root: build dashboard/public/data/summary.json
#    and dashboard/public/data/attackers.json from the raw logs
python export_summary.py

# 2. Install the dashboard's dependencies (first time only)
cd dashboard
npm install

# 3. Start the dev server
npm run dev
```

Open the URL it prints (typically `http://localhost:5173`). Re-run step 1
any time `cowrie.json` changes — the dashboard reads the JSON files live, so
a page refresh picks up new data without restarting `npm run dev`.

To check the production build compiles cleanly (optional, doesn't need to be
served anywhere): `npm run build` from inside `dashboard/`.

## Repository structure

```
analyze.py          # overview stats, top passwords/commands
geo.py               # IP → country / ASN lookup
comparision.py       # before/after experiment
find_files.py        # how each captured file arrived
export_summary.py    # builds the dashboard's JSON
dashboard/           # React + Vite dashboard
```
