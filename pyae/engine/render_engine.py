import numpy as np
from pyae.core.layer import LayerType

class RenderEngine:
    def __init__(self, renderer):
        self.renderer = renderer
        self.project = None
        self.active_comp = None

    def set_project(self, project):
        self.project = project
        if project.compositions:
            self.active_comp = project.compositions[0]

    def render_frame(self, time):
        if not self.active_comp or not self.renderer:
            return

        # Setup Projection (Ortho 0, W, H, 0) - Top-Left origin
        w, h = self.active_comp.width, self.active_comp.height

        # Simple Orthographic projection matrix
        # 2/(r-l), 0, 0, -(r+l)/(r-l)
        # 0, 2/(t-b), 0, -(t+b)/(t-b)
        # ...
        # L=0, R=w, B=h, T=0 (Top-left origin)

        projection = np.array([
            [2/w, 0, 0, -1],
            [0, -2/h, 0, 1], # Y flipped for GL
            [0, 0, -1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32).transpose() # GL is col-major

        # Clear background
        bg = self.active_comp.bg_color
        self.renderer.clear(*bg)

        # Draw Layers (Bottom to Top)
        for layer in self.active_comp.layers:
            if not layer.visible: continue

            # Calculate Transform
            tf = layer.get_transform_at(time)

            # Construct Model Matrix
            # T * R * S * -Anchor

            # Translate
            tx, ty = tf['position']
            mat_t = np.identity(4, dtype=np.float32)
            mat_t[3, 0] = tx
            mat_t[3, 1] = ty

            # Rotate
            rad = np.radians(tf['rotation'])
            c, s = np.cos(rad), np.sin(rad)
            mat_r = np.identity(4, dtype=np.float32)
            mat_r[0, 0] = c
            mat_r[0, 1] = s
            mat_r[1, 0] = -s
            mat_r[1, 1] = c

            # Scale
            sx, sy = tf['scale']
            sx /= 100.0
            sy /= 100.0

            # Adjust for layer size vs quad size (quad is 2x2: -1 to 1)
            # If layer is WxH, we want quad to map to WxH.
            # Base quad is 2 units wide. So scale by size/2.

            layer_w, layer_h = 100, 100 # Default
            if hasattr(layer, 'width'): layer_w = layer.width
            if hasattr(layer, 'height'): layer_h = layer.height

            mat_s = np.identity(4, dtype=np.float32)
            mat_s[0, 0] = sx * (layer_w / 2.0)
            mat_s[1, 1] = sy * (layer_h / 2.0)

            # Anchor Point
            ax, ay = tf['anchor_point']
            # We want (ax, ay) to be at (0,0) of the quad before other transforms.
            # Quad center is (0,0). Top-left is (-1, 1)? No, Top-left in pixel coords is (0,0).
            # Let's align anchor.
            # Standard: Quad is centered at 0,0.
            # If anchor is (w/2, h/2), that's the center.
            # Offset = (w/2 - ax, h/2 - ay)
            # Actually easier: Translate by -Anchor, then Scale/Rot, then Translate Position.

            # Our Quad is centered at (0,0).
            # The anchor point logic: The point 'Anchor' on the layer should end up at 'Position' in Comp.
            # So:
            # 1. Translate so Anchor is at origin: Translate(-ax + w/2, -ay + h/2)
            #    (Since quad origin corresponds to w/2, h/2 visually)
            # 2. Scale
            # 3. Rotate
            # 4. Translate to Position

            # Correction:
            # Quad (-1..1) maps to (-w/2 .. w/2) via the Scale matrix above.
            # So (0,0) in Quad space is the center of the image.
            # Anchor (0,0) is top left.
            # Center of image is (w/2, h/2).
            # Vector from Center to Anchor: (ax - w/2, ay - h/2).
            # We want to move the image so that Anchor is at the origin.
            # So we move by -(ax - w/2, ay - h/2) = (w/2 - ax, h/2 - ay).

            off_x = (layer_w / 2.0) - ax
            off_y = (layer_h / 2.0) - ay

            mat_anchor = np.identity(4, dtype=np.float32)
            mat_anchor[3, 0] = off_x
            mat_anchor[3, 1] = off_y

            # Matrix Multiplication Order: T * R * S * Anchor
            # With column-major OpenGL (applied as M * v), the right-most matrix is applied first to the vector.
            # 1. Anchor offset (shifts local coords so anchor is at origin)
            # 2. Scale
            # 3. Rotate
            # 4. Translate (Position)

            # Standard matrix multiplication order (A @ B means apply B then A)
            mat_model = mat_t @ mat_r @ mat_s @ mat_anchor

            # Opacity & Color
            alpha = tf['opacity'] / 100.0

            if layer.layer_type == LayerType.SOLID:
                # Use raw color, let shader handle alpha blend
                base_col = layer.color.get_value_at(time)
                color = (base_col[0], base_col[1], base_col[2], alpha)
                self.renderer.draw_layer(0, mat_model, projection, color, use_texture=False)

            elif layer.layer_type == LayerType.FOOTAGE:
                # TODO: Texture Management
                # For now, if we had a texture manager, we'd get ID here.
                # Since we don't have a global texture cache yet, we skip or draw placeholder.
                self.renderer.draw_layer(0, mat_model, projection, (0.5, 0.5, 0.5, alpha), use_texture=False)

            # Debug / Placeholder for other types
