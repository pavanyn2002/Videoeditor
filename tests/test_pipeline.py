import unittest
from pyae.core.project import Project
from pyae.core.composition import Composition
from pyae.core.layer import FootageLayer, LayerType
from pyae.engine.render_engine import RenderEngine
from pyae.effects.blur import BlurEffect

class MockRenderer:
    def __init__(self):
        self.draw_calls = []
        self.cleared = False
        self.initialized = True

    def clear(self, r, g, b, a):
        self.cleared = True

    def draw_layer(self, tex_id, model, proj, color, use_texture):
        self.draw_calls.append({
            'tex_id': tex_id,
            'color': color,
            'use_texture': use_texture
        })

class TestRenderPipeline(unittest.TestCase):
    def test_pipeline_structure(self):
        # This tests the logic flow, not the OpenGL (which needs context)
        # We can mock the GL calls or just test the engine logic if we mock renderer

        renderer = MockRenderer()
        engine = RenderEngine(renderer)

        proj = Project()
        comp = Composition("Test", 100, 100)
        proj.add_composition(comp)

        layer = FootageLayer("Clip", "test.png")
        comp.add_layer(layer)

        engine.set_project(proj)

        # We can't easily test render_frame without a GL context because RenderEngine calls GL
        # (glGenFramebuffers etc in _init_layer_fbo).
        # However, we can verifying the data model for effects.

        blur = BlurEffect()
        layer.effects.append(blur)

        self.assertEqual(len(layer.effects), 1)
        self.assertEqual(layer.effects[0].name, "Gaussian Blur")

    def test_importer_formats(self):
        from pyae.io.importer import Importer
        # Just check method existence and basic error handling
        res = Importer.load_image("non_existent.png")
        self.assertIsNone(res)

if __name__ == '__main__':
    unittest.main()
