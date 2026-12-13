import random

from config import (
    MAX_OCTET,
    MAX_PACKET_SIZE,
    MIN_OCTET,
    MIN_PACKET_SIZE,
    NETWORK_PREFIX,
    PROTOCOLS,
    TARGET_PORTS,
)


class Packet:
    """Represents a single randomly generated network packet."""

    def __init__(self):
        """Initializes a packet with random IP, port, protocol, and size."""
        self.source_ip = f"{NETWORK_PREFIX}{random.randint(MIN_OCTET, MAX_OCTET)}"
        self.port = random.choice(TARGET_PORTS)
        self.protocol = random.choice(PROTOCOLS)
        self.size = random.randint(MIN_PACKET_SIZE, MAX_PACKET_SIZE)

    def describe(self):
        """Returns a formatted string describing the packet."""
        return f"{self.source_ip}:{self.port} ({self.protocol}, {self.size}B)"
