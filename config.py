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
GOODBYE_SOUND = "goodbye.wav"
ALERT_THRESHOLD = 100
SOUND_VOLUME = 1.0

PROTOCOLS = ("TCP", "UDP", "ICMP", "SSH")
TARGET_PORTS = (22, 80, 443, 3389, 8080)

NETWORK_PREFIX = "192.168.1."
MIN_OCTET = 10
MAX_OCTET = 250
MIN_PACKET_SIZE = 64
MAX_PACKET_SIZE = 2500

NORMAL_BLOCK_THRESHOLD = 40
PARANOID_BLOCK_THRESHOLD = 1

FIREWALL_POLICY = {
    "blocked_ports": (3389, 8080),
    "max_safe_size": 1500,
    "threat_points": {
        "blocked_port": 40,
        "oversized_packet": 30,
        "suspicious_ssh": 50
    }
}
