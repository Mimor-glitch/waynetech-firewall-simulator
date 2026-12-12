# 🦇 WayneTech Perimeter Firewall — IDS Simulator

> *"Gotham never sleeps. Neither does the defense grid."*

A Batman-themed **Intrusion Detection System (IDS) and firewall simulator** written in pure Python. The Batcomputer generates randomized network traffic, inspects every packet against a configurable security policy, scores the threats, and reports the most dangerous attacker of each scan wave — with a voice greeting on startup and an alarm when things get serious.

Built step by step while learning Python with the *100 Days of Code* bootcamp. Each stage of the course left its mark on the code — see the [Development Log](#-development-log).

---

## ✨ Features

- **Traffic simulation:** generates mock packets with random source IPs, target ports, protocols (`TCP`, `UDP`, `ICMP`, `SSH`) and payload sizes.
- **Rule-based packet inspection:** every packet is checked against all rules, so one packet can trigger several violations at once.
- **Pluggable rules:** each rule is a standalone function stored in a `RULES` dictionary. Adding a new rule takes one function and one line.
- **Threat scoring:** weighted points per violation. Repeat offenders accumulate points within a wave.
- **Sensitivity modes:** `normal` blocks packets scoring 40+ points, while `paranoid` blocks anything suspicious at all.
- **Table reports:** each wave ends with a threat table sorted from the most dangerous IP, and the session ends with a per-wave summary.
- **Sound system:** a voice greeting on startup and an alarm for high-threat packets (100+ points).
- **Input validation:** the program never crashes on bad input. It just asks again.

---

## 🖥️ Demo

```
=== [BATCOMPUTER]: NEW WAYNETECH SCAN WAVE ===
How many packets do you want to scan? 6
[PKT] 192.168.1.12:443 (TCP, 883B) -> Threat: 0
[PKT] 192.168.1.106:22 (SSH, 302B) -> Threat: 0
[PKT] 192.168.1.71:80 (TCP, 1117B) -> Threat: 0
[PKT] 192.168.1.146:80 (TCP, 1301B) -> Threat: 0
[PKT] 192.168.1.215:22 (SSH, 2461B) -> Threat: 30
   >>> BLOCKED! Reasons: ['oversized_packet']
[PKT] 192.168.1.34:8080 (SSH, 1325B) -> Threat: 90
   >>> BLOCKED! Reasons: ['blocked_port', 'suspicious_ssh']

[ALARM] Detected 2 suspicious IP addresses
+---------------+--------------+
| IP address    | Threat score |
+---------------+--------------+
| 192.168.1.34  | 90           |
| 192.168.1.215 | 30           |
+---------------+--------------+
[ALARM] Top attacker: 192.168.1.34 (Threat score: 90)
Run another scan wave? y/n n

=== [BATCOMPUTER]: SESSION SUMMARY ===
+------+---------+
| Wave | Blocked |
+------+---------+
|  1   |    2    |
+------+---------+
[BATCOMPUTER]: Total packets blocked this session: 2
[BATCOMPUTER]: Shutting down the defense grid
```

---

## 🔍 How It Works

| Rule | Triggers when… | Points |
|---|---|---|
| `blocked_port` | the target port is on the blocklist (`3389`, `8080`) | 40 |
| `oversized_packet` | the payload exceeds the MTU safety limit (`> 1500B`) | 30 |
| `suspicious_ssh` | `SSH` traffic is routed through a non-standard port (`!= 22`) | 50 |

Points from all violated rules are added up. A packet is **blocked** when its score reaches the threshold of the chosen mode. At **100+ points**, the alarm goes off.

| Mode | Blocks from |
|---|---|
| `normal` | 40 points |
| `paranoid` | 1 point |

---

## 📁 Project Structure

```
waynetech-firewall-simulator/
├── waynetech_firewall.py   # main program: rules, inspection, scan waves
├── sound_system.py         # SoundSystem class: greeting and alarm playback
├── welcome.wav             # "Welcome, Mr. Wayne."
├── alert.wav               # high-threat alarm
└── README.md
```

---

## 🚀 Getting Started

### Requirements
- Python 3.x
- [`prettytable`](https://pypi.org/project/prettytable/): report tables
- [`pygame`](https://pypi.org/project/pygame/): sound (on the newest Python versions use [`pygame-ce`](https://pypi.org/project/pygame-ce/) instead)

### Installation

```bash
git clone https://github.com/Mimor-glitch/waynetech-firewall-simulator.git
cd waynetech-firewall-simulator
pip install prettytable pygame
python waynetech_firewall.py
```

Choose a sensitivity mode, enter how many packets to scan, and watch the Batcomputer work. No speakers? No problem: the program detects that and runs silently.

---

## 📜 Development Log

The project grows together with my Python skills. Each version reflects what I learned at that stage of the course.

### v0.1: First Patrol *(Day 9)*
- First working simulator: random packets, three detection rules, threat scoring
- Security policy stored as a **nested dictionary**
- Interactive multi-wave loop in the terminal

### v0.2: Clean Code *(Days 10 & 12)*
- Refactored into **functions that return values** instead of printing, with logic separated from output
- **Multiple return values**, **early returns** and **docstrings**
- Rules turned into **functions stored in a dictionary**, so `inspect_packet` checks every rule in one loop
- **Scope:** everything moved into `main()`, with no global variables and no `global` keyword
- **Constants** in `UPPER_CASE` instead of magic numbers
- New: sensitivity modes, input validation and a session counter
- Fixed: repeat offenders now accumulate points instead of overwriting them

### v0.3: The Batcomputer Speaks *(Day 16)*
- Introduction to **object-oriented programming**: creating objects, setting attributes, calling methods
- Third-party packages from **PyPI**: threat reports as sorted `PrettyTable` tables
- **`SoundSystem` class** in its own module, used through its documented interface
- Voice greeting on startup and an alarm for high-threat packets
- Session summary table with blocked packets per wave

---

## 🗺️ Roadmap

- [ ] **Day 17:** custom classes `Packet` and `Firewall`, and the code split into modules
- [ ] Track repeat attackers **across** scan waves
- [ ] Save blocked-packet logs to files (`CSV` / `JSON`)
- [ ] Load the firewall policy from an external `JSON` file
- [ ] **Noir GUI** in Tkinter: rain on the windows, case files and one red accent

---

## ⚠️ Disclaimer

This is an **educational simulator**. It generates fake traffic and does not inspect or block real network packets. It is a non-commercial fan project and is not affiliated with DC Comics or Warner Bros.
