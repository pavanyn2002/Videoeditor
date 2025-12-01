from pyae.core.property import Property

class LayerType:
    FOOTAGE = "footage"
    SHAPE = "shape"
    TEXT = "text"
    SOLID = "solid"
    NULL = "null"

class BaseLayer:
    def __init__(self, name, layer_type, duration=10.0):
        self.name = name
        self.layer_type = layer_type
        self.duration = duration
        self.start_time = 0.0
        self.parent_id = None
        self.id = id(self) # Simple ID for now

        # Transform Properties
        self.position = Property("Position", [0.0, 0.0])
        self.scale = Property("Scale", [100.0, 100.0])
        self.rotation = Property("Rotation", 0.0)
        self.opacity = Property("Opacity", 100.0)
        self.anchor_point = Property("Anchor Point", [0.0, 0.0])

        # State
        self.visible = True
        self.locked = False

        self.effects = []

    def get_transform_at(self, time):
        return {
            "position": self.position.get_value_at(time),
            "scale": self.scale.get_value_at(time),
            "rotation": self.rotation.get_value_at(time),
            "opacity": self.opacity.get_value_at(time),
            "anchor_point": self.anchor_point.get_value_at(time)
        }

class SolidLayer(BaseLayer):
    def __init__(self, name, width, height, color):
        super().__init__(name, LayerType.SOLID)
        self.width = width
        self.height = height
        self.color = Property("Color", color) # [R, G, B, A]

class FootageLayer(BaseLayer):
    def __init__(self, name, source_path):
        super().__init__(name, LayerType.FOOTAGE)
        self.source_path = source_path
        # Dimensions would ideally be read from file
        self.width = 1920
        self.height = 1080

class ShapeLayer(BaseLayer):
    def __init__(self, name):
        super().__init__(name, LayerType.SHAPE)
        self.shapes = [] # List of shape descriptors
