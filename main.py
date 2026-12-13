from prettytable import PrettyTable

from config import (
    ALERT_THRESHOLD,
    BATCOMPUTER_LOGO,
    FIREWALL_POLICY,
    GOODBYE_SOUND,
    NORMAL_BLOCK_THRESHOLD,
    PARANOID_BLOCK_THRESHOLD,
    SOUND_VOLUME,
    WELCOME_SOUND,
)
from firewall import Firewall
from packet import Packet
from radar import Radar
from sound_system import SoundSystem

FRAME_MS = 30
FRAMES_PER_PACKET = 4
MAX_PACKETS = 500


class ScanSession:
    """Runs the whole firewall session live: one packet every few radar frames."""

    def __init__(self, sound):
        """Prepares the radar, the counters and the session table."""
        self.sound = sound
        self.radar = Radar()
        self.firewall = None
        self.running = True
        self.frame = 0
        self.wave_number = 0
        self.wave_in_progress = False
        self.packets_left = 0
        self.packets_total = 0
        self.session_threats = {}
        self.session_table = PrettyTable()
        self.session_table.field_names = ["Wave", "Scanned", "Blocked"]

    def choose_mode(self):
        """Asks for a sensitivity mode in a dialog. Returns the block threshold or None."""
        mode = self.radar.ask_text("Sensitivity mode", "Type 'normal' or 'paranoid':")
        while mode is not None and mode.lower() not in ("normal", "paranoid"):
            mode = self.radar.ask_text("Sensitivity mode", "Only 'normal' or 'paranoid', please:")
        if mode is None:
            return None
        if mode.lower() == "paranoid":
            return PARANOID_BLOCK_THRESHOLD
        return NORMAL_BLOCK_THRESHOLD

    def start(self):
        """Starts the session and keeps the radar running until it ends."""
        block_threshold = self.choose_mode()
        if block_threshold is None:
            self.finish()
            return
        self.firewall = Firewall(FIREWALL_POLICY, block_threshold)
        self.radar.on_click(self.finish)
        self.start_wave()
        if self.running:
            self.tick()
            self.radar.mainloop()
        self.finish()

    def start_wave(self):
        """Asks how many packets to scan and starts a new wave."""
        count = self.radar.ask_number("New scan wave", "How many packets do you want to scan?",
                                      20, 1, MAX_PACKETS)
        if count is None:
            self.finish()
            return
        self.wave_number += 1
        self.firewall.new_wave()
        self.packets_total = int(count)
        self.packets_left = int(count)
        self.wave_in_progress = True
        print(f"\n=== [BATCOMPUTER]: SCAN WAVE {self.wave_number} ===")

    def scan_one_packet(self):
        """Generates and inspects one packet, then shows it on the radar."""
        packet = Packet()
        score, reasons = self.firewall.inspect(packet)
        self.packets_left -= 1
        print(f"[PKT] {packet.describe()} -> Threat: {score}")

        if self.firewall.should_block(score):
            ip = packet.source_ip
            self.firewall.log_threat(ip, score)
            if ip in self.session_threats:
                self.session_threats[ip] += score
            else:
                self.session_threats[ip] = score
            self.radar.add_threat(ip, self.session_threats[ip])
            print(f"   >>> BLOCKED! Reasons: {reasons}")
            if score >= ALERT_THRESHOLD:
                self.sound.play_alert()
        else:
            self.radar.add_ping(packet.source_ip)

    def tick(self):
        """One radar frame: maybe scan a packet, update the status, draw, repeat."""
        if not self.running:
            return
        self.frame += 1

        if self.packets_left > 0 and self.frame % FRAMES_PER_PACKET == 0:
            self.scan_one_packet()
            if self.packets_left == 0:
                self.end_wave()
                if not self.running:
                    return

        scanned = self.packets_total - self.packets_left
        self.radar.set_status(f"WAVE {self.wave_number}   |   SCANNED {scanned}/{self.packets_total}"
                              f"   |   BLOCKED {self.firewall.blocked_count}"
                              f"   |   SESSION {self.firewall.total_blocked}")
        if not self.radar.draw_frame():
            self.finish()
            return
        self.radar.after(FRAME_MS, self.tick)

    def end_wave(self):
        """Prints the wave report and asks whether to run another wave."""
        self.report_wave()
        self.radar.draw_frame()
        answer = self.radar.ask_text("Scan complete", "Run another scan wave? y/n")
        if answer is not None and answer.lower() == "y":
            self.start_wave()
        else:
            self.finish()

    def report_wave(self):
        """Prints the threat table of the current wave and adds it to the session table."""
        self.wave_in_progress = False
        scanned = self.packets_total - self.packets_left
        self.session_table.add_row([self.wave_number, scanned, self.firewall.blocked_count])

        top_ip, top_score = self.firewall.top_attacker()
        if top_ip == "":
            print("\n[STATUS] Perimeter secure. Zero intrusions detected.")
            return
        print(f"\n[ALARM] Detected {len(self.firewall.threat_log)} suspicious IP addresses")
        table = PrettyTable()
        table.field_names = ["IP address", "Threat score"]
        for ip in self.firewall.threat_log:
            table.add_row([ip, self.firewall.threat_log[ip]])
        table.sortby = "Threat score"
        table.reversesort = True
        table.align = "l"
        print(table)
        print(f"[ALARM] Top attacker: {top_ip} (Threat score: {top_score})")

    def finish(self):
        """Ends the session: reports an unfinished wave, prints the summary, closes the radar."""
        if not self.running:
            return
        self.running = False

        if self.wave_in_progress:
            print("\n[BATCOMPUTER]: Scan interrupted.")
            self.report_wave()

        if self.firewall is not None and self.wave_number > 0:
            print("\n=== [BATCOMPUTER]: SESSION SUMMARY ===")
            print(self.session_table)
            print(f"[BATCOMPUTER]: Total packets blocked this session: {self.firewall.total_blocked}")
            repeaters = self.firewall.repeat_offenders()
            if repeaters:
                print(f"[ALARM]: Repeat offenders across waves: {', '.join(repeaters)}")
            else:
                print("[STATUS]: No repeat offenders detected across waves.")

        self.radar.close()


def main():
    """Starts the Batcomputer and the live scan session."""
    sound = SoundSystem()
    sound.volume = SOUND_VOLUME
    sound.play(WELCOME_SOUND)
    print(BATCOMPUTER_LOGO)
    print("[BATCOMPUTER]: Radar online. Answer the questions in the radar window.")

    session = ScanSession(sound)
    session.start()

    print("[BATCOMPUTER]: Shutting down the defense grid")
    sound.wait()
    sound.play(GOODBYE_SOUND)
    sound.wait()


if __name__ == "__main__":
    main()
