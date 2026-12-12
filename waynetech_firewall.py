import os
import random



# Hides pygame's welcome message in the console — must be set BEFORE importing pygame
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame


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

# ---------------------------------------------------------------------
#  CONSTANTS (Day 12) — UPPER_CASE names, never changed while running
# ---------------------------------------------------------------------

# The welcome recording sits in the same folder as this script
WELCOME_SOUND_FILE = os.path.join(os.path.dirname(__file__), "welcome.wav")

PROTOCOLS = ["TCP", "UDP", "ICMP", "SSH"]
TARGET_PORTS = [22, 80, 443, 3389, 8080]

NETWORK_PREFIX = "192.168.1."
MIN_OCTET = 10
MAX_OCTET = 250
MIN_PACKET_SIZE = 64
MAX_PACKET_SIZE = 2500

# Sensitivity modes (like difficulty levels in the Day 12 guessing game)
NORMAL_BLOCK_THRESHOLD = 40
PARANOID_BLOCK_THRESHOLD = 1

# Nested dictionary with firewall rules (Day 9)
FIREWALL_POLICY = {
    "blocked_ports": [3389, 8080],
    "max_safe_size": 1500,
    "threat_points": {
        "blocked_port": 40,
        "oversized_packet": 30,
        "suspicious_ssh": 50
    }
}


# ---------------------------------------------------------------------
#  1. HELPER FUNCTIONS — each does one thing and RETURNS the result
# ---------------------------------------------------------------------

def play_welcome():
    """Plays the welcome recording if the file exists. Doesn't wait for it to finish."""
    if not os.path.exists(WELCOME_SOUND_FILE):
        print("[BATCOMPUTER]: welcome.wav not found — starting silently.")
        return
    pygame.mixer.init()
    pygame.mixer.music.load(WELCOME_SOUND_FILE)
    pygame.mixer.music.play()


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


# ---------------------------------------------------------------------
#  2. RULES — each answers YES/NO (True/False)
# ---------------------------------------------------------------------

def is_blocked_port(packet, policy):
    """Returns True if the packet's port is on the blocked list."""
    return packet["port"] in policy["blocked_ports"]


def is_oversized(packet, policy):
    """Returns True if the packet is bigger than the safe size."""
    return packet["size"] > policy["max_safe_size"]


def is_suspicious_ssh(packet, policy):
    """Returns True if SSH traffic uses a port other than 22."""
    return packet["protocol"] == "SSH" and packet["port"] != 22


# Dictionary of functions (like the Day 10 calculator).
# Functions WITHOUT brackets = we store the functions themselves, not their results.
# Keys match FIREWALL_POLICY["threat_points"].
RULES = {
    "blocked_port": is_blocked_port,
    "oversized_packet": is_oversized,
    "suspicious_ssh": is_suspicious_ssh,
}


# ---------------------------------------------------------------------
#  3. ANALYSIS — calculates and RETURNS, prints nothing
# ---------------------------------------------------------------------

def inspect_packet(packet, policy):
    """Checks a packet against all rules. Returns (threat score, list of reasons)."""
    threat_score = 0
    reasons = []
    for rule_name in RULES:
        rule = RULES[rule_name]             # take the function out (no brackets)
        if rule(packet, policy):            # call it -> True/False
            threat_score += policy["threat_points"][rule_name]
            reasons.append(rule_name)
    return threat_score, reasons


def find_top_attacker(threat_log):
    """Returns (IP, score) of the most dangerous attacker, or ("", 0) if the log is empty."""
    if len(threat_log) == 0:
        return "", 0                        # early return — stop here

    top_ip = ""
    top_score = 0
    for ip in threat_log:
        score = threat_log[ip]
        if score > top_score:
            top_score = score
            top_ip = ip
    return top_ip, top_score


# ---------------------------------------------------------------------
#  4. PROGRAM — printing and talking to the user happens only here
# ---------------------------------------------------------------------

def run_scan_wave(block_threshold):
    """Runs one scan wave, prints the results and returns how many packets were blocked."""
    print("\n=== [BATCOMPUTER]: NEW WAYNETECH SCAN WAVE ===")
    threat_log = {}                         # LOCAL — exists only during this wave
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
                threat_log[ip] += score     # IP seen before -> add points
            else:
                threat_log[ip] = score      # new IP -> create entry
            blocked_count += 1
            print(f"   >>> BLOCKED! Reasons: {reasons}")

    top_ip, top_score = find_top_attacker(threat_log)
    if top_ip == "":
        print("\n[STATUS] Perimeter secure. Zero intrusions detected.")
    else:
        print(f"\n[ALARM] Detected {len(threat_log)} suspicious IP addresses")
        print(f"[ALARM] Top attacker: {top_ip} (Threat score: {top_score})")

    return blocked_count


def main():
    """Starts the Batcomputer and keeps scanning until the user stops."""
    play_welcome()
    print(BATCOMPUTER_LOGO)
    block_threshold = choose_mode()
    total_blocked = 0                       # session counter — local, passed back via return
    scanning = True

    while scanning:
        total_blocked += run_scan_wave(block_threshold)   # function RETURNS the count
        answer = input("Run another scan wave? y/n ").lower()
        if answer != "y":
            scanning = False

    print(f"[BATCOMPUTER]: Total packets blocked this session: {total_blocked}")
    print("[BATCOMPUTER]: Shutting down the defense grid")


main()
