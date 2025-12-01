class Composition:
    def __init__(self, name, width=1920, height=1080, fps=30, duration=10.0):
        self.name = name
        self.width = width
        self.height = height
        self.fps = fps
        self.duration = duration
        self.bg_color = [0.0, 0.0, 0.0, 1.0] # RGBA
        self.layers = []

    def add_layer(self, layer):
        self.layers.append(layer)
        # Default layer position to center
        layer.position.set_value([self.width / 2, self.height / 2])
        if hasattr(layer, 'width') and hasattr(layer, 'height'):
             layer.anchor_point.set_value([layer.width / 2, layer.height / 2])

    def remove_layer(self, layer):
        if layer in self.layers:
            self.layers.remove(layer)

    def get_layer_by_id(self, layer_id):
        for l in self.layers:
            if l.id == layer_id:
                return l
        return None
