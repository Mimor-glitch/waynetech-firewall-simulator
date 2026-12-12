import random

from prettytable import PrettyTable

from sound_system import SoundSystem


BATCOMPUTER_LOGO = r"""
       _==/          i     i          \==_
     /XX/            |\___/|            \XX\
   /XXXX\            |XXXXX|            /XXXX\
  |XXXXXX\_         _XXXXXXX_         _/XXXXXX|
 XXXXXXXXXXXxxxxxxxXXXXXXXXXXXxxxxxxxXXXXXXXXXXX
|XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX|
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
|XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX|
 XXXXXX/^^^^^\XXXXXXXXXXXXXXXXXXXXX/^^^^^\XXXXXX
  |XXX|       \XXX/^^\XXXXX/^^\XXX/       |XXX|
    \XX\       \X/    \XXX/    \X/       /XX/
       "\       "      \X/      "       /"
"""

WELCOME_SOUND = "welcome.wav"
ALERT_THRESHOLD = 100
SOUND_VOLUME = 1.0

PROTOCOLS = ["TCP", "UDP", "ICMP", "SSH"]
TARGET_PORTS = [22, 80, 443, 3389, 8080]

NETWORK_PREFIX = "192.168.1."
MIN_OCTET = 10
MAX_OCTET = 250
MIN_PACKET_SIZE = 64
MAX_PACKET_SIZE = 2500

NORMAL_BLOCK_THRESHOLD = 40
PARANOID_BLOCK_THRESHOLD = 1

FIREWALL_POLICY = {
    "blocked_ports": [3389, 8080],
    "max_safe_size": 1500,
    "threat_points": {
        "blocked_port": 40,
        "oversized_packet": 30,
        "suspicious_ssh": 50
    }
}


def generate_packet():
    """Creates one random network packet and returns it as a dictionary."""
    packet = {
        "source_ip": f"{NETWORK_PREFIX}{random.randint(MIN_OCTET, MAX_OCTET)}",
        "port": random.choice(TARGET_PORTS),
        "protocol": random.choice(PROTOCOLS),
        "size": random.randint(MIN_PACKET_SIZE, MAX_PACKET_SIZE),
    }
    return packet


def ask_packet_count():
    """Asks for a number of packets until the user types digits. Returns an int."""
    answer = input("How many packets do you want to scan? ")
    while not answer.isdigit():
        print("That's not a number! Try again.")
        answer = input("How many packets do you want to scan? ")
    return int(answer)


def choose_mode():
    """Asks for a sensitivity mode and returns the matching block threshold."""
    mode = input("Choose mode: 'normal' or 'paranoid': ").lower()
    while mode != "normal" and mode != "paranoid":
        mode = input("Type 'normal' or 'paranoid': ").lower()
    if mode == "paranoid":
        return PARANOID_BLOCK_THRESHOLD
    return NORMAL_BLOCK_THRESHOLD


def is_blocked_port(packet, policy):
    """Returns True if the packet's port is on the blocked list."""
    return packet["port"] in policy["blocked_ports"]


def is_oversized(packet, policy):
    """Returns True if the packet is bigger than the safe size."""
    return packet["size"] > policy["max_safe_size"]


def is_suspicious_ssh(packet, policy):
    """Returns True if SSH traffic uses a port other than 22."""
    return packet["protocol"] == "SSH" and packet["port"] != 22


RULES = {
    "blocked_port": is_blocked_port,
    "oversized_packet": is_oversized,
    "suspicious_ssh": is_suspicious_ssh,
}


def inspect_packet(packet, policy):
    """Checks a packet against all rules. Returns (threat score, list of reasons)."""
    threat_score = 0
    reasons = []
    for rule_name in RULES:
        rule = RULES[rule_name]
        if rule(packet, policy):
            threat_score += policy["threat_points"][rule_name]
            reasons.append(rule_name)
    return threat_score, reasons


def find_top_attacker(threat_log):
    """Returns (IP, score) of the most dangerous attacker, or ("", 0) if the log is empty."""
    if len(threat_log) == 0:
        return "", 0

    top_ip = ""
    top_score = 0
    for ip in threat_log:
        score = threat_log[ip]
        if score > top_score:
            top_score = score
            top_ip = ip
    return top_ip, top_score


def run_scan_wave(block_threshold, sound):
    """Runs one scan wave, prints the results and returns how many packets were blocked."""
    print("\n=== [BATCOMPUTER]: NEW WAYNETECH SCAN WAVE ===")
    threat_log = {}
    blocked_count = 0

    packet_count = ask_packet_count()
    for _ in range(packet_count):
        packet = generate_packet()
        score, reasons = inspect_packet(packet, FIREWALL_POLICY)

        print(f"[PKT] {packet['source_ip']}:{packet['port']} "
              f"({packet['protocol']}, {packet['size']}B) -> Threat: {score}")

        if score >= block_threshold:
            ip = packet["source_ip"]
            if ip in threat_log:
                threat_log[ip] += score
            else:
                threat_log[ip] = score
            blocked_count += 1
            print(f"   >>> BLOCKED! Reasons: {reasons}")
            if score >= ALERT_THRESHOLD:
                sound.play_alert()

    top_ip, top_score = find_top_attacker(threat_log)
    if top_ip == "":
        print("\n[STATUS] Perimeter secure. Zero intrusions detected.")
    else:
        print(f"\n[ALARM] Detected {len(threat_log)} suspicious IP addresses")
        table = PrettyTable()
        table.field_names = ["IP address", "Threat score"]
        for ip in threat_log:
            table.add_row([ip, threat_log[ip]])
        table.sortby = "Threat score"
        table.reversesort = True
        table.align = "l"
        print(table)
        print(f"[ALARM] Top attacker: {top_ip} (Threat score: {top_score})")

    return blocked_count


def main():
    """Starts the Batcomputer and keeps scanning until the user stops."""
    sound = SoundSystem()
    sound.volume = SOUND_VOLUME
    sound.play(WELCOME_SOUND)
    print(BATCOMPUTER_LOGO)

    block_threshold = choose_mode()
    total_blocked = 0
    wave_number = 0
    session_table = PrettyTable()
    session_table.field_names = ["Wave", "Blocked"]
    scanning = True

    while scanning:
        wave_number += 1
        blocked = run_scan_wave(block_threshold, sound)
        total_blocked += blocked
        session_table.add_row([wave_number, blocked])
        answer = input("Run another scan wave? y/n ").lower()
        if answer != "y":
            scanning = False

    print("\n=== [BATCOMPUTER]: SESSION SUMMARY ===")
    print(session_table)
    print(f"[BATCOMPUTER]: Total packets blocked this session: {total_blocked}")
    print("[BATCOMPUTER]: Shutting down the defense grid")
    sound.wait()


main()
