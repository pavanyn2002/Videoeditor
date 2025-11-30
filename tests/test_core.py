import unittest
from pyae.core.property import Property
from pyae.utils.easing import Easing

class TestProperty(unittest.TestCase):
    def test_initial_value(self):
        p = Property("Test", 10.0)
        self.assertEqual(p.get_value_at(0), 10.0)

    def test_keyframe_linear(self):
        p = Property("Test", 0.0)
        p.add_keyframe(0.0, 0.0)
        p.add_keyframe(1.0, 100.0)

        self.assertEqual(p.get_value_at(0.0), 0.0)
        self.assertEqual(p.get_value_at(1.0), 100.0)
        self.assertEqual(p.get_value_at(0.5), 50.0)

    def test_keyframe_overwrite(self):
        p = Property("Test", 0.0)
        p.add_keyframe(1.0, 10.0)
        p.add_keyframe(1.0, 20.0) # Should overwrite
        self.assertEqual(len(p.keyframes), 1)
        self.assertEqual(p.get_value_at(1.0), 20.0)

    def test_vector_interpolation(self):
        p = Property("Vec", [0, 0])
        p.add_keyframe(0.0, [0, 0])
        p.add_keyframe(1.0, [10, 20])

        val = p.get_value_at(0.5)
        self.assertEqual(val, [5.0, 10.0])

if __name__ == '__main__':
    unittest.main()
