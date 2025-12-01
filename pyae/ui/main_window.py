import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QDockWidget, QMenuBar, QMenu)
from PyQt6.QtGui import QAction
from pyae.ui.viewport_widget import ViewportWidget
from pyae.ui.timeline_widget import TimelineWidget
from pyae.ui.properties_panel import PropertiesPanel
from pyae.core.project import Project
from pyae.core.composition import Composition
from pyae.core.layer import SolidLayer
from pyae.engine.playback_controller import PlaybackController
from PyQt6.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyAE - Vibe Coder Edition")
        self.resize(1280, 800)

        # Playback Controller
        self.playback = PlaybackController()
        self.playback.time_changed.connect(self._on_time_changed)

        # Central Widget (Viewport)
        self.viewport = ViewportWidget()
        self.setCentralWidget(self.viewport)

        # Docks
        self.create_docks()

        # Menu
        self.create_menu()

        # Data
        self.project = Project()
        self.init_demo_project()

    def create_docks(self):
        # Timeline Dock (Bottom)
        self.timeline_dock = QDockWidget("Timeline", self)
        self.timeline = TimelineWidget()
        # Connect Timeline UI -> Playback Controller
        self.timeline.time_changed.connect(self.playback.seek)

        self.timeline_dock.setWidget(self.timeline)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.timeline_dock)

        # Properties Dock (Left)
        self.prop_dock = QDockWidget("Properties", self)
        self.props = PropertiesPanel()
        self.prop_dock.setWidget(self.props)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.prop_dock)

    def _on_time_changed(self, t):
        self.viewport.set_time(t)
        self.timeline.set_time(t)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Space:
            self.playback.toggle()

    def create_menu(self):
        bar = self.menuBar()
        file_menu = bar.addMenu("File")

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        layer_menu = bar.addMenu("Layer")
        add_solid = QAction("New Solid...", self)
        add_solid.triggered.connect(self.add_solid_layer)
        layer_menu.addAction(add_solid)

    def init_demo_project(self):
        comp = Composition("Main Comp", 1280, 720, 30, 10.0)

        l1 = SolidLayer("Red Solid", 200, 200, [1.0, 0.0, 0.0, 1.0])
        l1.position.set_value([300, 300])

        l2 = SolidLayer("Blue Solid", 300, 100, [0.0, 0.0, 1.0, 0.8])
        l2.position.set_value([600, 400])
        l2.rotation.set_value(45)

        comp.add_layer(l1)
        comp.add_layer(l2)

        self.project.add_composition(comp)

        self.viewport.set_project(self.project)
        self.timeline.set_composition(comp)

        # Select first layer
        self.props.set_layer(l2)

    def add_solid_layer(self):
        if not self.project.compositions: return
        comp = self.project.compositions[0]
        l = SolidLayer("New Solid", 100, 100, [0.0, 1.0, 0.0, 1.0])
        comp.add_layer(l)
        self.timeline.refresh_layers()
        self.viewport.update()

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
