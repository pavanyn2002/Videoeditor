import numpy as np
from OpenGL.GL import *
from pyae.core.layer import LayerType
from pyae.renderer.texture_manager import TextureManager

class RenderEngine:
    def __init__(self, renderer):
        self.renderer = renderer
        self.project = None
        self.active_comp = None
        self.texture_manager = TextureManager()

        # FBO for Layer Rendering (before effects)
        self.layer_fbo = None
        self.layer_tex = None
        self.fbo_size = (0, 0)

    def set_project(self, project):
        self.project = project
        if project.compositions:
            self.active_comp = project.compositions[0]

    def _init_layer_fbo(self, width, height):
        if self.layer_fbo and self.fbo_size == (width, height):
            return

        if self.layer_fbo:
            glDeleteFramebuffers(1, [self.layer_fbo])
            glDeleteTextures(1, [self.layer_tex])

        self.layer_fbo = glGenFramebuffers(1)
        glBindFramebuffer(GL_FRAMEBUFFER, self.layer_fbo)

        self.layer_tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.layer_tex)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, None)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, self.layer_tex, 0)

        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        self.fbo_size = (width, height)

    def render_frame(self, time):
        if not self.active_comp or not self.renderer:
            return

        w, h = self.active_comp.width, self.active_comp.height
        self._init_layer_fbo(w, h)

        # Projection for global composition
        projection = np.array([
            [2/w, 0, 0, -1],
            [0, -2/h, 0, 1],
            [0, 0, -1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32).transpose()

        # 1. Clear Main Framebuffer (Screen/View)
        # Note: We assume the currently bound FBO is the target (Screen or Export FBO)
        bg = self.active_comp.bg_color
        self.renderer.clear(*bg)

        # Store main FBO ID to restore later
        main_fbo = glGetIntegerv(GL_FRAMEBUFFER_BINDING)

        # 2. Draw Layers
        for layer in self.active_comp.layers:
            if not layer.visible: continue

            tf = layer.get_transform_at(time)
            opacity = tf['opacity'] / 100.0

            # --- Step A: Compute Model Matrix ---
            tx, ty = tf['position']
            mat_t = np.identity(4, dtype=np.float32)
            mat_t[3, 0] = tx; mat_t[3, 1] = ty

            rad = np.radians(tf['rotation'])
            c, s = np.cos(rad), np.sin(rad)
            mat_r = np.identity(4, dtype=np.float32)
            mat_r[0, 0] = c; mat_r[0, 1] = s; mat_r[1, 0] = -s; mat_r[1, 1] = c

            sx, sy = tf['scale']
            sx /= 100.0; sy /= 100.0

            layer_w, layer_h = 100, 100
            if hasattr(layer, 'width'): layer_w = layer.width
            if hasattr(layer, 'height'): layer_h = layer.height

            mat_s = np.identity(4, dtype=np.float32)
            mat_s[0, 0] = sx * (layer_w / 2.0)
            mat_s[1, 1] = sy * (layer_h / 2.0)

            ax, ay = tf['anchor_point']
            off_x = (layer_w / 2.0) - ax
            off_y = (layer_h / 2.0) - ay
            mat_anchor = np.identity(4, dtype=np.float32)
            mat_anchor[3, 0] = off_x; mat_anchor[3, 1] = off_y

            # T * R * S * Anchor
            mat_model = mat_t @ mat_r @ mat_s @ mat_anchor

            # --- Step B: Render Content ---

            # If we have effects, we might need to render to FBO first.
            # However, for 2D compositing, usually:
            # 1. We render the layer content (image/solid)
            # 2. Apply effects to that content
            # 3. Composite that result into the scene using the Transform.

            # LIMITATION: Standard After Effects applies effects in *Layer Space* (before transform)
            # or in composition space depending on the effect.
            # For simplicity here:
            # We will render the layer content as a full-screen quad into an intermediate texture (if needed),
            # apply effects, and THEN draw that texture with the Transform Matrix.

            texture_to_draw = 0
            is_solid = False
            draw_color = (1,1,1,1)

            if layer.layer_type == LayerType.FOOTAGE:
                texture_to_draw = self.texture_manager.get_texture(layer.source_path)
            elif layer.layer_type == LayerType.SOLID:
                is_solid = True
                c = layer.color.get_value_at(time)
                draw_color = (c[0], c[1], c[2], 1.0)

            # Check Effects
            if layer.effects:
                # To support effects properly, we should render the layer's "Content" to a temporary texture.
                # For a footage layer, the content is the texture.
                # For a solid, it's a solid color (we can make a 1x1 texture or just handle it).

                # If it is a solid, let's create a 1x1 texture for it so we can blur it etc.
                if is_solid:
                    # TODO: Generate 1x1 solid texture on fly or cache it.
                    # For now, skip effects on solids or assume texture exists.
                    pass

                current_tex = texture_to_draw

                # Apply Effects Chain
                for effect in layer.effects:
                    # Effect applies to current_tex and returns new_tex
                    # The effect needs to know the resolution of the layer/content
                    if current_tex:
                        current_tex = effect.apply(current_tex, layer_w, layer_h)

                texture_to_draw = current_tex
                # After effects, it's definitely a texture
                is_solid = False
                draw_color = (1,1,1,1) # Color baked in or texture used

            # --- Step C: Draw to Main Comp ---
            glBindFramebuffer(GL_FRAMEBUFFER, main_fbo)
            glViewport(0, 0, w, h)

            final_color = (draw_color[0], draw_color[1], draw_color[2], opacity)

            self.renderer.draw_layer(texture_to_draw, mat_model, projection, final_color, use_texture=(not is_solid))
