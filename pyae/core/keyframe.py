from pyae.utils.easing import Easing

class Keyframe:
    def __init__(self, time, value, interpolation=Easing.LINEAR):
        self.time = time
        self.value = value
        self.interpolation = interpolation

    def __repr__(self):
        return f"Keyframe(t={self.time}, v={self.value}, i={self.interpolation})"
