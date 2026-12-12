# WayneTech Perimeter Firewall — IDS Simulator

A lightweight, Batman-themed Intrusion Detection System (IDS) and network firewall simulator built in pure Python. The tool generates randomized network traffic, inspects incoming packets against a configurable security policy, and flags high-risk source IPs.

## Features
- **Traffic Simulation:** Dynamically generates mock network packets containing randomized source IPv4 addresses, target ports, protocols (`TCP`, `UDP`, `ICMP`, `SSH`), and payload sizes.
- **Rule-Based Packet Inspection:** Each detection rule is a standalone function stored in a `RULES` dictionary, so new rules can be added without touching the inspection logic. Every packet is checked against all rules to detect multiple simultaneous violations:
  - **Blocked Ports:** Flags traffic hitting restricted ports (e.g., `3389`, `8080`).
  - **Oversized Payloads:** Detects packets exceeding the standard MTU safety threshold (`> 1500B`).
  - **Suspicious SSH Tunnels:** Identifies `SSH` protocol traffic routed through non-standard ports (`!= 22`).
- **Sensitivity Modes:** Choose `normal` mode (blocks packets scoring 40+ points) or `paranoid` mode (blocks anything with a non-zero threat score).
- **Threat Scoring & Incident Reporting:** Assigns weighted threat scores to malicious traffic, accumulates scores for repeat offenders within a scan wave, and identifies the highest-risk attacker at the end of each wave.
- **Session Statistics:** Tracks the total number of blocked packets across all scan waves and reports it on shutdown.
- **Voice Greeting:** Plays a recorded "Welcome, Mr. Wayne." on startup (`welcome.wav`); runs silently if the file is missing.
- **Interactive CLI Loop:** Supports continuous multi-wave scanning sessions directly from the terminal, with input validation.

## Concepts Practiced
Built while following the *100 Days of Code: The Complete Python Pro Bootcamp* by Dr. Angela Yu:
- **Day 9** — nested dictionaries and lists (`FIREWALL_POLICY`)
- **Day 10** — functions with return values, multiple return values, early returns, docstrings, and functions stored in a dictionary (`RULES`)
- **Day 12** — local vs. global scope, avoiding `global` by passing values through `return`, and `UPPER_CASE` constants

## Requirements
- Python 3.x
- [`pygame`](https://pypi.org/project/pygame/) (or `pygame-ce`) for the voice greeting:

```bash
pip install pygame
```

## Usage
Clone the repository, install the requirements and run the script from your terminal:

```bash
git clone https://github.com/Mimor-glitch/waynetech-firewall-simulator.git
cd waynetech-firewall-simulator
python waynetech_firewall.py
```

Choose a sensitivity mode, enter the number of packets to inspect per wave, and review the real-time console alerts and threat summary.

## Future Improvements
- Exporting blocked packet logs to `JSON` / `CSV` files.
- Adding custom rule configuration via external `JSON` policy files.
- Tracking repeated attacks from the same IP across multiple waves.
