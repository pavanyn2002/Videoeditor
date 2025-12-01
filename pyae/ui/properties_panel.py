from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QDoubleSpinBox,
                             QLabel, QGroupBox)

class PropertiesPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layer = None
        self.controls = {}

    def set_layer(self, layer):
        self.layer = layer
        # Clear existing
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()

        if not layer:
            self.layout.addWidget(QLabel("No Layer Selected"))
            return

        self.layout.addWidget(QLabel(f"Properties: {layer.name}"))

        form_layout = QFormLayout()

        # Position
        self.pos_x = QDoubleSpinBox()
        self.pos_x.setRange(-9999, 9999)
        self.pos_x.setValue(layer.position.value[0])
        self.pos_x.valueChanged.connect(lambda v: self.update_prop("position", 0, v))

        self.pos_y = QDoubleSpinBox()
        self.pos_y.setRange(-9999, 9999)
        self.pos_y.setValue(layer.position.value[1])
        self.pos_y.valueChanged.connect(lambda v: self.update_prop("position", 1, v))

        form_layout.addRow("Position X", self.pos_x)
        form_layout.addRow("Position Y", self.pos_y)

        # Scale
        self.scale_x = QDoubleSpinBox()
        self.scale_x.setRange(0, 9999)
        self.scale_x.setValue(layer.scale.value[0])
        self.scale_x.valueChanged.connect(lambda v: self.update_prop("scale", 0, v))

        form_layout.addRow("Scale X", self.scale_x)

        # Rotation
        self.rot = QDoubleSpinBox()
        self.rot.setRange(-360, 360)
        self.rot.setValue(layer.rotation.value)
        self.rot.valueChanged.connect(lambda v: self.update_prop_scalar("rotation", v))

        form_layout.addRow("Rotation", self.rot)

        self.layout.addLayout(form_layout)
        self.layout.addStretch()

    def update_prop(self, prop_name, index, value):
        if not self.layer: return
        prop = getattr(self.layer, prop_name)
        curr = list(prop.value)
        curr[index] = value
        prop.set_value(curr)
        # In a real app, this would trigger a redraw signal

    def update_prop_scalar(self, prop_name, value):
        if not self.layer: return
        prop = getattr(self.layer, prop_name)
        prop.set_value(value)
