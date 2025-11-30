import math

class Easing:
    LINEAR = "linear"
    HOLD = "hold"
    EASE_IN = "ease_in"
    EASE_OUT = "ease_out"
    EASE_IN_OUT = "ease_in_out"

    @staticmethod
    def interpolate(start_val, end_val, t, type_):
        """
        t is normalized time (0.0 to 1.0)
        """
        if t <= 0: return start_val
        if t >= 1: return end_val

        if type_ == Easing.HOLD:
            return start_val

        if type_ == Easing.LINEAR:
            pass # t remains t
        elif type_ == Easing.EASE_IN:
            t = t * t
        elif type_ == Easing.EASE_OUT:
            t = t * (2 - t)
        elif type_ == Easing.EASE_IN_OUT:
            if t < 0.5:
                t = 2 * t * t
            else:
                t = -1 + (4 - 2 * t) * t

        # Linear interpolation on the eased t
        if isinstance(start_val, (int, float)):
            return start_val + (end_val - start_val) * t
        elif hasattr(start_val, '__len__') and len(start_val) == len(end_val):
            # Vector/List interpolation
            return [s + (e - s) * t for s, e in zip(start_val, end_val)]
        else:
            return start_val # Fallback
