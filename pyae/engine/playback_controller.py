from PyQt6.QtCore import QObject, QTimer, pyqtSignal
import time

class PlaybackController(QObject):
    time_changed = pyqtSignal(float)
    playback_state_changed = pyqtSignal(bool) # True = playing

    def __init__(self, fps=30):
        super().__init__()
        self.fps = fps
        self.is_playing = False
        self.current_time = 0.0
        self.duration = 10.0

        self.timer = QTimer()
        self.timer.setInterval(int(1000 / self.fps))
        self.timer.timeout.connect(self._tick)

        self.last_real_time = 0.0

    def play(self):
        if self.is_playing: return
        self.is_playing = True
        self.last_real_time = time.time()
        self.timer.start()
        self.playback_state_changed.emit(True)

    def pause(self):
        if not self.is_playing: return
        self.is_playing = False
        self.timer.stop()
        self.playback_state_changed.emit(False)

    def toggle(self):
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def seek(self, t):
        self.current_time = max(0, min(self.duration, t))
        self.time_changed.emit(self.current_time)

    def _tick(self):
        now = time.time()
        dt = now - self.last_real_time
        self.last_real_time = now

        self.current_time += dt
        if self.current_time > self.duration:
            self.current_time = 0.0 # Loop

        self.time_changed.emit(self.current_time)
