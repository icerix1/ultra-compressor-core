import tkinter as tk
from tkinter import ttk


class VideoPlayerMixin:
    def create_player_tab(self):
        """Crea la pestaña del reproductor de videos"""
        try:
            for child in self.player_frame.winfo_children():
                child.destroy()
        except Exception:
            pass
        # Preferir mpv portable si está disponible (audio+video+seek fluido)
        try:
            from video_player_mpv import MpvVideoPlayer as _MpvVideoPlayer
        except Exception:
            _MpvVideoPlayer = None

        if _MpvVideoPlayer is not None:
            try:
                mpv_player = _MpvVideoPlayer(self.player_frame)
            except Exception:
                mpv_player = None

            if mpv_player is not None and getattr(mpv_player, 'is_available', None) and mpv_player.is_available():
                self.video_player = mpv_player
            else:
                try:
                    mpv_player.shutdown()
                except Exception:
                    pass
                _MpvVideoPlayer = None

        if not getattr(self, 'video_player', None):
            try:
                from video_player_audio import VideoPlayerWithAudio as _VideoPlayerWithAudio
            except Exception:
                _VideoPlayerWithAudio = None

            if _VideoPlayerWithAudio is not None:
                try:
                    self.video_player = _VideoPlayerWithAudio(self.player_frame)
                except Exception:
                    _VideoPlayerWithAudio = None

        if not getattr(self, 'video_player', None):
            try:
                from video_player import VideoPlayer as _VideoPlayer
            except Exception:
                _VideoPlayer = None

            if _VideoPlayer is None:
                self.video_player = None
            else:
                self.video_player = _VideoPlayer(self.player_frame)

        try:
            if getattr(self, 'video_player', None) is not None and hasattr(self, '_t'):
                setattr(self.video_player, 'translate', self._t)
        except Exception:
            pass
