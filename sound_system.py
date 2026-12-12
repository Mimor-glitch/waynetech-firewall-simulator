"""
SoundSystem — ready-made class for the Batcomputer (Day 16 style).

Like the coffee machine classes in Day 16, you don't have to read the code
below. Read the documentation and use the object.

=====================================================================
 DOCUMENTATION
=====================================================================
 Create an object:
     sound = SoundSystem()

 Attributes:
     sound.enabled   True/False — False when there is no audio device
                     (or you can set it to False yourself to mute everything)
     sound.volume    number from 0.0 (silent) to 1.0 (full) — default 1.0

 Methods:
     sound.play("welcome.wav")   plays a .wav file from this folder.
                                 RETURNS True if it played, False if not.
     sound.play_alert()          plays the alarm sound (alert.wav).
     sound.wait()                waits until all sounds have finished.
=====================================================================
"""

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame

SOUND_FOLDER = os.path.dirname(os.path.abspath(__file__))


class SoundSystem:
    """Plays the Batcomputer's sounds. See the documentation at the top of this file."""

    def __init__(self):
        self.enabled = True
        self.volume = 1.0
        self._sounds = []
        try:
            pygame.mixer.init()
        except pygame.error:
            self.enabled = False
            print("[SOUND]: No audio device — running silently.")

    def play(self, file_name):
        """Plays a .wav file from the project folder. Returns True if it played."""
        if not self.enabled:
            return False
        path = os.path.join(SOUND_FOLDER, file_name)
        if not os.path.exists(path):
            print(f"[SOUND]: {file_name} not found — skipping.")
            return False
        sound = pygame.mixer.Sound(path)
        sound.set_volume(self.volume)
        sound.play()
        self._sounds.append(sound)
        return True

    def play_alert(self):
        """Plays the alarm sound (alert.wav)."""
        return self.play("alert.wav")

    def wait(self):
        """Waits until every sound has finished playing."""
        if not self.enabled:
            return
        while pygame.mixer.get_busy():
            pygame.time.wait(50)
