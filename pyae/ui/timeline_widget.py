from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem,
                             QHeaderView, QAbstractItemView, QSplitter)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

class TimelineHeader(QWidget):
    time_changed = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(30)
        self.duration = 10.0 # seconds
        self.fps = 30
        self.current_time = 0.0
        self.pixels_per_second = 100

    def set_duration(self, duration):
        self.duration = duration
        self.update()

    def set_current_time(self, time):
        self.current_time = time
        self.update()

    def mousePressEvent(self, event):
        self._update_time(event.x())

    def mouseMoveEvent(self, event):
        self._update_time(event.x())

    def _update_time(self, x):
        t = max(0, min(self.duration, x / self.pixels_per_second))
        self.current_time = t
        self.time_changed.emit(t)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(50, 50, 50))

        # Draw Ticks
        painter.setPen(QColor(150, 150, 150))
        for i in range(int(self.duration) + 1):
            x = i * self.pixels_per_second
            painter.drawLine(x, 15, x, 30)
            painter.drawText(x + 2, 12, f"{i}s")

        # Draw Cursor
        cx = int(self.current_time * self.pixels_per_second)
        painter.setPen(QPen(QColor(255, 0, 0), 2))
        painter.drawLine(cx, 0, cx, 30)

class LayerTrackWidget(QWidget):
    def __init__(self, layer, pixels_per_second=100):
        super().__init__()
        self.layer = layer
        self.pixels_per_second = pixels_per_second
        self.setFixedHeight(24) # Match tree item height

    def paintEvent(self, event):
        painter = QPainter(self)
        # Draw layer bar
        start_x = int(self.layer.start_time * self.pixels_per_second)
        duration_px = int(self.layer.duration * self.pixels_per_second)

        rect = self.rect()
        rect.setLeft(start_x)
        rect.setWidth(duration_px)

        color = QColor(100, 150, 200) if "solid" not in self.layer.name.lower() else QColor(200, 100, 100)
        painter.fillRect(rect, color)
        painter.setPen(Qt.GlobalColor.black)
        painter.drawRect(rect)

class TimelineWidget(QWidget):
    time_changed = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        # Layer List (Tree)
        self.layer_tree = QTreeWidget()
        self.layer_tree.setHeaderLabels(["Layer Name", "#", "Mode"])
        self.layer_tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.layer_tree.setFixedWidth(300)

        # Right Side (Tracks)
        self.right_widget = QWidget()
        right_layout = QVBoxLayout(self.right_widget)
        right_layout.setContentsMargins(0,0,0,0)
        right_layout.setSpacing(0)

        self.header = TimelineHeader()
        self.header.time_changed.connect(self.time_changed)

        # Container for tracks
        self.tracks_container = QWidget()
        self.tracks_layout = QVBoxLayout(self.tracks_container)
        self.tracks_layout.setContentsMargins(0,0,0,0)
        self.tracks_layout.setSpacing(0)
        self.tracks_layout.addStretch()

        right_layout.addWidget(self.header)
        right_layout.addWidget(self.tracks_container)

        self.splitter.addWidget(self.layer_tree)
        self.splitter.addWidget(self.right_widget)

        layout.addWidget(self.splitter)

        self.comp = None

    def set_composition(self, comp):
        self.comp = comp
        self.header.set_duration(comp.duration)
        self.refresh_layers()

    def refresh_layers(self):
        self.layer_tree.clear()
        # Clear tracks
        for i in reversed(range(self.tracks_layout.count())):
            w = self.tracks_layout.itemAt(i).widget()
            if w: w.deleteLater()

        if not self.comp: return

        # Iterate reverse to match render order (Top layer first in UI)
        for i, layer in enumerate(reversed(self.comp.layers)):
            item = QTreeWidgetItem(self.layer_tree)
            item.setText(0, layer.name)
            item.setText(1, str(i + 1))

            # Add track
            track = LayerTrackWidget(layer)
            self.tracks_layout.insertWidget(i, track)

        self.tracks_layout.addStretch()

    def set_time(self, time):
        self.header.set_current_time(time)
