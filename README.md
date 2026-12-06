# WayneTech Perimeter Firewall — IDS Simulator

A lightweight, Batman-themed Intrusion Detection System (IDS) and network firewall simulator built in pure Python. The tool generates randomized network traffic, inspects incoming packets against a configurable security policy, and flags high-risk source IPs.

## Features
- **Traffic Simulation:** Dynamically generates mock network packets containing randomized source IPv4 addresses, target ports, protocols (`TCP`, `UDP`, `ICMP`, `SSH`), and payload sizes.
- **Rule-Based Packet Inspection:** Evaluates each packet independently against nested firewall policies to detect multiple simultaneous violations:
  - **Blocked Ports:** Flags traffic hitting restricted ports (e.g., `3389`, `8080`).
  - **Oversized Payloads:** Detects packets exceeding the standard MTU safety threshold (`> 1500B`).
  - **Suspicious SSH Tunnels:** Identifies `SSH` protocol traffic routed through non-standard ports (`!= 22`).
- **Threat Scoring & Incident Reporting:** Assigns weighted threat scores to malicious traffic, logs flagged source IPs, and automatically identifies the highest-risk attacker at the end of each scan wave.
- **Interactive CLI Loop:** Supports continuous multi-wave scanning sessions directly from the terminal.

## Requirements
- Python 3.x (uses only the built-in `random` module — zero external dependencies).

## Usage
Clone the repository and run the script from your terminal:

```bash
git clone [https://github.com/Mimor-glitch/waynetech-firewall-simulator.git](https://github.com/Mimor-glitch/waynetech-firewall-simulator.git)
cd waynetech-firewall-simulator
python waynetech_firewall.py
```

Enter the number of packets to inspect per wave and review the real-time console alerts and threat summary.

## Future Improvements
- Exporting blocked packet logs to `JSON` / `CSV` files.
- Adding custom rule configuration via external `JSON` policy files.
- Expanding detection logic to track repeated attacks from the same IP across multiple waves.
