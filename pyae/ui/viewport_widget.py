from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from pyae.renderer.renderer import Renderer
from pyae.engine.render_engine import RenderEngine

class ViewportWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.renderer = Renderer()
        self.render_engine = RenderEngine(self.renderer)
        self.current_time = 0.0
        self.project = None

    def set_project(self, project):
        self.project = project
        self.render_engine.set_project(project)
        self.update()

    def set_time(self, time):
        self.current_time = time
        self.update()

    def initializeGL(self):
        self.renderer.init_gl()

    def paintGL(self):
        if not self.renderer.initialized:
            return
        self.render_engine.render_frame(self.current_time)

    def resizeGL(self, w, h):
        from OpenGL.GL import glViewport
        glViewport(0, 0, w, h)
