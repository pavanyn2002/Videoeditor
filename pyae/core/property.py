from pyae.core.keyframe import Keyframe
from pyae.utils.easing import Easing
import bisect

class Property:
    def __init__(self, name, default_value):
        self.name = name
        self.default_value = default_value
        self.value = default_value
        self.keyframes = [] # Sorted by time
        self.is_animated = False

    def set_value(self, value):
        self.value = value
        self.is_animated = False
        self.keyframes = []

    def add_keyframe(self, time, value, interpolation=Easing.LINEAR):
        # Remove existing keyframe at same time if any
        self.keyframes = [k for k in self.keyframes if k.time != time]
        kf = Keyframe(time, value, interpolation)
        bisect.insort(self.keyframes, kf, key=lambda k: k.time)
        self.is_animated = True

    def remove_keyframe(self, time):
        self.keyframes = [k for k in self.keyframes if k.time != time]
        if not self.keyframes:
            self.is_animated = False

    def get_value_at(self, time):
        if not self.is_animated or not self.keyframes:
            return self.value

        # If before first keyframe
        if time <= self.keyframes[0].time:
            return self.keyframes[0].value

        # If after last keyframe
        if time >= self.keyframes[-1].time:
            return self.keyframes[-1].value

        # Find segment
        # We need to find the index i such that keyframes[i].time <= time < keyframes[i+1].time
        # bisect_right returns an insertion point after all elements <= time.
        # So if we search for time, it gives us the index of the first element > time.
        idx = bisect.bisect_right(self.keyframes, time, key=lambda k: k.time)

        end_kf = self.keyframes[idx]
        start_kf = self.keyframes[idx - 1]

        # Normalize time
        duration = end_kf.time - start_kf.time
        if duration <= 0: return start_kf.value

        t = (time - start_kf.time) / duration
        return Easing.interpolate(start_kf.value, end_kf.value, t, start_kf.interpolation)
