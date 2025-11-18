# modules/player.py
import os
import threading
import time
import pygame
from typing import Optional

class Player:
    """
    Lightweight music player using pygame.mixer.
    It starts a background monitor thread to auto-play the next track when one finishes.
    """
    def __init__(self, playlist, autoplay: bool = False):
        pygame.mixer.init()
        self.playlist = playlist
        self.current_index = 0
        self.volume = 0.8
        self.muted = False
        self.is_paused = False
        self.lock = threading.RLock()
        self._stop_flag = False
        self._was_playing = False
        pygame.mixer.music.set_volume(self.volume)
        if autoplay and len(self.playlist) > 0:
            self.load(0)
            self.play()
        self._monitor_thread = threading.Thread(target=self._monitor, daemon=True)
        self._monitor_thread.start()

    def load(self, index: Optional[int] = None, stem: Optional[str] = None) -> bool:
        with self.lock:
            if index is None:
                index = self.current_index
            track = self.playlist.get(index)
            if not track:
                return False

            if os.path.isdir(track):
                # select the requested stem or pick a default
                stem_file = None
                if stem == "instrumental" and os.path.exists(os.path.join(track, "instrumental.wav")):
                    stem_file = os.path.join(track, "instrumental.wav")
                elif stem == "vocals" and os.path.exists(os.path.join(track, "vocals.wav")):
                    stem_file = os.path.join(track, "vocals.wav")
                else:
                    if os.path.exists(os.path.join(track, "instrumental.wav")):
                        stem_file = os.path.join(track, "instrumental.wav")
                    elif os.path.exists(os.path.join(track, "vocals.wav")):
                        stem_file = os.path.join(track, "vocals.wav")
                    else:
                        return False
                path = stem_file
            else:
                path = track

            try:
                pygame.mixer.music.load(path)
                self.current_index = index
                return True
            except Exception as e:
                print("Failed to load", path, "->", e)
                return False

    def play(self):
        with self.lock:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play()
            elif self.is_paused:
                pygame.mixer.music.unpause()
            self.is_paused = False

    def pause(self):
        with self.lock:
            pygame.mixer.music.pause()
            self.is_paused = True

    def stop(self):
        with self.lock:
            pygame.mixer.music.stop()
            self.is_paused = False

    def next(self):
        with self.lock:
            if len(self.playlist) == 0:
                return
            self.current_index = (self.current_index + 1) % len(self.playlist)
            if self.load(self.current_index):
                pygame.mixer.music.play()

    def previous(self):
        with self.lock:
            if len(self.playlist) == 0:
                return
            self.current_index = (self.current_index - 1) % len(self.playlist)
            if self.load(self.current_index):
                pygame.mixer.music.play()

    def set_volume(self, v: float):
        with self.lock:
            v = max(0.0, min(1.0, v))
            self.volume = v
            if not self.muted:
                pygame.mixer.music.set_volume(self.volume)

    def volume_up(self, step: float = 0.05):
        self.set_volume(self.volume + step)

    def volume_down(self, step: float = 0.05):
        self.set_volume(self.volume - step)

    def toggle_mute(self):
        with self.lock:
            self.muted = not self.muted
            pygame.mixer.music.set_volume(0.0 if self.muted else self.volume)

    def solo_vocals(self):
        with self.lock:
            self.load(self.current_index, stem="vocals")
            pygame.mixer.music.play()

    def solo_instrumental(self):
        with self.lock:
            self.load(self.current_index, stem="instrumental")
            pygame.mixer.music.play()

    def _monitor(self):
        # monitor music state to auto-advance when a track finishes
        while not self._stop_flag:
            try:
                busy = pygame.mixer.music.get_busy()
                if busy:
                    self._was_playing = True
                else:
                    if self._was_playing and not self.is_paused:
                        # the last track ended -> go to next
                        self._was_playing = False
                        self.next()
                time.sleep(0.5)
            except Exception:
                time.sleep(0.5)

    def shutdown(self):
        self._stop_flag = True
        self.stop()