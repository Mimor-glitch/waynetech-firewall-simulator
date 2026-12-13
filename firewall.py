def is_blocked_port(packet, policy):
    """Returns True if the packet's port is on the blocked list."""
    return packet.port in policy["blocked_ports"]


def is_oversized(packet, policy):
    """Returns True if the packet is bigger than the safe size."""
    return packet.size > policy["max_safe_size"]


def is_suspicious_ssh(packet, policy):
    """Returns True if SSH traffic uses a port other than 22."""
    return packet.protocol == "SSH" and packet.port != 22


RULES = {
    "blocked_port": is_blocked_port,
    "oversized_packet": is_oversized,
    "suspicious_ssh": is_suspicious_ssh,
}


class Firewall:
    """Inspects network packets against security rules and tracks threats."""

    def __init__(self, policy, block_threshold):
        """Initializes the firewall with a policy, block threshold, and empty logs."""
        self.policy = policy
        self.block_threshold = block_threshold
        self.threat_log = {}
        self.session_log = {}
        self.blocked_count = 0
        self.total_blocked = 0

    def inspect(self, packet):
        """Checks a packet against all rules. Returns (threat score, list of reasons)."""
        threat_score = 0
        reasons = []
        for rule_name in RULES:
            rule = RULES[rule_name]
            if rule(packet, self.policy):
                threat_score += self.policy["threat_points"][rule_name]
                reasons.append(rule_name)
        return threat_score, reasons

    def should_block(self, score):
        """Returns True if the threat score meets or exceeds the block threshold."""
        return score >= self.block_threshold

    def log_threat(self, ip, score):
        """Logs a blocked IP's threat score, updates wave appearances, and increments counters."""
        if ip not in self.threat_log:
            if ip in self.session_log:
                self.session_log[ip] += 1
            else:
                self.session_log[ip] = 1
            self.threat_log[ip] = score
        else:
            self.threat_log[ip] += score

        self.blocked_count += 1
        self.total_blocked += 1

    def top_attacker(self):
        """Returns (IP, score) of the most dangerous attacker, or ('', 0) if the log is empty."""
        if len(self.threat_log) == 0:
            return "", 0

        top_ip = ""
        top_score = 0
        for ip in self.threat_log:
            score = self.threat_log[ip]
            if score > top_score:
                top_score = score
                top_ip = ip
        return top_ip, top_score

    def new_wave(self):
        """Resets the per-wave threat log and blocked packet counter."""
        self.threat_log = {}
        self.blocked_count = 0

    def repeat_offenders(self):
        """Returns a list of IP addresses seen in more than one scan wave."""
        return [ip for ip, waves in self.session_log.items() if waves > 1]
