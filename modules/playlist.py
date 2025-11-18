# modules/playlist.py
import os
from typing import List, Optional

class Playlist:
    """
    Simple playlist loader:
    - full tracks: data/music/<file>.wav/.mp3/.ogg
    - stems: data/stems_cache/<trackname>/vocals.wav and/or instrumental.wav
    """
    def __init__(self, data_dir: str = "data"):
        self.tracks: List[str] = []
        self.data_dir = data_dir
        self.load_music()

    def load_music(self) -> None:
        self.tracks.clear()
        music_dir = os.path.join(self.data_dir, "music")
        stems_dir = os.path.join(self.data_dir, "stems_cache")

        if os.path.isdir(music_dir):
            for fname in sorted(os.listdir(music_dir)):
                if fname.lower().endswith((".mp3", ".wav", ".ogg")):
                    self.tracks.append(os.path.join(music_dir, fname))

        if os.path.isdir(stems_dir):
            for name in sorted(os.listdir(stems_dir)):
                path = os.path.join(stems_dir, name)
                if os.path.isdir(path):
                    if any(os.path.exists(os.path.join(path, f)) for f in ("vocals.wav", "instrumental.wav")):
                        self.tracks.append(path)

    def add(self, path: str) -> None:
        self.tracks.append(path)

    def get(self, index: int) -> Optional[str]:
        if 0 <= index < len(self.tracks):
            return self.tracks[index]
        return None

    def __len__(self) -> int:
        return len(self.tracks)

    def list(self) -> List[str]:
        return self.tracks.copy()
